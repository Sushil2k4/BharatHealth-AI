from src.corpus import extract, validate
import pytest


def test_html_excludes_navigation():
    title, stamp, parts = extract(
        "tb",
        b'<h1>Fixture</h1><p>Navigation</p><div class="sf-detail-body-wrapper"><h2>Section</h2><ul><li>One</li><li>Two</li></ul></div>',
    )
    assert (title, stamp, parts) == ("Fixture", None, ["Section", "One", "Two"])


def test_partial_corpus():
    with pytest.raises(ValueError, match="Partial"):
        validate([])


def test_romanization():
    from eval.translation import roman

    assert roman("TB kaise failta hai?") == "TB कैसे फैलता है?"
