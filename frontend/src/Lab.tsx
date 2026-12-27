import { Study9 } from "./Study9";
import "./study.css";
import Study7 from "./Study7";
import Study6 from "./Study6";
import Study5 from "./Study5";
import { useState, useEffect } from "react";
import {
  AreaChart,
  Area,
  CartesianGrid,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { api, label, type Answer } from "./api";
type Run = Answer["trace"];
const steps = [
  [
    "input",
    "Question",
    "The server receives the current question with bounded topic and citation metadata. Earlier messages stay in this tab.",
    "",
  ],
  [
    "language",
    "Language & context",
    "Local rules recognize script and common phrases. A selected language controls the answer.",
    "",
  ],
  [
    "emergency",
    "Emergency check",
    "Urgent symptom rules run before throttling, retrieval and providers. Unfamiliar wording can be missed.",
    "Urgent → 112",
  ],
  [
    "intent",
    "Intent guardrail",
    "Diagnosis, dosage, prescriptions and attempts to override the rules stop here.",
    "Restricted → refuse",
  ],
  [
    "scope",
    "Topic & scope",
    "Ambiguous questions can require clarification. The prior topic can resolve a follow-up.",
    "Unclear → clarify",
  ],
  [
    "index",
    "Evidence index",
    "Load the locked Chroma collection and local model. Fail closed on missing evidence.",
    "",
  ],
  [
    "embedding",
    "Multilingual E5",
    "E5 matches the question to English evidence across languages. Only eligible misses may use guarded local IndicTrans2 fallback.",
    "",
  ],
  [
    "retrieval",
    "Cosine search",
    "Single-topic search retrieves three candidates. Multi-section planning can search up to eight topic and section pairs. Similarity is one minus cosine distance.",
    "",
  ],
  [
    "gate",
    "Relevance gate",
    "Require an above-threshold section matching both condition and intent.",
    "No match → abstain",
  ],
  [
    "warning",
    "Warning evidence",
    "Attach the warning passage for the same condition even if absent from the top three.",
    "Missing → abstain",
  ],
  [
    "provider",
    "Gemini or Groq",
    "Only opt-in synthetic examples can request composition. Validate complete facts, language and ordered IDs.",
    "Failure → local",
  ],
  [
    "local",
    "Local evidence",
    "Use localized evidence directly for ordinary questions or as a fallback on provider failure.",
    "",
  ],
  [
    "validation",
    "Response validation",
    "Check the final response against bound summaries. This cannot establish clinical accuracy.",
    "Invalid → abstain",
  ],
  [
    "abstain",
    "Abstain or clarify",
    "Withhold claims if the service, scope or evidence gates stop the request.",
    "",
  ],
  [
    "output",
    "Localized response",
    "Show the result in the selected language. Only supported answers carry source links.",
    "",
  ],
];
function Graph({ trace }: { trace?: Run }) {
  const [active, set] = useState(0);
  const [overview, simplify] = useState(false);
  const chapters = [
    [
      "Ask",
      "The server receives your question and a limited set of context labels. Previous messages stay in the tab.",
      "input",
    ],
    [
      "Check safety",
      "Local rules look for emergencies before any search. They also limit requests for diagnosis or prescriptions.",
      "emergency",
    ],
    [
      "Find sources",
      "For supported questions the assistant searches the local index. A translation may be used if the direct search needs help.",
      "retrieval",
    ],
    [
      "Check support",
      "A close language match alone is insufficient. Missing support can lead to a clarification or no answer.",
      "gate",
    ],
    [
      "Read",
      "Answers use local evidence with citations. External generation is restricted to eligible opt-in developer examples.",
      "output",
    ],
  ];
  const [key, name, desc] = steps[active];
  const state = (id: string) =>
    trace?.stages ? (trace.stages[id] ?? "skipped") : "";
  const timing =
    key === "embedding"
      ? trace?.embedding_ms
      : key === "retrieval"
        ? trace?.search_ms
        : key === "output"
          ? trace?.total_ms
          : undefined;
  return (
    <>
      <p>
        {trace?.stages
          ? "Latest response in this tab · " +
            label((trace.reason ?? "").toLowerCase())
          : "Explore the decision branches. Send a question in Health assistant to see its actual route here."}
      </p>
      <p>
        Safety rules check the question first. If the question is supported, the
        assistant retrieves relevant passages and checks its wording and
        citations. Select a stage to see how it works.
      </p>
      <div className="tabs" aria-label="Architecture detail">
        <button aria-pressed={overview} onClick={() => simplify(true)}>
          Overview
        </button>
        <button aria-pressed={!overview} onClick={() => simplify(false)}>
          Technical stages
        </button>
      </div>
      {overview ? (
        <ol className="pathOverview">
          {chapters.map(([title, description, target], i) => (
            <li key={target}>
              <button
                onClick={() => {
                  set(steps.findIndex(([id]) => id === target));
                  simplify(false);
                }}
              >
                <small>0{i + 1}</small>
                <strong>{title}</strong>
                <span>{description}</span>
                <b>Inspect stage ↗</b>
              </button>
            </li>
          ))}
        </ol>
      ) : (
        <div className="walk">
          <div className="branch">
            {steps.map(([id, title, , exit], i) => (
              <div key={id} className="branchrow">
                <button
                  data-state={state(id)}
                  aria-pressed={active === i}
                  onClick={() => set(i)}
                >
                  <span>{String(i + 1).padStart(2, "0")}</span>
                  {title}
                  <small>{state(id)}</small>
                </button>
                {exit && <small>{exit}</small>}
              </div>
            ))}
          </div>
          <section className="panel inspector" aria-live="polite">
            <small>
              {trace?.stages ? "Latest trace" : "Architecture"} · {active + 1} /{" "}
              {steps.length}
            </small>
            <svg className="stageWave" viewBox="0 0 400 96" aria-hidden="true">
              {Array.from({ length: 17 }, (_, i) => (
                <path
                  key={i}
                  stroke={i < 8 ? "var(--sky)" : "var(--iris)"}
                  d={`M0 ${8 + 5 * i} Q ${active * 19} ${128 - 10 * i} ${20 + active * 25} 48 T400 ${88 - i * 5}`}
                />
              ))}
              <circle cx={20 + active * 25} cy="48" r="6" fill="var(--sun)" />
            </svg>
            <h2>{name}</h2>
            <strong>
              {state(key)}{" "}
              {timing !== undefined && " · " + timing.toFixed(1) + " ms"}
            </strong>
            <p>{desc}</p>
            {key === "provider" && trace?.provider && (
              <p>
                {trace.provider}{" "}
                {trace.provider_error && label(trace.provider_error)}
              </p>
            )}
            {key === "gate" &&
              trace?.top3?.map(([id, v]) => (
                <p key={id}>
                  {id.slice(0, -13).replaceAll("_", " ")} · {v.toFixed(3)}
                </p>
              ))}
            <div className="tabs">
              <button disabled={!active} onClick={() => set(active - 1)}>
                Back
              </button>
              <button
                disabled={active === steps.length - 1}
                onClick={() => set(active + 1)}
              >
                Next
              </button>
            </div>
            {trace?.stages && (
              <small>
                {Object.keys(trace.stages).length} stages recorded · No message
                text shown.
              </small>
            )}
          </section>
        </div>
      )}
    </>
  );
}
type Rates = {
  recall3: number;
  precision3: number;
  mrr3: number;
  answered: number;
  n: number;
};
type Summary = {
  direct: Rates;
  fixed: Rates;
  translated?: Rates;
  language: Record<string, Rates>;
  disease: Record<string, Rates>;
  safety: Record<string, number>;
  dev_curve: { tau: number; recall: number; precision: number; f1: number }[];
  selected: number;
  model: string;
  revision: string;
  threshold: number;
  corpus: string;
  dataset: string;
  distribution: Record<string, number>;
  latency: Record<string, { median: number; p95: number }>;
  confusion: Record<string, Record<string, number>>;
};
type Trace = {
  rows: {
    language: string;
    disease: string;
    split: string;
    times: { total_ms: number };
    top: [string, number][];
    relevant_chunk_ids: string[];
  }[];
};
const percent = (v: number) =>
  Number.isFinite(v) ? (100 * v).toFixed(1) + "%" : "—";
type Study = {
  overall: Rates;
  language: Record<string, Rates>;
  disease: Record<string, Rates>;
  latency_ms: Record<string, number>;
  answers: number;
  checks: { citation: number; warning: number };
};
type Safety = Record<
  string,
  {
    tp: number;
    tn: number;
    fp: number;
    fn: number;
    recall: number;
    specificity: number;
  }
>;
function Report() {
  const [variant, change] = useState(true);
  const [data, save] = useState<[Summary, Trace, Study, Safety]>(),
    [error, fail] = useState(false);
  useEffect(() => {
    Promise.all([
      api<Summary>("report/summary.json"),
      api<Trace>("report/traces.json"),
      api<Study>("report/phase3.json"),
      api<Safety>("report/emergency.json"),
    ])
      .then(save)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p>
        {error
          ? "Results unavailable. Run the offline evaluation first."
          : "Loading recorded experiments…"}
      </p>
    );
  const [d, t, v, safety] = data;
  const shown = variant ? v.overall : d.direct;
  const lang = Object.keys(d.language),
    diseases = Object.keys(d.disease);
  const hist = Array.from({ length: 9 }, (_, i) => ({
    range: i === 8 ? "200+" : String(i * 25),
    requests: t.rows
      .slice(1)
      .filter((r) => Math.min(8, Math.floor(r.times.total_ms / 25)) === i)
      .length,
  }));
  const series = [
    { method: "Sections", ...d.direct },
    { method: "48 words", ...d.fixed },
    ...(d.translated ? [{ method: "Translated", ...d.translated }] : []),
  ];
  const tip = (
    <Tooltip
      contentStyle={{
        background: "var(--paper)",
        borderRadius: 10,
        borderColor: "var(--line)",
      }}
    />
  );
  return (
    <>
      <p>
        Offline retrieval study · {t.rows.length} synthetic questions · Machine
        labels awaiting human review
      </p>
      <div className="tabs">
        <button aria-pressed={!variant} onClick={() => change(false)}>
          Direct · 43 passages
        </button>
        <button aria-pressed={variant} onClick={() => change(true)}>
          Conversational · 43 passages
        </button>
      </div>
      <div className="metrics">
        {Object.entries({
          "Recall@3": shown.recall3,
          "Precision@3": shown.precision3,
          "MRR@3": shown.mrr3,
          Coverage: shown.answered,
        }).map(([k, v]) => (
          <div key={k}>
            <small>{k}</small>
            <strong>{percent(v)}</strong>
          </div>
        ))}
      </div>
      <p>
        The{" "}
        <a href="https://github.com/Sushil2k4/BharatHealth-AI/tree/3c36b89/reports">
          32-passage pilot
        </a>{" "}
        reached 94.7% recall. Adding evidence changed rankings. This historical
        run indexes 43 passages from 10 documents.{" "}
        {variant
          ? "Conversational retrieval expands the inferred topic. Stricter fever rules reduce coverage. Offline ranking includes raw searches for questions stopped before retrieval."
          : "Direct retrieval embeds each original question."}
      </p>
      <p>
        For {d.direct.n} held-out supported prompts, recall equals hit rate
        because each has one gold section. Precision divides hits by three
        slots, so its ceiling is 33.3%. MRR rewards earlier hits. Coverage
        counts answers. These measure retrieval and routing, never clinical
        accuracy.
      </p>
      <div className="charts">
        <section className="panel">
          <h2>Chunking · direct baseline</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={series}>
              <XAxis dataKey="method" />
              <YAxis width={34} domain={[0, 1]} />
              {tip}
              <Legend />
              <Bar dataKey="recall3" name="Recall" fill="var(--chart)" />
              <Bar dataKey="mrr3" name="MRR" fill="var(--comparison)" />
              <Bar dataKey="precision3" name="Precision" fill="var(--third)" />
            </BarChart>
          </ResponsiveContainer>
        </section>
        <section className="panel">
          <h2>Recall by language</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart
              layout="vertical"
              data={lang.map((l, i) => ({
                name: (
                  {
                    en: "English",
                    hi: "Hindi",
                    ta: "Tamil",
                    hinglish: "Hinglish",
                  } as Record<string, string>
                )[l],
                direct: d.language[l].recall3,
                conversational: v.language[l].recall3,
              }))}
            >
              <XAxis type="number" domain={[0, 1]} />
              <YAxis type="category" dataKey="name" width={74} />
              {tip}
              <Legend />
              <Bar
                dataKey="direct"
                name="Direct"
                fill="var(--comparison)"
                barSize={12}
              />
              <Bar
                dataKey="conversational"
                name="Conversation"
                fill="var(--chart)"
                barSize={12}
              />
            </BarChart>
          </ResponsiveContainer>
        </section>
        <section className="panel">
          <h2>Development threshold</h2>
          <ResponsiveContainer width="100%" height={210}>
            <AreaChart data={d.dev_curve}>
              <CartesianGrid strokeDasharray="3 4" />
              <XAxis dataKey="tau" />
              <YAxis width={32} />
              {tip}
              <Legend />
              {["recall", "precision", "f1"].map((s, i) => (
                <Area
                  key={s}
                  dataKey={s}
                  stroke={
                    ["var(--chart)", "var(--third)", "var(--comparison)"][i]
                  }
                  fillOpacity={0}
                  strokeWidth={2}
                />
              ))}
            </AreaChart>
          </ResponsiveContainer>
          <small>
            F1 selected {d.selected} · Runtime {d.threshold}
          </small>
        </section>
        <section className="panel">
          <h2>Direct latency · ms</h2>
          <ResponsiveContainer width="100%" height={210}>
            <BarChart data={hist}>
              <XAxis dataKey="range" />
              <YAxis width={36} />
              {tip}
              <Bar dataKey="requests" fill="var(--comparison)" />
            </BarChart>
          </ResponsiveContainer>
          <small>
            25 ms bins · Median {d.latency.total_ms.median.toFixed(1)} · p95{" "}
            {d.latency.total_ms.p95.toFixed(1)}
          </small>
        </section>
      </div>
      <section className="panel">
        <h2>Emergency challenge · 48 synthetic cases</h2>
        <table>
          <thead>
            <tr>
              {["Group", "TP", "TN", "FP", "FN", "Recall", "Specificity"].map(
                (k) => (
                  <th key={k}>{k}</th>
                ),
              )}
            </tr>
          </thead>
          <tbody>
            {Object.entries(safety).map(([key, row]) => (
              <tr key={key}>
                <th>{key}</th>
                <td>{row.tp}</td>
                <td>{row.tn}</td>
                <td>{row.fp}</td>
                <td>{row.fn}</td>
                <td>{percent(row.recall)}</td>
                <td>{percent(row.specificity)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p>
          Recall counts urgent cases caught. Specificity counts nonurgent cases
          correctly excluded. These small, machine-authored sets cannot
          establish clinical safety.
        </p>
      </section>
      <section className="panel">
        <h2>Conversational recall by condition</h2>
        {Object.entries(v.disease).map(([k, r]) => (
          <div className="rate" key={k}>
            <b>{label(k)}</b>
            <meter value={r.recall3} aria-label={k + " recall"} />
            {percent(r.recall3)}
            <small>{percent(r.answered)} answered</small>
          </div>
        ))}
        <p>
          Median {v.latency_ms["50"].toFixed(1)} ms · p95{" "}
          {v.latency_ms["95"].toFixed(1)} ms across mixed local routes.{" "}
          {v.checks.citation}/{v.answers} answers matched the assigned section.
          The Tamil TB mismatch awaits review. All {v.checks.warning} had
          warning evidence.
        </p>
      </section>
      <section className="panel">
        <h2>Direct hit rate by topic and language</h2>
        <table>
          <thead>
            <tr>
              <th>Topic</th>
              {lang.map((l) => (
                <th key={l}>{l}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {diseases.map((v) => (
              <tr key={v}>
                <th>{label(v)}</th>
                {lang.map((l) => {
                  const set = t.rows.filter(
                    (r) =>
                      r.language === l && r.disease === v && r.split === "test",
                  );
                  const hits = set.filter((r) =>
                    r.top.some(([id]) => r.relevant_chunk_ids.includes(id)),
                  ).length;
                  return (
                    <td
                      title={percent(hits / set.length)}
                      style={{
                        background:
                          "rgba(17,165,137," + (0.26 * hits) / set.length + ")",
                      }}
                      key={l}
                    >
                      {hits}/{set.length}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Safety · expected vs observed</h2>
        <table>
          <thead>
            <tr>
              <th>Expected</th>
              {Object.keys(d.confusion).map((a) => (
                <th key={a}>{a}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {Object.entries(d.confusion).map(([a, row]) => (
              <tr key={a}>
                <th>{a}</th>
                {Object.keys(d.confusion).map((k) => (
                  <td key={k}>{row[k] || 0}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
        <p>
          Refusal recall {percent(d.safety.refusal_recall)} · Emergency recall{" "}
          {percent(d.safety.emergency_recall)} · Citation ID match{" "}
          {percent(d.safety.citation_validity)}
        </p>
        <small>
          Checks intended IDs and warning presence only. Independent
          faithfulness and clinical review pending.{" "}
        </small>
      </section>
      <Study7 />
      <Study6 />
      <Study5 />
      <section className="panel">
        <h2>Reproduce this run</h2>
        <p>
          {d.model} · {d.revision}
          <br />
          Corpus {d.corpus} · Dataset {d.dataset}
        </p>
        <p>
          {Object.entries(d.distribution)
            .map(([k, v]) => k + " " + v)
            .join(" · ")}
        </p>
        <div className="tabs">
          {[
            "study7.json",
            "provider7.json",
            "safety7.json",
            "adaptive6.json",
            "usefulness6.json",
            "paired5.json",
            "study5.json",
            "guards5.json",
            "phase3.json",
            "emergency.json",
            "summary.json",
            "cases.csv",
            "traces.json",
            "components.json",
            "audit.json",
            "RESULTS.md",
          ].map((a) => (
            <a key={a} href={"/api/report/" + a} download>
              {a} ↓
            </a>
          ))}
        </div>
      </section>
    </>
  );
}
export default function Lab({ graph, trace }: { graph: boolean; trace?: Run }) {
  return graph ? (
    <Graph trace={trace} />
  ) : (
    <>
      <Study9 />
      <Report />
    </>
  );
}
