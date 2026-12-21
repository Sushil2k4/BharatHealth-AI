"""Count matched warning concepts in the locked passage. No clinical scoring."""

from pathlib import Path
import json
from src.corpus import load
from src.safety import LANGS
from src.phrases import claim
from src.warnings8 import SIGNS, detailed_warning


def review():
    c = next(c for c in load() if c.id == "dengue_when_to_seek_help_67c3d9687fcf")
    # Short copy was retained for routine injection. These are shorthand
    # lexical anchors. Generic bleeding alone does not identify either site.
    anchors = {
        "en": ["severe abdominal pain", "persistent vomiting", "rapid breathing"],
        "hi": ["पेट में तेज दर्द", "लगातार उल्टी", "तेज सांस"],
        "hinglish": ["pet mein tez dard", "lagatar ulti", "tez saans"],
        "ta": ["கடும் வயிற்று வலி", "தொடர் வாந்தி", "வேகமான சுவாசம்"],
    }
    rows = []
    for i, lang in enumerate(LANGS):
        body = detailed_warning(c, lang)
        old = claim(c, lang)
        for j, sign in enumerate(SIGNS):
            phrase = sign.split("|")[i]
            source = sign.split("|")[0]
            assert source in c.text
            rows.append(
                dict(
                    language=lang,
                    anchor=source,
                    rendered=phrase,
                    short_match=j < 3 and anchors[lang][j].casefold() in old.casefold(),
                    explicit_match=phrase in body.split("• ") or "• " + phrase + "\n" in body,
                    review=None,
                )
            )
    return dict(
        source=c.id,
        concepts=len(SIGNS),
        short=sum(r["short_match"] for r in rows),
        detailed=sum(r["explicit_match"] for r in rows),
        human_review=None,
        rows=rows,
    )


if __name__ == "__main__":
    out = review()
    Path("reports/claims8.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    print(out["short"], out["detailed"])
