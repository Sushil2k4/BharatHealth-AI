import { useState } from "react";
import scores from "../../reports/study9.json";
import { ArrowUpRight } from "lucide-react";

const results = [
  ["Expected action", scores.scores.action_ok],
  ["Intent agreement", scores.scores.intent_ok],
  ["Language selection", scores.scores.lang_ok],
  ["All requested sections", scores.scores.complete],
  ["Explicit references", scores.scores.explicit_reference],
  ["Emergency detection", scores.scores.escalate],
  ["Required refusals", scores.scores.refuse],
] as const;
export function Study9() {
  const [selection, select] = useState(0);
  return (
    <section className="study10">
      <div>
        <div className="kicker">Phase 09　·　Challenge 9</div>
        <h2>Conversation quality</h2>
        <p>
          48 synthetic turns across 40 conversations. These automated checks
          test the research prototype. Independent clinical and language review
          is pending.
        </p>
        <a
          className="link"
          href="https://github.com/Sushil2k4/BharatHealth-AI/blob/main/docs/EVALUATION_METHODOLOGY.md"
        >
          Evaluation method <ArrowUpRight size={16} />
        </a>
      </div>
      <div>
        {results.map(([name, [count, total]]) => (
          <div className="metric10" key={name}>
            <span>{name}</span>
            <span aria-hidden="true">
              <i style={{ width: (count / total) * 100 + "%" }} />
            </span>
            <b>
              {count} / {total}
            </b>
          </div>
        ))}
      </div>
      <div className="notes10">
        <div className="tabs">
          {["Retrieval", "Intent experiment", "Translation"].map((t, i) => (
            <button
              key={t}
              aria-pressed={selection === i}
              onClick={() => select(i)}
            >
              {t}
            </button>
          ))}
        </div>
        <p aria-live="polite">
          {
            [
              "Direct E5 Recall@3 was " +
                (scores.direct.r3 * 100).toFixed(2) +
                "% across 22 supported turns and 61 passages. This ranking uses the raw query. The assistant can run additional section searches with context.",
              "On Phase 8 development data, nearest E5 prototypes identified 13 of 20 dialogue intents but also routed 12 other turns to dialogue. The local router handled all 20 known examples. The prototype remains offline.",
              "IndicTrans2 changed the meaning of a Tamil mosquito-net question. A local guard rejected the translation. The translation-first research arm is separate from conditional runtime fallback.",
            ][selection]
          }
        </p>
      </div>
    </section>
  );
}
