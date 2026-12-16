"""A quoted answer must cover the question; otherwise the assistant says it does not know."""
from app.rag.classifier import classify
from app.rag.evidence import analyse, choose, rows_only
from app.rag.retriever import Candidate


def cand(title, text, dense, category="deposit"):
    return Candidate(title, text, title, category, None, "d", None, dense_score=dense, via={"dense"})


SAVINGS = cand("Deposit Accounts", "Savings Account\nInterest-bearing local currency account.\n"
               "Minimum initial deposit: BDT 1,000.\nCheque book and debit card for every customer.", 0.60)
SCHOOL = cand("Rules", "School banking account; Minimum deposit (BDT): 100; Converts to Savings Account at age 18; "
              "Student documents: birth certificate, student ID card and recent photographs", 0.65)
LOCKER = cand("locker.php", "Secured Locker Service is provided in some branches. Customers may avail this service. "
              "Additional 15% VAT applicable along with charges", 0.70, "service")


def pick(question, *cands):
    return choose(analyse(question), list(cands), 0.45, 0.6)


def test_savings_question_gets_the_savings_section():
    assert pick("সঞ্চয়ী হিসাব খুলতে কত টাকা লাগে?", SCHOOL, SAVINGS) is SAVINGS


def test_missing_fact_is_not_answered():
    assert pick("ছোট লকারের বার্ষিক চার্জ কত?", LOCKER) is None  # the page has no amount
    assert pick("কৃষি ঋণের সুদের হার কত?", SAVINGS, SCHOOL) is None
    assert pick("হীরা সঞ্চয় স্কিমের সুদ কত?", SAVINGS) is None  # no such scheme


def test_question_without_known_subject_needs_a_close_match():
    far = cand("Page", "x" * 100, 0.55)
    near = cand("Page", "x" * 100, 0.66)
    assert pick("পাসপোর্ট কোথায় পাব?", far) is None
    assert pick("পাসপোর্ট কোথায় পাব?", near) is near


def test_only_the_rows_of_the_named_scheme_are_quoted():
    text = "Name: Marriage Savings Scheme; Interest Rate: 6.50%\nName: Rural Deposit Scheme; Interest Rate: 6.00%"
    assert rows_only(analyse("ম্যারেজ স্কিমের সুদ কত?"), text) == "Name: Marriage Savings Scheme; Interest Rate: 6.50%"


def test_personal_live_and_other_bank_questions():
    assert classify("আমার সঞ্চয়ী হিসাবে কত টাকা আছে?") == "personal"
    assert classify("What is my account balance?") == "personal"
    assert classify("আজকে ডলারের বিনিময় হার কত?") == "live_rate"
    assert classify("রূপালী ব্যাংকের সুদের হার কত?") == "out_of_scope"
    assert classify("সঞ্চয়ী হিসাবে সুদের হার কত?") == "deposit"
    assert classify("What is the interest rate of a current account?") == "deposit"
