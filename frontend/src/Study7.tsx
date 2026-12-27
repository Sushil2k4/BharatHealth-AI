import { useEffect, useState } from "react";
import { api } from "./api";

type Study = {
  actions: number;
  complete: number;
  rows: { complete: boolean | null }[];
};
type Safety = {
  positive: number;
  miss: number[];
  n: number;
  false_alarm: number[];
};
type Live = {
  provider?: string;
  mode: string;
  tokens?: { total_token_count: number };
};

export default function Study7() {
  const [data, set] = useState<[Study, Safety, Live[]]>();
  const [failed, fail] = useState(false);
  useEffect(() => {
    Promise.all([
      api<Study>("report/study7.json"),
      api<Safety>("report/safety7.json"),
      api<Live[]>("report/provider7.json"),
    ])
      .then(set)
      .catch(() => fail(true));
  }, []);
  if (!data)
    return (
      <p>{failed ? "Phase 7 results unavailable." : "Loading Phase 7…"}</p>
    );
  const [study, safety, live] = data;
  const generated = live.filter((x) => x.provider === "gemini");
  const negative = safety.n - safety.positive;
  return (
    <section className="panel">
      <h2>Phase 7 · Safety and conversational coverage</h2>
      <p>
        Frozen synthetic conversations. Coverage requires every labelled
        section. Independent clinical review is pending.
      </p>
      <table>
        <thead>
          <tr>
            <th>Measure</th>
            <th>Matched</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Held-out actions</td>
            <td>
              {study.actions}/{study.rows.length}
            </td>
          </tr>
          <tr>
            <td>Complete evidence sets</td>
            <td>
              {study.complete}/
              {study.rows.filter((r) => r.complete !== null).length}
            </td>
          </tr>
          <tr>
            <td>Emergency regressions detected</td>
            <td>
              {safety.positive - safety.miss.length}/{safety.positive}
            </td>
          </tr>
          <tr>
            <td>Non-emergency regressions correctly excluded</td>
            <td>
              {negative - safety.false_alarm.length}/{negative}
            </td>
          </tr>
          <tr>
            <td>Live Gemini drafts accepted</td>
            <td>
              {generated.filter((r) => r.mode === "gemini").length}/
              {generated.length}
            </td>
          </tr>
        </tbody>
      </table>
      <p>
        The separate Gemini study used public evidence and{" "}
        {generated
          .reduce((n, r) => n + (r.tokens?.total_token_count ?? 0), 0)
          .toLocaleString("en-IN")}{" "}
        tokens. Safety regressions include known examples. Correct routing alone
        cannot establish answer quality.
      </p>
    </section>
  );
}
