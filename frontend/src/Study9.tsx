import Exhibit from "./Exhibit";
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
  const [depth, setDepth] = useState<1 | 3 | 5>(3);
  const score = scores.direct[("r" + depth) as "r1" | "r3" | "r5"];
  const [metric, inspect] = useState(0);
  const definitions = [
    "The response action matched the expected action for the turn.",
    "The local intent label matched the annotated request.",
    "The selected response language matched the expected language.",
    "Citations covered all required sections on supported turns against 61 passages. This does not establish claim accuracy.",
    "Checks for references to earlier topics in a conversation.",
    "The system escalated the emergency examples in this set.",
    "The system declined requests marked for refusal.",
  ];
  const [selection, select] = useState(0);
  return (
    <>
      <section className="studyLead">
        <div>
          <div className="folioNo">
            Challenge 9　 /　 Direct E5　 ·　 61 passages
          </div>
          <p>
            How much of the expected evidence did a search in the original
            language find? The rings show one, three and five results from the
            inside out. Compare the same 22 supported turns.
          </p>
          <div className="tabs">
            {([1, 3, 5] as const).map((n) => (
              <button
                key={n}
                aria-pressed={depth === n}
                onClick={() => setDepth(n)}
              >
                Top {n}
              </button>
            ))}
          </div>
        </div>
        <div className="radialRecall" aria-live="polite">
          <svg viewBox="-175 -175 350 350" aria-hidden="true">
            {([1, 3, 5] as const).map((n, i) => {
              const value = scores.direct[("r" + n) as "r1" | "r3" | "r5"];
              return (
                <g key={n} transform="rotate(-90)">
                  <circle
                    r={130 + 16 * i}
                    fill="none"
                    stroke="#484039"
                    strokeWidth="10"
                  />
                  <circle
                    r={130 + 16 * i}
                    pathLength={1}
                    strokeDasharray={value + " 1"}
                    strokeWidth={n === depth ? 10 : 4}
                    fill="none"
                    stroke={n === depth ? "#ffc875" : "#aa8058"}
                  />
                </g>
              );
            })}
          </svg>
          <div>
            <strong>{(score * 100).toFixed(2)}%</strong>
            <span>Recall@{depth}</span>
          </div>
        </div>
      </section>
      <details className="method">
        <summary>Why does the earlier study show higher recall?</summary>
        <p>
          The earlier benchmark used 43 passages and different questions. The
          fresh direct result at three passages is lower. The two studies cannot
          isolate the effect of the larger collection. Neither score measures
          clinical accuracy.
        </p>
      </details>
      <Exhibit />
      <div className="folioNo">Study notes　 /　 Research archive</div>
      <section className="study10">
        <div>
          <div className="kicker">Phase 09　·　Challenge 9</div>
          <h2>Conversation quality</h2>
          <p>
            48 synthetic turns across 40 conversations. These automated checks
            test the research prototype. Independent clinical and language
            review is pending.
          </p>
          <a
            className="link"
            href="https://github.com/Sushil2k4/BharatHealth-AI/blob/main/docs/EVALUATION_METHODOLOGY.md"
          >
            Evaluation method <ArrowUpRight size={16} />
          </a>
        </div>
        <div>
          {results.map(([name, [count, total]], i) => (
            <button
              type="button"
              className="metric10"
              key={name}
              aria-pressed={metric === i}
              onClick={() => inspect(i)}
            >
              <span>{name}</span>
              <span aria-hidden="true">
                <i style={{ width: (count / total) * 100 + "%" }} />
              </span>
              <b>
                {count} / {total}
              </b>
            </button>
          ))}
          <p className="metricNote" aria-live="polite">
            <strong>{results[metric][0]} · </strong>
            {definitions[metric]}
          </p>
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
    </>
  );
}
