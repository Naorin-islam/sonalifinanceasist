"""Branch / ATM directory lookup over APPROVED structured records (FR-DIR-03)."""
from __future__ import annotations

import re

from sqlalchemy import String, cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.models import Document, KnowledgeRecord, SourceType, Status
from .gazetteer import AREAS, expand_place_terms
from .retriever import keyword_terms

GENERIC = {"atm", "atms", "branch", "branches", "near", "nearest", "where", "list", "address", "location", "located",
           "এটিএম", "শাখা", "কোথায়", "ঠিকানা", "কাছে", "নিকটতম", "বুথ", "আছে", "find", "show", "booth", "office",
           "corporate", "swift", "code", "routing", "number", "hours", "open", "time"}


async def lookup(db: AsyncSession, record_type: str, query: str, limit: int = 12) -> tuple[list[dict], dict | None]:
    places = [p.lower() for p in expand_place_terms(query)]
    others = [t for t in keyword_terms(query) if t not in GENERIC and not t.isdigit() and not re.search(r"[\u0980-\u09FF]", t)]
    terms = places or others  # a recognised place name is the precise filter; otherwise English keywords
    if not terms:
        return [], None
    blob = func.lower(cast(KnowledgeRecord.data, String))
    stmt = (select(KnowledgeRecord, Document).join(Document, Document.id == KnowledgeRecord.document_id)
            .where(KnowledgeRecord.record_type == record_type, KnowledgeRecord.status == Status.approved,
                   Document.status == Status.approved)
            .where(or_(*[blob.contains(t.lower()) for t in terms],
                       *[func.lower(KnowledgeRecord.data["name"].astext).contains(t.lower()) for t in others]))
            .limit(2000))  # the whole directory is under 2000 rows; a lower cap would drop matches arbitrarily
    rows = (await db.execute(stmt)).all()
    scored = []
    for rec, doc in rows:
        b = str(rec.data).lower()
        loc = " ".join(str(rec.data.get(k) or "") for k in ("district", "division", "name", "related_branch", "address")).lower()
        name = str(rec.data.get("name") or "").lower()
        score = sum(2 if t in loc else 1 for t in terms if re.search(rf"\b{re.escape(t.lower())}", b))
        # a branch named in the question must outrank the other branches of the same district
        score += sum(2 for t in {*terms, *others} if re.search(rf"\b{re.escape(t.lower())}\b", name))
        scored.append((score, rec, doc))
    if not scored:
        return [], None
    # the full directory (a structured import) outranks the partial lists (SWIFT, AD, Islami window) on ties
    scored.sort(key=lambda x: (-x[0], x[2].source_type != SourceType.json_import))
    merged: dict[str, dict] = {}
    for _, rec, _ in scored:  # one entry per branch/ATM: partial lists only fill fields the first entry lacks
        key = _norm(rec.data.get("atm_code") or rec.data.get("name"))
        if key in merged:
            for k, v in rec.data.items():
                if v and not merged[key].get(k):
                    merged[key][k] = v
        elif len(merged) < limit:
            merged[key] = dict(rec.data)
    doc = scored[0][2]
    return list(merged.values()), {
        "title": doc.title, "source_url": doc.source_url, "document_id": str(doc.id), "category": doc.category.value,
        "last_verified_at": doc.last_verified_at.isoformat() if doc.last_verified_at else None}


def _norm(name) -> str:
    n = re.sub(r"[^a-z0-9\u0980-\u09ff]+", " ", str(name or "").lower())
    return " ".join(re.sub(r"\b(branch|br|sonali bank|plc|ltd|limited)\b", " ", n).split())


def format_records(record_type: str, records: list[dict]) -> str:
    lines = []
    for r in records:
        parts = [f"{k.replace('_', ' ')}: {v}" for k, v in r.items() if v and k not in ("latitude", "longitude")]
        lines.append("; ".join(parts))
    return f"{'ATM' if record_type == 'atm' else 'Branch'} directory entries:\n" + "\n".join(lines)


