"""Banglish (Bangla typed in English letters): detect it and turn the common words into Bangla script.

Only everyday question words and banking words are converted. Names of places, branches and products stay in
English letters, which is how the directory and the official pages write them.
"""
import re

WORDS = {
    "আমি": "ami", "আমার": "amar amr", "আমাকে": "amake amk", "আপনি": "apni", "আপনার": "apnar", "তুমি": "tumi",
    "তোমার": "tomar", "কে": "ke", "কী": "ki kii kee", "কত": "koto kto kot", "কোথায়": "kothay kothai kothae kotay",
    "কীভাবে": "kivabe kibhabe kemne kmne kibabe", "কেন": "keno", "কোন": "kon", "কখন": "kokhon kokhn", "জন্য": "jonno jonne jnno",
    "লাগে": "lage", "লাগবে": "lagbe", "আছে": "ache ase achhe", "চাই": "chai", "চান": "chan", "নিতে": "nite",
    "পাব": "pabo", "পারি": "pari", "পারব": "parbo", "খুলতে": "khulte", "খুলব": "khulbo", "করতে": "korte",
    "করব": "korbo", "হবে": "hobe", "দরকার": "dorkar", "টাকা": "taka tk", "হার": "har", "বলুন": "bolun bolen bolo bolben janan janaben dekhan dekhao diben den dao",
    "জানতে": "jante", "শাখা": "shakha sakha", "শাখার": "shakhar sakhar", "নম্বর": "nombor nambar", "ঠিকানা": "thikana",
    "সর্বনিম্ন": "sorbonimno shorbonimno", "সর্বোচ্চ": "sorboccho shorboccho", "কাগজপত্র": "kagojpotro kagoj kagojpatro",
    "সঞ্চয়ী": "sonchoyi shonchoyi", "হিসাব": "hisab hishab", "আমানত": "amanot", "ঋণ": "rin", "লোন": "lon",
    "সুদের": "suder shuder", "সুদ": "sud shud", "মুনাফা": "munafa", "মেয়াদ": "meyad", "কিস্তি": "kisti",
    "যোগ্যতা": "joggota jogyota", "জমা": "joma", "সুবিধা": "subidha shubidha", "সেবা": "sheba", "জামানত": "jamanot jamanat", "নারী": "nari mohila", "কবে": "kobe", "মালিক": "malik", "বাকি": "baki", "আজ": "aj ajke", "কিভাবে": "kibhave", "অভিযোগ": "ovijog obhijog",
}
# banking words that Bangla speakers keep in English
MIXED = {"সঞ্চয়ী হিসাব": r"savings?\s+(?:account|acc?|একাউন্ট)", "চলতি হিসাব": r"current\s+(?:account|acc?)",
         "পার্সোনাল লোন": r"personal\s+lo(?:an|n)", "ন্যানো লোন": r"nano\s+lo(?:an|n)",
         "স্কুল ব্যাংকিং হিসাব": r"school\s+banking(?:\s+account)?", "কাগজপত্র": r"documents?|papers?",
         "সর্বনিম্ন": r"minimum", "সর্বোচ্চ": r"maximum", "এফডিআর": r"fdr", "ডিপিএস": r"dps",
         "ক্রেডিট কার্ড": r"credit\s+card", "ডেবিট কার্ড": r"debit\s+card", "লকার": r"locker", "এসএমই": r"sme",
         "এসএমএস": r"sms", "একাউন্ট": r"accounts?|acc", "লোন": r"loans?", "ব্যালেন্স": r"balance", "চার্জ": r"charges?"}
_TO_BN = {latin: bn for bn, forms in WORDS.items() for latin in forms.split()}
# these spellings are also English words or names, so they never decide the language on their own
_WEAK = {"ke", "ki", "kon", "har", "pari", "chan", "rin", "lon", "sud", "lage", "tk", "ase", "kot", "korte"}
_ENGLISH = {"the", "is", "are", "what", "how", "where", "which", "who", "does", "do", "of", "for", "can", "to", "please",
            "a", "an", "my", "in", "with", "and"}
_WORD = re.compile(r"[A-Za-z]+")


def is_banglish(text: str) -> bool:
    words = [w.lower() for w in _WORD.findall(text)]
    if not words or re.search(r"[ঀ-৿]", text):
        return False
    strong = sum(w in _TO_BN and w not in _WEAK for w in words)
    weak = sum(w in _WEAK for w in words)
    english = sum(w in _ENGLISH for w in words)
    return (strong > 0 or weak > 1 or (weak == 1 and "ki" in words)) and strong * 2 + weak > english


def to_bangla(text: str) -> str:
    for bn, rx in MIXED.items():
        text = re.sub(rf"\b(?:{rx})(?:er|e|r)?\b", bn, text, flags=re.I)
    return _WORD.sub(lambda m: _TO_BN.get(m.group(0).lower(), m.group(0)), text)
