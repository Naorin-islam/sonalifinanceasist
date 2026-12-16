"""Chooses the passage to quote, and decides when no passage answers the question.

Vector search always returns the nearest text, even when nothing relevant exists. Before a passage is quoted
word for word it must mention what the question is about (subject) and contain the kind of fact asked for (detail).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


def _n(s: str) -> str:
    return unicodedata.normalize("NFD", s).lower()


@dataclass(frozen=True)
class Concept:
    ask: str            # pattern in the question (Bangla or English)
    search: str         # English wording added to the search
    proof: str          # pattern the passage must contain
    row: bool = False   # one row of a list: quote only the matching rows


SUBJECTS = [
    # accounts and deposit schemes
    Concept("সঞ্চয়ী হিসাব|সঞ্চয়ী অ্যাকাউন্ট|সেভিংস (অ্যা|এ)কাউন্ট|সেভিংস হিসাব", "savings account", "savings a"),
    Concept("চলতি হিসাব|চলতি (অ্যা|এ)কাউন্ট|কারেন্ট (অ্যা|এ)কাউন্ট", "current account", "current a|current,"),
    Concept("স্কুল ব্যাংকিং|ছাত্র|শিক্ষার্থী|স্টুডেন্ট (অ্যা|এ)", "school banking account", "school banking"),
    Concept("ফরেন কারেন্সি|বৈদেশিক মুদ্রা(র)? (হিসাব|অ্যা|এ)|ডলার (অ্যা|এ)কাউন্ট|ডলার হিসাব", "foreign currency account minimum balance", "foreign currency"),
    Concept("ডেইলি প্রফিট|দৈনিক মুনাফা", "daily profit account", "daily profit"),
    Concept("এফডিআর|মেয়াদি আমানত|স্থায়ী আমানত", "fixed deposit FDR", "fdr|fixed deposit"),
    Concept("ডিপিএস", "recurring deposit scheme loan facility", "recurring|deposit scheme|rd scheme"),
    Concept("ইসলামী|ইসলামি", "islami banking window", "islami|ইসলামী", False),
    Concept("হজ", "hajj scheme", "hajj|হজ"),
    Concept("বিবাহ|বিয়ে|ম্যারেজ", "marriage savings scheme", "marriage", True),
    Concept("মিলিয়নি|মিলিওনি", "millionaire scheme", "millionaire", True),
    Concept("লাখপতি|লক্ষপতি", "lakhpoti deposit scheme", "lakhpoti", True),
    Concept("অনন্যা", "anannya sonali deposit scheme", "anannya", True),
    Concept("অবসর|রিটায়ারমেন্ট", "retirement savings scheme", "retirement", True),
    Concept("শিক্ষা (আমানত|সঞ্চয়|ডিপোজিট)|এডুকেশন ডিপোজিট", "education deposit scheme", "education deposit", True),
    Concept("চিকিৎসা|মেডিকেয়ার|মেডিকেল", "medicare deposit scheme", "medicare|medical deposit", True),
    Concept("পল্লী|গ্রামীণ", "rural deposit scheme", "rural", True),
    Concept("স্বাধীন সঞ্চয়", "shawdhen sanchay scheme", "shawdhen", True),
    Concept("প্রবাসী বন্ধন|প্রবাসী বন্ধন", "probashi bandhan scheme", "probashi", True),
    # loans
    Concept("পার্সোনাল লোন|পার্সোনাল ঋণ|ব্যক্তিগত (ঋণ|লোন)", "personal loan", "personal loan"),
    Concept("ন্যানো", "digital nano loan", "nano"),
    Concept("এসএমই|এস এম ই", "SME loan amount", "sme"),
    Concept("উদ্যোগ", "UDYOG scheme", "udyog"),
    Concept("ক্ষুদ্রঋণ|ক্ষুদ্র ঋণ|মাইক্রো ক্রেডিট", "micro credit", "micro.?credit"),
    Concept("কৃষি|ফসল", "agricultural loan", "agricultural (loan|credit)|crop loan|কৃষি ঋণ"),
    Concept("গৃহ|হোম লোন|বাড়ি|ফ্ল্যাট", "home loan", "home loan|hous(e|ing).{0,12}loan|গৃহ"),
    Concept("গাড়ি|কার লোন|মোটরসাইকেল", "car loan", "car loan|vehicle loan|auto loan"),
    Concept("শিক্ষা (ঋণ|লোন)|স্টুডেন্ট লোন|এডুকেশন লোন", "education loan", "(education|student) loan"),
    Concept("স্বর্ণ|সোনার|গোল্ড", "gold loan", "gold loan|স্বর্ণ"),
    Concept("শিল্প", "industrial finance", "industrial"),
    Concept("গ্যারান্টর|জামিনদার", "guarantor documents", "guarantor"),
    Concept("নারী|মহিলা", "women entrepreneurs collateral-free", "women|female|নারী|মহিলা"),
    # cards and services
    Concept("লকার", "locker service charge", "locker|লকার"),
    Concept("এসএমএস|মেসেজ অ্যালার্ট", "SMS banking alert fee", "sms"),
    Concept("ভিসা সিলভার", "Visa Silver credit card", "visa silver"),
    Concept("ক্রেডিট কার্ড", "credit card", "credit card"),
    Concept("ডেবিট কার্ড", "debit card balance enquiry", "debit card"),
    Concept("ই.?ওয়ালেট", "Sonali eWallet", "e.?wallet|ওয়ালেট"),
    Concept("ই.?সেবা", "Sonali eSheba", "e.?sheba|ই.?সেবা"),
    Concept("কর্পোরেট আই", "Sonali Corporate iBanking", "ibanking"),
    Concept("পেমেন্ট গেটওয়ে", "Sonali Payment Gateway", "payment gateway|পেমেন্ট গেটওয়ে"),
    Concept("blaze|ব্লেজ", "BLAZE remittance", "blaze"),
    Concept("আইটি", "IT & Card Related Support", "card (related )?support"),
    Concept("এক্সচেঞ্জ হাউ", "number of exchange houses", "exchange houses?"),
    Concept("এক্সচেঞ্জ কো", "Sonali Exchange Co. Inc. USA incorporated", "sonali exchange co"),
    Concept("ইউটিলিটি|বিদ্যুৎ বিল|গ্যাস বিল|পানির বিল", "utility bill payment", "utility|electricity bill|gas bill"),
    Concept("সিকিউরিটিজ|ট্রেজারি|বন্ড", "government securities treasury bond", "securities|treasury"),
    Concept("অফশোর", "offshore banking license", "offshore"),
    Concept("মানি লন্ডারিং", "money laundering risk guidelines", "laundering"),
    # the bank itself
    Concept("ইউকে|যুক্তরাজ্য|লন্ডন", "Sonali Bangladesh (UK) Ltd", r"\(uk\)|\buk\b|london"),
    Concept("বিদেশি শাখা|বিদেশে.{0,12}শাখা|ওভারসিজ|ভারতে", "overseas branch Kolkata India", "india", True),
    Concept("রাষ্ট্রায়ত্ত|জাতীয়করণ", "nationalised commercial bank", "nationali|রাষ্ট্রায়ত্ত"),
    Concept("ব্যবস্থাপনা পরিচালক|এমডি", "Managing Director of Sonali Bank PLC", "managing director"),
    Concept("চেয়ারম্যান", "chairman of the board", "chairman|চেয়ারম্যান"),
    Concept("কর্মচারী|কর্মী|কর্মকর্তা.{0,6}সংখ্যা", "number of employees", "(number of|total) employees|কর্মী সংখ্যা"),
    Concept("শেয়ার", "shares shareholders", "share price|buy shares"),
    Concept("মালিক", "owner shareholder government", "মালিকানা"),
    Concept("প্রধান কার্যালয়|হেড অফিস", "Head Office", "head office"),
    Concept("চাকরি|নিয়োগ|বেতন স্কেল|বেতন কত", "recruitment career salary", "recruitment|career|নিয়োগ"),
    Concept("গত বছর|নিট মুনাফা|মোট মুনাফা|বার্ষিক মুনাফা", "annual net profit", "net profit|annual report"),
]
_MONEY = r"(bdt|tk\.?|taka|৳)\s*[\d০-৯]|[\d০-৯]\s*(টাকা|লাখ|লক্ষ|কোটি|lakh|crore)"
DETAILS = [
    Concept("রাউটিং", "routing number", "routing number"),
    Concept("সুদ|মুনাফার হার|ইন্টারেস্ট", "interest rate", r"[\d০-৯]\s*%|interest rate"),
    Concept("জামানত", "collateral", "collateral|security deposit|জামানত"),
    Concept("চার্জ|ফি( |$|\\?)|ফী", "fees charges", rf"({_MONEY}).{{0,40}}vat|fees?:.{{0,60}}[\d০-৯]|no .{{0,30}}(fee|charge)|(fee|charge)[^\n]{{0,40}}({_MONEY})"),
    Concept("কিস্তি", "monthly installment", "installment|কিস্তি"),
    Concept("মেয়াদ|কত মাস|কত বছর", "tenure months years", r"[\d০-৯]\s*(to [\d০-৯]+ )?(month|year|মাস|বছর)|tenure"),
    Concept("কাগজ|ডকুমেন্ট", "required documents", "document|requirement|nid|photograph"),
    Concept("ব্যালেন্স রাখ|ন্যূনতম.{0,8}ব্যালেন্স", "minimum balance", "minimum balance"),
    Concept("(^| )(কবে|কত সালে)( |$)", "", r"(19|20)\d\d|(১৯|২০)[০-৯]{2}"),
    Concept("ফোন|মোবাইল নম্বর|হটলাইন|কোন নম্বরে", "phone hotline contact", r"phone|hotline|16639|\+?880"),
    Concept("কত টাকা|কত ডলার|পরিমাণ কত|লিমিট", "amount", _MONEY + r"|[\d,]{5,}"),
]
# opening an account "with how much" is a question about the first deposit
_OPENING = Concept("(খুল|খোলা|শুরু).*কত (টাকা|ডলার)|(শুরুতে|প্রথমে).*কত টাকা|(সর্বনিম্ন|ন্যূনতম).*জমা",
                   "minimum initial deposit", "minimum (initial )?deposit|minimum balance")
_ACCOUNT = re.compile(_n("হিসাব|(অ্যা|এ)কাউন্ট"))
_SCHEME = re.compile(_n("(স্কিম|ডিপোজিট)"))
_FILLER = {_n(w) for w in ("সোনালী ব্যাংক ব্যাংকের ব্যাংকে একটা একটি কোন কি কী আমি এই নতুন মাসিক ডিপোজিট আমানত সঞ্চয় সঞ্চয়ী "
                           "সেভিংস মুদারাবা সব সকল ভালো আপনাদের রেকারিং সাধারণ বিশেষ").split()}


@dataclass
class Need:
    subjects: list[Concept]
    details: list[Concept]
    unknown_name: bool = False  # names a scheme that the knowledge base does not know

    @property
    def search(self) -> str:
        return " ".join(c.search for c in (*self.subjects, *self.details) if c.search)


def analyse(question: str) -> Need:
    q = _n(question)
    hit = lambda c: re.search(_n(c.ask), q)  # noqa: E731
    subjects, details = [c for c in SUBJECTS if hit(c)], [c for c in DETAILS if hit(c)]
    if hit(_OPENING) and _ACCOUNT.search(q):
        details = [_OPENING] + [d for d in details if d.search != "amount"]
    if len(subjects) > 1:  # "Hajj savings account" is about the Hajj scheme, not the ordinary savings account
        subjects = [s for s in subjects if s.search not in ("savings account", "current account")] or subjects
    m = _SCHEME.search(q)
    unknown = bool(m) and not subjects and any(w not in _FILLER for w in re.findall(r"[^\s?।,]+", q[:m.start()]))
    return Need(subjects, details, unknown)


def choose(need: Need, candidates: list, min_dense: float, plain_min: float):
    """Best candidate that answers the question, or None."""
    if need.unknown_name:
        return None
    best, best_score = None, 0.0
    amount = any(d.search == "amount" for d in need.details)
    for c in candidates:
        if len(c.text) < 90:  # a menu or a bare page title, not an answer
            continue
        text = _n(f"{c.title}\n{c.text}")
        if not all(re.search(_n(s.proof), text) for s in need.subjects):
            continue
        if not all(re.search(_n(d.proof), text) for d in need.details):
            continue
        # without a known subject only the vector score shows relevance, so it has to be clearly high
        if c.dense_score < (min_dense if need.subjects else plain_min) and not (need.subjects and "keyword" in c.via):
            continue
        heads = {ln.strip(" :•-") for ln in _n(c.text).split("\n")}
        score = c.dense_score + 0.1 * any(_n(s.search) in heads for s in need.subjects) \
            + 0.1 * (amount and bool(heads & {"loan amount", "loan limit"})) - 0.05 * (c.category == "faq") \
            + 0.05 * any(re.search(_n(s.proof), _n(c.title)) for s in need.subjects)
        if best is None or score > best_score:
            best, best_score = c, score
    return best


def covers(need: Need, quote: str) -> bool:
    """The laid-out quote still contains every fact asked for."""
    return all(re.search(_n(d.proof), _n(quote)) for d in need.details)


def rows_only(need: Need, text: str) -> str:
    """For a list of schemes keep only the rows of the scheme that was asked about."""
    subs = [s for s in need.subjects if s.row]
    if not subs:
        return text
    parts = [p for ln in text.split("\n") for p in re.split(r"; - (?=name:)", ln)]
    keep = [p.strip() for p in parts if any(re.search(s.proof, _n(p)) for s in subs)]
    return "\n".join(keep) or text
