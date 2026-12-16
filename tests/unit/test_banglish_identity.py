"""Identity questions, Banglish input and the layout of quoted sources."""
import pytest

from app.rag.banglish import is_banglish, to_bangla
from app.rag.classifier import classify
from app.services.chat_service import format_quote


@pytest.mark.parametrize("q", ["tumi k", "tumi ke?", "apni ke", "Who are you?", "তুমি কে?", "tomar nam ki", "What can you do?",
                               "apni ki korte paren", "আপনার নাম কী?"])
def test_identity(q):
    assert classify(q) == "identity"


@pytest.mark.parametrize("q", ["personal loan er jonno ki ki kagoj lagbe", "Bagerhat branch er routing number koto",
                               "savings account khulte koto taka lage", "atm kothay ache"])
def test_banglish_detected(q):
    assert is_banglish(q)


@pytest.mark.parametrize("q", ["What is the routing number of Bagerhat branch?", "How do I open an account?", "personal loan",
                               "ATM in Dhaka", "বাগেরহাট শাখা কোথায়?", "Who are the directors?"])
def test_other_languages_are_not_banglish(q):
    assert not is_banglish(q)


def test_banglish_keeps_names_and_intent():
    q = to_bangla("Bagerhat branch er routing number koto")
    assert "Bagerhat" in q and "কত" in q and classify(q) == "branch"
    assert "পার্সোনাল লোন" in to_bangla("personal loan er jonno ki lagbe")


def test_quote_starts_at_the_section_and_lists_items():
    text = ("Applicants must meet the score and must not have\nclassified loans.\nRequired Documents\n"
            "Photocopy of National ID card.\ne-TIN certificate.")
    assert format_quote(text, "personal loan required documents") == (
        "**Required Documents**\n- Photocopy of National ID card.\n- e-TIN certificate.")
    assert "must not have classified loans." in format_quote(text)
