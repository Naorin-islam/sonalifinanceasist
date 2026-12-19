"""Bilingual lexicon-based intent classifier (FR-RAG-01). Deterministic, fast, testable."""
import re

LEXICON: dict[str, list[str]] = {
    "atm": [r"\batms?\b", r"cash\s*machine", r"এটিএম", r"বুথ"],
    "branch": [r"\bbranch(es)?\b", r"swift", r"routing", r"office\s*hours?", r"opening\s*time", r"শাখা", r"ব্রাঞ্চ",
               r"অফিস"],
    "loan": [r"\bloans?\b", r"\bcredit\b", r"\badvance", r"\bemi\b", r"borrow", r"mortgage", r"cmsme", r"\bsme\b",
             r"nano", r"udyog", r"ঋণ", r"লোন", r"কিস্তি", r"ধার"],
    "deposit": [r"deposit", r"saving", r"\bdps\b", r"\bfdr?\b", r"fixed", r"scheme", r"account", r"hajj",
                r"interest\s*rate", r"profit\s*rate", r"আমানত", r"সঞ্চয়", r"ডিপিএস", r"এফডিআর", r"হিসাব", r"অ্যাকাউন্ট",
                r"একাউন্ট", r"স্কিম", r"মুনাফা", r"সুদ"],
    "service": [r"\bcard\b", r"debit", r"remit", r"internet\s*banking", r"i-?banking", r"\bapps?\b", r"mobile",
                r"e-?sheba", r"wallet", r"\bsms\b", r"locker", r"payment", r"bill", r"binimoy", r"transfer", r"swift",
                r"কার্ড", r"রেমিট্যান্স", r"রেমিটেন্স", r"প্রবাসী", r"অ্যাপ", r"লকার", r"সেবা", r"বিল", r"ইন্টারনেট"],
    "policy": [r"polic", r"charges?", r"\bfees?\b", r"\bcost\b", r"complain", r"grievance", r"rules?", r"guideline",
               r"নীতি", r"চার্জ", r"ফি", r"অভিযোগ", r"নিয়ম"],
    "faq": [r"\bfaq\b", r"how\s+(do|can)\s+i", r"কিভাবে", r"কীভাবে"],
}
GREETING = re.compile(r"^\s*(hi|hello|hey|salam|ass?alamu?\s*(o\s*)?alai?kum|kemon\s+(acho|achen|aso|asen)|dhonn?obad|কেমন\s+(আছো|আছেন|আছ)|good\s*(morning|afternoon|evening)|thanks?|thank\s*you|"
                      r"হ্যালো|হাই|আসসালামু?\s*আলাইকুম|সালাম|ধন্যবাদ|শুভ\s*(সকাল|সন্ধ্যা))[\s!.,।?]*$", re.I)
IDENTITY = re.compile(
    r"^\s*((who|what)\s+(are|r)\s+(you|u)|what(\s+is|'s)\s+your\s+name|introduce\s+yourself|what\s+(can|do)\s+you\s+do|"
    r"how\s+can\s+you\s+help(\s+me)?|(tumi|apni|tmi)\s+(k|ke|ki)|(tomar|apnar)\s+(nam|name|porichoy)(\s+(ki|k))?|"
    r"(tumi|apni)\s+(ki|k)\s+(ki\s+)?(koro|koren|korte\s+(paro|paren))|"
    r"(তুমি|আপনি)\s+(কে|কি|কী)|(তোমার|আপনার)\s+(নাম|পরিচয়|পরিচয়)(\s+(কি|কী))?|"
    r"(তুমি|আপনি)\s+(কি|কী)\s+((কি|কী)\s+)?(করো|কর|করেন|করতে\s+(পারো|পার|পারেন)))[\s!.,।?]*$", re.I)
