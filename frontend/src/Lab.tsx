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
import { ReactFlow, Background, Controls, MarkerType } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { api, label } from "./api";
const steps = [
  [
    "Your question",
    "A same-origin POST accepts up to 600 characters and an optional prior topic. Invalid inputs are rejected.",
  ],
  [
    "Language",
    "Unicode and vocabulary rules estimate the script. Manual selection controls the reply language.",
  ],
  [
    "Emergency check",
    "Local patterns inspect the current turn. A match exits immediately with emergency guidance. Patterns can miss unfamiliar wording.",
  ],
  [
    "Intent & scope",
    "Restricted instructions are refused. A missing topic may need clarification. Short follow-ups can inherit one topic.",
  ],
  [
    "E5 embedding",
    "The multilingual model maps a prefixed question to a normalized vector. Oversized inputs fail closed.",
  ],
  [
    "Cosine search",
    "Chroma returns three English passages. Similarity is one minus cosine distance. Index failures stop retrieval.",
  ],
  [
    "Relevance gate",
    "Check threshold, unique matching disease and section. Ambiguous evidence triggers abstention.",
  ],
  [
    "Warning lookup",
    "Metadata filters select the matching urgent-care passage. Missing evidence blocks the answer.",
  ],
  [
    "Response selection",
    "Local summaries are the default. Gemini or Groq can compose verified paragraphs for opt-in examples.",
  ],
  [
    "Validation",
    "Claim, language and ID must match. Invalid drafts fall back locally. No independent entailment checker.",
  ],
  [
    "Localized answer",
    "Attach verified source links and warning evidence. Clinical and language review are pending.",
  ],
];
function Graph() {
  const [active, set] = useState(0);
  const nodes = steps.map(([name], i) => ({
    id: String(i),
    position: {
      x: i % 4 === 1 || i % 4 === 2 ? 215 : 0,
      y: Math.floor(i / 2) * 99,
    },
    data: { label: i + 1 + " · " + name },
    style: {
      width: 184,
      background: active === i ? "#066c60" : "#edf7f3",
      color: active === i ? "white" : "#163639",
      border: "1px solid #65ab9e",
      borderRadius: 10,
      padding: 13,
      fontSize: 13,
    },
    sourcePosition: (i % 2
      ? "bottom"
      : i % 4
        ? "left"
        : "right") as import("@xyflow/react").Position,
    targetPosition: (i % 2
      ? i % 4 === 1
        ? "left"
        : "right"
      : "top") as import("@xyflow/react").Position,
  }));
  const edges = steps
    .slice(1)
    .map((_, i) => ({
      id: "e" + i,
      source: String(i),
      target: String(i + 1),
      markerEnd: { type: MarkerType.ArrowClosed },
      style: { stroke: "#489d88", strokeWidth: 2 },
    }));
  return (
    <>
      <p>
        Select a stage to inspect the successful answer path and its early
        exits.
      </p>
      <div className="graph">
        <div style={{ height: 590 }}>
          <ReactFlow
            fitView
            nodes={nodes}
            edges={edges}
            nodesDraggable={false}
            nodesConnectable={false}
            onNodeClick={(_, n) => set(+n.id)}
            zoomOnScroll={false}
            minZoom={0.3}
          >
            <Background />
            <Controls showInteractive={false} />
          </ReactFlow>
        </div>
        <div className="panel">
          <small>Stage {active + 1} of 11</small>
          <h2>{steps[active][0]}</h2>
          <p>{steps[active][1]}</p>
          <div className="tabs">
            <button disabled={!active} onClick={() => set(active - 1)}>
              Back
            </button>
            <button disabled={active === 10} onClick={() => set(active + 1)}>
              Next
            </button>
          </div>
        </div>
      </div>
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
function Report() {
  const [data, save] = useState<[Summary, Trace]>(),
    [error, fail] = useState(false);
  useEffect(() => {
    Promise.all([
      api<Summary>("report/summary.json"),
      api<Trace>("report/traces.json"),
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
  const [d, t] = data;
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
      <div className="metrics">
        {Object.entries({
          "Recall@3": d.direct.recall3,
          "Precision@3": d.direct.precision3,
          "MRR@3": d.direct.mrr3,
          Coverage: d.direct.answered,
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
        reached 94.7% recall. Adding evidence changed rankings. The current
        release indexes 43 passages from 10 documents.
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
          <h2>Chunking comparison</h2>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={series}>
              <XAxis dataKey="method" />
              <YAxis width={34} domain={[0, 1]} />
              {tip}
              <Legend />
              <Bar dataKey="recall3" name="Recall" fill="#0e9582" />
              <Bar dataKey="mrr3" name="MRR" fill="#7996d5" />
              <Bar dataKey="precision3" name="Precision" fill="#db9542" />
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
                ...d.language[l],
              }))}
            >
              <XAxis type="number" domain={[0, 1]} />
              <YAxis type="category" dataKey="name" width={74} />
              {tip}
              <Bar dataKey="recall3" fill="#0e9582" barSize={22} />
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
                  stroke={["#0e9582", "#db9542", "#7996d5"][i]}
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
          <h2>Response latency · ms</h2>
          <ResponsiveContainer width="100%" height={210}>
            <BarChart data={hist}>
              <XAxis dataKey="range" />
              <YAxis width={36} />
              {tip}
              <Bar dataKey="requests" fill="#7996d5" />
            </BarChart>
          </ResponsiveContainer>
          <small>
            25 ms bins · Median {d.latency.total_ms.median.toFixed(1)} · p95{" "}
            {d.latency.total_ms.p95.toFixed(1)}
          </small>
        </section>
      </div>
      <section className="panel">
        <h2>Hit rate by topic and language</h2>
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
          {!d.translated && "IndicTrans2 pending access."}
        </small>
      </section>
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
export default function Lab({ graph }: { graph: boolean }) {
  return graph ? <Graph /> : <Report />;
}
