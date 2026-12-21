import { useState, useEffect } from "react";
import { api, label } from "./api";
type Rankings = {
  selection: string;
  test: {
    n: number;
    scores: Record<string, { r3: number; mrr3: number; stage_ms: number }>;
  };
};
type Outcome = { test: Record<string, [number, number]> };
export default function Study6() {
  const [data, set] = useState<[Rankings, Outcome]>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    Promise.all([
      api<Rankings>("report/adaptive6.json"),
      api<Outcome>("report/usefulness6.json"),
    ])
      .then(set)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p>
        {failed
          ? "Phase 6 results unavailable."
          : "Loading conversational results…"}
      </p>
    );
  const [r, u] = data;
  return (
    <section className="panel">
      <h2>Phase 6 · Dialogue and retrieval</h2>
      <p>
        57 passages · {r.test.n} held-out retrieval turns. Development selection
        · {label(r.selection)}. Times sum measured embedding and translation
        stages.
      </p>
      <div className="overflow-x-auto" tabIndex={0}>
        <table>
          <thead>
            <tr>
              <th>Route</th>
              <th>Recall@3</th>
              <th>MRR@3</th>
              <th>Mean ms</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(r.test.scores).map(([k, v]) => (
              <tr key={k}>
                <td>{label(k)}</td>
                <td>{(v.r3 * 100).toFixed(1)}%</td>
                <td>{v.mrr3.toFixed(3)}</td>
                <td>{Math.round(v.stage_ms)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <h3>Held-out conversation checks</h3>
      <p>
        Actions matched {u.test.action.join("/")}. Answers covered all requested
        sections in {u.test.all_sections.join("/")} eligible turns.
      </p>
      <details>
        <summary>View individual checks</summary>
        {[
          "intent",
          "language",
          "multi",
          "context",
          "section_hits",
          "warnings",
          "citations",
          "sensitivity",
          "specificity",
          "refusal",
          "abstain",
        ].map((k) => (
          <p key={k}>
            {label(k)} · {u.test[k].join("/")}
          </p>
        ))}
      </details>
      <small>
        Synthetic scenarios with provisional labels. Source identity and warning
        checks cannot establish clinical accuracy or translation quality.
      </small>
    </section>
  );
}