# "is this the official site?" must get a fixed answer: the LLM once said yes. Questions that ask for the address of the
# official site, or about official fees and documents, do not match.
_SELF_BN = r"(এটা|এটি|এইটা|এটাই|তুমি|আপনি|তোমরা|আপনারা|এই\s+(ওয়েব\s*সাইট|ওয়েব\s*সাইট|সাইট|চ্যাটবট|অ্যাপ|পেজ)\S*)"
_OFFICIAL_BN = r"(অফিসিয়াল|অফিসিয়াল|অফিশিয়াল|অফিশিয়াল|দাপ্তরিক|আসল)"
_SITE = r"(web\s*site|site|chat\s*bot|bot|app|page|assistant|service)"
OFFICIAL = re.compile(
    rf"^\s*(is|are)\s+(this|it|you|u)\b(\s+{_SITE})?.{{0,40}}\b(official|real\s+(web|site|sonali)\w*|(run|owned|made)\s+by|(from|part\s+of)\s+(the\s+)?(sonali\s+)?bank)\b"
    rf"(?!\s+(fee|rate|charge|document|form)).{{0,40}}$|"
    rf"^\s*(this|it)\s+is\b.{{0,30}}\bofficial\b.{{0,40}}\?\s*$|"
    rf"^\s*(are\s+you|do\s+you\s+work\s+for)\s+sonali\s+bank\b.{{0,20}}$|"
    rf"^\s*(eta|eita|eti|tumi|apni|ei\s+{_SITE}(\s*(ta|ti))?)\s+(ki\s+)?.{{0,40}}\b(official|ashol|asol)\b.{{0,40}}$|"
    rf"^\s*{_SELF_BN}.{{0,40}}{_OFFICIAL_BN}.{{0,40}}$", re.I)
OUT_OF_SCOPE = re.compile(r"\b(weather|cricket|football|movie|song|recipe|politic|election|joke|poem|(?<!swift )(?<!branch )(?<!routing )code|python|"
                          r"bitcoin|crypto)\b|আবহাওয়া|ক্রিকেট|সিনেমা|গান|রাজনীতি|নির্বাচন|কৌতুক|কবিতা", re.I)
# the customer's own account: the assistant has no access to it
PERSONAL = re.compile(r"\bmy\b.{0,30}\b(balance|statement|transactions?)\b|how\s+much\b.{0,20}\bin\s+my\s+(\w+\s+)?account|"
                      r"আমার.{0,30}(ব্যালেন্স|স্টেটমেন্ট|লেনদেন)|আমার.{0,20}(হিসাব|একাউন্ট|অ্যাকাউন্ট).{0,12}কত\s*টাকা\s*(আছে|জমা)|"
                      r"আমার.{0,30}(ঋণ|লোন|কিস্তি|কার্ড).{0,20}(বাকি|বকেয়া|বকেয়া)", re.I)
# figures that change every day are not in the knowledge base
LIVE = re.compile(r"(আজ|এখন|বর্তমান|today|current).{0,40}(রেট|দাম|দর\b|ভরি|বিনিময়|বিনিময়|exchange\s+rate|share\s+price|gold\s+price)|"
                  r"(ডলার|ইউরো|পাউন্ড|রিয়াল|রিয়াল|dollar|euro)\S*\s+(রেট|দাম|দর|বিনিময়|বিনিময়|rate)|শেয়ারের\s*দাম|শেয়ারের\s*দাম", re.I)
OTHER_BANK = re.compile(r"(রূপালী|জনতা|অগ্রণী|পূবালী|ব্র্যাক|ডাচ.?বাংলা|সিটি|উত্তরা)\s+ব্যাংক|\b(rupali|janata|agrani|pubali|brac|dutch.?bangla|city)\s+bank", re.I)
BANK_HINT = re.compile(r"bank|sonali|ব্যাংক|সোনালী|টাকা|taka|\btk\b|bdt", re.I)
_COMPILED = {k: [re.compile(p, re.I) for p in v] for k, v in LEXICON.items()}
CATEGORY_FOR_INTENT = {"deposit": "deposit", "loan": "loan", "service": "service", "branch": "branch", "atm": "atm",
                       "faq": "faq", "policy": "policy"}


def classify(text: str) -> str:
    if GREETING.match(text):
        return "greeting"
    if IDENTITY.match(text):
        return "identity"
    if OFFICIAL.match(text):
        return "official"
    if OTHER_BANK.search(text) and not re.search(r"sonali|সোনালী", text, re.I):
        return "out_of_scope"
    if PERSONAL.search(text):
        return "personal"
    if LIVE.search(text):
        return "live_rate"
    scores = {k: sum(len(rx.findall(text)) for rx in rxs) for k, rxs in _COMPILED.items()}
    best = max(scores, key=lambda k: scores[k])
    if scores[best] == 0:
        if OUT_OF_SCOPE.search(text) and not BANK_HINT.search(text):
            return "out_of_scope"
        return "general"
    if OUT_OF_SCOPE.search(text) and not BANK_HINT.search(text) and scores[best] < 2:
        return "out_of_scope"
    # specific beats generic when tied: atm > branch > loan > deposit > service > policy > faq
    order = ["atm", "branch", "loan", "deposit", "service", "policy", "faq"]
    top = max(scores.values())
    return next(k for k in order if scores[k] == top)
