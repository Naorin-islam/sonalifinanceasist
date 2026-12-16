"""Directory answers built without the LLM (DIRECTORY_DIRECT_ANSWERS)."""
from app.rag.directory import direct_answer

HEAD = {"name": "Bagerhat Branch", "district": "Bagerhat", "routing_number": "200010074", "phone": "01700000000"}
BAZAR = {"name": "Bazar Branch", "district": "Bagerhat", "routing_number": "200010858"}


def test_detail_question_returns_only_the_named_branch():
    a = direct_answer("branch", "What is the routing number of Bagerhat branch?", [BAZAR, HEAD], "en")
    assert "200010074" in a and "200010858" not in a and "[1]" in a


def test_bangla_question_matches_english_record():
    a = direct_answer("branch", "বাগেরহাট শাখার রাউটিং নম্বর কত?", [HEAD, BAZAR], "bn")
    assert "200010074" in a and "200010858" not in a and "রাউটিং নম্বর" in a


def test_area_question_lists_every_entry():
    a = direct_answer("branch", "Branches in Bagerhat", [HEAD, BAZAR], "en")
    assert "Bagerhat Branch" in a and "Bazar Branch" in a


def test_missing_detail_is_stated_not_invented():
    a = direct_answer("branch", "SWIFT code of Bagerhat branch", [HEAD], "en")
    assert "SWIFT code: not available" in a and "16639" in a


def test_unknown_branch_is_reported():
    a = direct_answer("branch", "Motijheel branch Bagerhat phone number", [HEAD], "en")
    assert a.startswith('No entry named "motijheel"')


def test_question_without_a_place_is_left_to_the_llm():
    assert direct_answer("branch", "Can I get a loan from any branch?", [HEAD], "en") is None


def test_place_missing_from_the_directory():
    assert "Gulshan" in direct_answer("atm", "ATM in Gulshan", [], "en")
    assert direct_answer("branch", "What are the branch opening hours?", [], "en") is None


def test_bangla_banking_terms_are_translated_for_search():
    from app.rag.gazetteer import english_terms
    assert english_terms("সঞ্চয়ী হিসাব খুলতে সর্বনিম্ন কত টাকা লাগে?") == "savings account minimum"
    assert english_terms("What is a loan?") == ""