# ------------------------------------------------------------------ answers without the LLM
FIELDS = [  # (data key, pattern that shows the customer asks for it, English label, Bangla label)
    ("routing_number", r"routing|রাউটিং", "Routing number", "রাউটিং নম্বর"),
    ("swift_code", r"swift|সুইফট", "SWIFT code", "সুইফট কোড"),
    ("branch_code", r"branch\s*code|শাখা\s*কোড", "Branch code", "শাখা কোড"),
    ("phone", r"phone|contact|mobile|number of|ফোন|মোবাইল|যোগাযোগ", "Phone", "ফোন"),
    ("email", r"e-?mail|ইমেইল|ই-মেইল", "Email", "ইমেইল"),
    ("business_hours", r"hours?\b|open|clos|সময়|খোলা|বন্ধ", "Business hours", "সময়সূচি"),
    ("address", r"address|where|locat|ঠিকানা|কোথায়", "Address", "ঠিকানা"),
    ("related_branch", r"(?!)", "Related branch", "সংশ্লিষ্ট শাখা"),
    ("district", r"(?!)", "District", "জেলা"),
    ("map_url", r"(?!)", "Map", "ম্যাপ"),
]
DIRECT_LIMIT = 8


def direct_answer(record_type: str, query: str, records: list[dict], lang: str) -> str | None:
    """Exact answer built from directory records; None when the question does not name a place or branch."""
    found = [p.lower() for p in expand_place_terms(query)]
    places = [p for p in found if p not in AREAS]
    others = [p for p in found if p in AREAS] + [
        t for t in keyword_terms(query) if t not in GENERIC and t not in found and not t.isdigit()]
    if not records:
        if not found:
            return None
        return (f"No matching entry for {found[0].title()} was found in the verified directory. Please call 16639."
                if lang == "en" else
                "যাচাইকৃত তালিকায় এই এলাকার কোনো তথ্য পাওয়া যায়নি। অনুগ্রহ করে ১৬৬৩৯ নম্বরে কল করুন।")

    def name_has(r: dict, terms: list[str]) -> bool:
        return any(re.search(rf"\b{re.escape(t)}\b", str(r.get("name") or "").lower()) for t in terms)

    specific = [r for r in records if name_has(r, others)]  # "Motijheel" is more precise than "Dhaka"
    named = specific or [r for r in records if name_has(r, places)]
    if not named and not places:
        return None
    asked = [f for f in FIELDS if re.search(f[1], query, re.I)]
    # a specific detail (routing number, phone...) is about the named branch, not about its whole district
    detail = any(f[0] in ("routing_number", "swift_code", "branch_code", "phone", "email", "business_hours") for f in asked)
    rows = (specific or (named if detail and named else records))[:DIRECT_LIMIT]
    en = lang == "en"
    what = ("ATMs" if en else "এটিএম") if record_type == "atm" else ("branches" if en else "শাখা")
    unknown = [t for t in others if re.fullmatch(r"[a-z]{4,}", t) and not any(re.search(f[1], t) for f in FIELDS)]
    note = []
    if unknown and not specific:  # never present a different branch as if it were the one asked for
        note = [f'No entry named "{" ".join(unknown)}" was found in the directory. Other entries for the same area:' if en
                else f'তালিকায় "{" ".join(unknown)}" নামে কিছু পাওয়া যায়নি। একই এলাকার অন্যান্য তথ্য:']
    out = note + [f"Matching Sonali Bank {what} in the verified directory [1]:" if en
           else f"যাচাইকৃত তালিকা অনুযায়ী সোনালী ব্যাংকের {what} [1]:"]
    for r in rows:
        out.append(f"\n**{r.get('name')}**")
        for key, _, label_en, label_bn in FIELDS:
            if r.get(key):
                out.append(f"- {label_en if en else label_bn}: {r[key]}")
    missing = [f[2] if en else f[3] for f in asked if f[0] != "address" and not any(r.get(f[0]) for r in rows)]
    if missing:
        out.append(f"\n{', '.join(missing)}: not available in the directory. Please call 16639." if en
                   else f"\n{', '.join(missing)}: তালিকায় নেই। অনুগ্রহ করে ১৬৬৩৯ নম্বরে কল করুন।")
    return "\n".join(out)
