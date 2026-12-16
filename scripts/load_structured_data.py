#!/usr/bin/env python
"""Load the bundled data/structured/*.json records into an empty knowledge base and index them.

Usage: python scripts/load_structured_data.py --approve USERNAME
One document is created per official source page, so answers cite the right page. Only records already marked
"approved" in the files are loaded. Running it again skips documents that were loaded before.
"""
import argparse
import asyncio
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from sqlalchemy import select  # noqa: E402

from app.db.models import (AdminUser, Category, Document, DocumentVersion, ExtractionStatus,  # noqa: E402
                           KnowledgeRecord, Language, SourceType, Status)
from app.db.session import dispose_engine, session_factory  # noqa: E402
from app.pipeline.clean import detect_language  # noqa: E402
from app.schemas.knowledge import FILE_FOR_CATEGORY, validate_record  # noqa: E402
from app.services import knowledge_service as ks  # noqa: E402
from app.services.audit import audit  # noqa: E402
from app.services.indexing_service import run_job  # noqa: E402

DIRECTORY_TITLE = {"branch": "Sonali Bank Branch Directory", "atm": "Sonali Bank ATM Directory"}


def doc_title(cat: str, url: str | None, recs: list[dict]) -> str:
    if cat in DIRECTORY_TITLE:
        return DIRECTORY_TITLE[cat] + (f" ({Path(url).stem.replace('_', ' ')})" if url else "")
    if cat == "faq":
        return f"FAQ: {Path(url).stem.replace('-', ' ')}" if url else "FAQ"
    return recs[0]["title"]


async def main(username: str) -> int:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for cat, fname in FILE_FOR_CATEGORY.items():
        path = ROOT / "data" / "structured" / fname
        for r in json.loads(path.read_text(encoding="utf-8"))["records"]:
            if r["verification_status"] != "approved":
                continue
            if errs := validate_record(r):
                print(f"skipped invalid record {r.get('id')}: {errs[:1]}", file=sys.stderr)
                continue
            groups[(cat, r.get("source_url"))].append(r)

    ids = []
    async with session_factory()() as db:
        actor = (await db.execute(select(AdminUser).where(AdminUser.username == username))).scalar_one_or_none()
        if actor is None:
            print(f"error: no administrator '{username}'", file=sys.stderr)
            return 1
        for (cat, url), recs in groups.items():
            text = "\n\n".join(ks._record_text({**r, "source_url": None}) for r in recs)
            sha = hashlib.sha256(text.encode()).hexdigest()
            if (await db.execute(select(DocumentVersion.id).where(DocumentVersion.content_hash == sha))).first():
                continue
            # the same page can feed two categories; source_url is unique per document
            taken = url and (await db.execute(select(Document.id).where(Document.source_url == url))).first()
            doc = Document(category=Category(cat), title=doc_title(cat, url, recs)[:300],
                           description=recs[0].get("description") or f"{len(recs)} records from the bundled dataset",
                           source_url=None if taken else url,
                           source_type=SourceType.json_import if not url else SourceType(recs[0]["source_type"]),
                           language=Language(detect_language(text)), status=Status.pending, current_version=1,
                           flags={"import_file": FILE_FOR_CATEGORY[cat]})
            db.add(doc)
            await db.flush()
            db.add(DocumentVersion(document_id=doc.id, version=1, content_hash=sha, raw_path=None,
                                   extracted_text=text, extraction_status=ExtractionStatus.ok))
            for r in recs:
                db.add(KnowledgeRecord(document_id=doc.id, record_type=cat, data=r["data"], status=Status.pending,
                                       version=1))
            await db.flush()
            await ks.approve(db, doc.id, actor, None, "bundled dataset, previously verified")
            ids.append((doc.id, doc.title))
        await audit(db, actor, "knowledge.import", "import", "bundled_structured_data",
                    {"documents": [str(i) for i, _ in ids]}, None, username=username)
        await db.commit()
    print(f"{len(ids)} new documents created; indexing...", flush=True)
    failed = 0
    for i, title in ids:
        job = await run_job("document", str(i))
        failed += job.status != "succeeded"
        print(f"  {job.status}: {title[:70]} ({job.chunks_indexed} chunks) {job.error or ''}", flush=True)
    await dispose_engine()
    return 1 if failed else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--approve", metavar="USERNAME", required=True, help="administrator recorded as the approver")
    sys.exit(asyncio.run(main(ap.parse_args().approve)))
