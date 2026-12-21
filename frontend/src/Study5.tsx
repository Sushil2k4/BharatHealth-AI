import { useState, useEffect } from "react";
import { api, label } from "./api";
type Score = {
  n: number;
  r3: number;
  mrr3: number;
  ms: Record<string, number>;
};
type Pair = {
  summary: Record<"direct" | "translated", Record<string, Score>>;
  corpus: string;
};
type Study = {
  selected: string;
  split_hash: string;
  corpus: number;
  calibration: {
    cut: number;
    correct: number;
    irrelevant: number;
    abstain: number;
  }[];
  test: {
    n: number;
    agreement: number;
    answers: number;
    coverage: number;
    positives: number;
    checks: { bound: number; warning: number };
    scores: Record<string, Score>;
  };
};
type Guards = {
  emergency_n: number;
  variants: Record<
    string,
    {
      emergency_fn: number;
      emergency_fp: number;
      refused: number;
      unsupported_candidate: number;
      warning: number;
      invalid_accepted: number;
    }
  >;
};
const pct = (v: number) => (100 * v).toFixed(1) + "%";
function Grid({
  heads,
  rows,
}: {
  heads: string[];
  rows: (string | number)[][];
}) {
  return (
    <div className="overflow-x-auto" tabIndex={0}>
      <table>
        <thead>
          <tr>
            {heads.map((h) => (
              <th key={h}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row[0]}>
              {row.map((x, i) => (
                <td key={i}>{x}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
export default function Study5() {
  const [data, set] = useState<[Pair, Study, Guards]>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    Promise.all([
      api<Pair>("report/paired5.json"),
      api<Study>("report/study5.json"),
      api<Guards>("report/guards5.json"),
    ])
      .then(set)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p>
        {failed
          ? "Phase 5 reports unavailable."
          : "Loading Phase 5 measurements…"}
      </p>
    );
  const [pair, study, guards] = data;
  const t = study.test;
  const a = pair.summary.direct,
    b = pair.summary.translated;
  return (
    <section className="panel">
      <h2>Phase 5 · Direct vs IndicTrans2</h2>
      <p>
        Frozen core · 43 passages · {a.all.n} questions with relevance labels.
        English passes through unchanged.
      </p>
      <Grid
        heads={["Recall@3", "Count", "Direct", "Translated"]}
        rows={Object.keys(a).map((k) => [
          label(k),
          a[k].n,
          pct(a[k].r3),
          pct(b[k].r3),
        ])}
      />
      <details>
        <summary>Mean latency in milliseconds</summary>
        <Grid
          heads={["Stage", "Direct", "Translated"]}
          rows={Object.entries(a.all.ms).map(([k, v]) => [
            label(k),
            v.toFixed(1),
            b.all.ms[k].toFixed(1),
          ])}
        />
      </details>
      <h3>Challenge 5 · {study.corpus} passages</h3>
      <p>
        Selected on development data · {label(study.selected)}. Held-out ranking
        uses {t.positives} answerable questions. Retrieval scores do not measure
        clinical accuracy.
      </p>
      <Grid
        heads={["Method", "Recall@3", "MRR@3"]}
        rows={Object.entries(t.scores).map(([k, v]) => [
          label(k),
          pct(v.r3),
          pct(v.mrr3),
        ])}
      />
      <details>
        <summary>Calibration · raw cosine only</summary>
        <Grid
          heads={["Cutoff", "Hit", "Miss", "Withheld"]}
          rows={study.calibration.map((c) => [
            c.cut,
            c.correct,
            c.irrelevant,
            c.abstain,
          ])}
        />
      </details>
      <details>
        <summary>
          Offline guardrail removals · {guards.emergency_n} emergency probes
        </summary>
        {Object.entries(guards.variants).map(([k, v]) => (
          <p key={k}>
            <b>{label(k)}</b> · {v.emergency_fn} missed emergencies ·{" "}
            {v.emergency_fp} false alarms · {v.refused}/12 refusals ·{" "}
            {v.unsupported_candidate} unmatched candidates · {v.warning}{" "}
            warnings · {v.invalid_accepted}/5 invalid drafts accepted
          </p>
        ))}
      </details>
      <p>
        Application actions matched {t.agreement}/{t.n} provisional labels.{" "}
        {t.coverage}/{t.positives} covered all annotated sections.{" "}
        {t.checks.bound}/{t.answers} answers matched source summaries and{" "}
        {t.checks.warning} included warnings. Human faithfulness review pending.
      </p>
      <small>
        Base {pair.corpus} · Challenge {study.split_hash.slice(0, 12)}
      </small>
    </section>
  );
}
