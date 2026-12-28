import { useEffect, useState } from "react";
import { api, type Library } from "./api";
import { keys, topics, Print } from "./Atlas";
import study from "../../reports/study9.json";
import safety from "../../reports/safety9.json";

type Arm = Record<string, { n: number; r3: number }>;
type History = {
  direct: { n: number; recall3: number };
  fixed: { recall3: number };
};
const modes = [
  "Collection",
  "Languages",
  "Chunking",
  "Coverage",
  "Safety",
  "Latency",
];
const headings = [
  "What can the assistant read?",
  "When does translation help?",
  "Does the cut change the ranking?",
  "Were the requested sections present?",
  "Did the safety rules respond?",
  "What does a typical time hide?",
];
const languageNames = {
  en: "English",
  hi: "Hindi",
  hinglish: "Hinglish",
  ta: "Tamil",
};
const percent = (n: number) => (n * 100).toFixed(2) + "%";
export default function Exhibit() {
  const [active, select] = useState(0);
  const [rows, set] =
    useState<
      [Library, { summary: { direct: Arm; translated: Arm } }, History]
    >();
  const [failed, error] = useState(false);
  useEffect(() => {
    const c = new AbortController();
    Promise.all([
      api<Library>("library", { signal: c.signal }),
      api<{ summary: { direct: Arm; translated: Arm } }>(
        "report/paired5.json",
        { signal: c.signal },
      ),
      api<History>("report/summary.json", { signal: c.signal }),
    ])
      .then(set)
      .catch(() => {
        if (!c.signal.aborted) error(true);
      });
    return () => c.abort();
  }, []);
  if (!rows)
    return (
      <p role="status">
        {failed
          ? "The comparison records are unavailable. The individual reports follow below."
          : "Opening the research collection…"}
      </p>
    );
  const [catalog, { summary: pair }, old] = rows;
  const total = catalog.passages.length;
  const other = catalog.passages.filter(
    ({ chunk }) => chunk.disease === "general",
  ).length;
  const [complete, n] = study.scores.complete;
  const [intent, turns] = study.scores.intent_ok;
  const times = study.latency_ms;
  return (
    <section className="exhibit" data-panel={active}>
      <div className="folioNo">Research plates　 /　 0{active + 1} of 06</div>
      <div className="plateSelector">
        {modes.map((name, i) => (
          <button
            key={name}
            aria-pressed={i === active}
            onClick={() => select(i)}
          >
            {name}
          </button>
        ))}
      </div>
      <div className="plateSpace" aria-live="polite" key={active}>
        <h2>{headings[active]}</h2>
        {active === 0 ? (
          <>
            <div className="corpusBars">
              {keys.map((key, i) => {
                const count = catalog.passages.filter(
                  (p) => p.chunk.disease === key,
                ).length;
                return (
                  <div key={key}>
                    <div
                      className="corpusStrip"
                      style={
                        {
                          "--amount": ((100 * count) / total) * 2.6,
                          height: ((100 * count) / total) * 2.6 + "%",
                        } as React.CSSProperties
                      }
                    >
                      <Print index={i} />
                    </div>
                    <span>{count}</span>
                    <small>{topics[i]}</small>
                  </div>
                );
              })}
            </div>
            <p>
              {total} indexed passages from{" "}
              {Object.keys(catalog.sources).length} documents, including {other}{" "}
              general passage outside the five volumes. Bar length shows the
              passage count for each topic. A larger collection can still miss a
              specific question.
            </p>
          </>
        ) : active === 1 ? (
          <>
            <div className="pairedPlot">
              <div className="pairedKey">
                <span>Recall@3</span>
                <span>Direct</span>
                <span>IndicTrans2 first</span>
              </div>
              {Object.entries(languageNames).map(([key, name]) => {
                const d = pair.direct[key],
                  t = pair.translated[key];
                return (
                  <div key={key}>
                    <span>
                      {name} · {d.n}
                    </span>
                    <span>
                      <i style={{ width: percent(d.r3) }} />
                      {percent(d.r3)}
                    </span>
                    <span>
                      <i style={{ width: percent(t.r3) }} />
                      {percent(t.r3)}
                    </span>
                  </div>
                );
              })}
            </div>
            <p>
              Phase 5 paired replay · 120 supported questions across all splits.
              Compare methods within each row. English and Hindi were already at
              the ceiling. Translation can change meaning, so this is an offline
              comparison.
            </p>
          </>
        ) : active === 2 ? (
          <>
            <div className="cutPlot">
              {[
                ["Sections", old.direct.recall3],
                ["48 words", old.fixed.recall3],
              ].map(([method, value]) => (
                <div key={method}>
                  <span>{method}</span>
                  <strong>{percent(+value)}</strong>
                  <div style={{ width: percent(+value) }} />
                </div>
              ))}
            </div>
            <p>
              Earlier direct benchmark · {old.direct.n} supported test
              questions. The section-aware index retrieved a larger share of the
              expected evidence at three results. The fixed-size alternative
              used 48-word chunks.
            </p>
          </>
        ) : active === 3 ? (
          <>
            <div className="caseSheet">
              {(
                [
                  [complete, n, "Complete sections"],
                  [intent, turns, "Intent agreement"],
                ] as const
              ).map(([actual, count, title]) => (
                <div key={title}>
                  <span>
                    {title}　 {actual} / {count}
                  </span>
                  <div aria-hidden="true">
                    {Array.from({ length: count }, (_, i) => (
                      <i key={i} data-filled={i < actual} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
            <p>
              Challenge 9 · Counts grouped by outcome. Intent was scored across
              all turns. Completeness used only supported turns. A cited section
              alone cannot establish that the answer is correct.
            </p>
          </>
        ) : active === 4 ? (
          <>
            <div className="caseSheet">
              {[
                [safety.positive, safety.miss.length],
                [safety.n - safety.positive, safety.false_alarm.length],
              ].map(([count, miss], j) => (
                <div key={j}>
                  <span>
                    {j ? "Other cases" : "Emergency cases"}　 {count - miss} /{" "}
                    {count} correct
                  </span>
                  <div aria-hidden="true">
                    {Array.from({ length: count }, (_, i) => (
                      <i key={i} data-filled={i < count - miss} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
            <p>
              Historical safety regression · {safety.n} synthetic cases.{" "}
              {safety.miss.length} missed emergencies and{" "}
              {safety.false_alarm.length} false alarms. Unseen phrasing can
              still escape the rules.
            </p>
          </>
        ) : (
          <>
            <div className="timePlot">
              {Object.entries(times).map(([name, ms]) => (
                <div key={name}>
                  <span>{name}</span>
                  <strong>{ms} ms</strong>
                  <i style={{ left: percent(ms / times.max) }} />
                </div>
              ))}
            </div>
            <p>
              Challenge 9 · Recorded turn times on a linear scale from zero to
              the maximum. A low median hides slower requests. These are backend
              observations on a synthetic workload.
            </p>
          </>
        )}
      </div>
      <details className="method">
        <summary>What remains unverified?</summary>
        <p>
          Clinical and native-language review is pending. The source collection,
          search method and evaluation questions differ between experiments.
          Scores from separate studies cannot measure the effect of one change.
        </p>
      </details>
    </section>
  );
}
