import { useEffect, useRef, useState } from "react";
import { api, label, type Answer } from "./api";
import { AnswerBody } from "./Education";
import { Citation } from "./Citation";

export const samples = [
  "How does dengue spread?",
  "Which medicine should I take for dengue?",
  "I cannot breathe and have chest pain",
] as const;
export function useExample() {
  const [result, set] = useState<Answer>(),
    [pending, wait] = useState(false),
    [error, fail] = useState("");
  const current = useRef<AbortController | null>(null);
  useEffect(() => () => current.current?.abort(), []);
  async function run(text: (typeof samples)[number]) {
    if (pending) return;
    const task = new AbortController();
    current.current = task;
    wait(true);
    fail("");
    set(undefined);
    try {
      const response = await api<Answer>("chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language: "en", external: false }),
        signal: task.signal,
      });
      if (!task.signal.aborted) set(response);
    } catch (e) {
      if (!task.signal.aborted)
        fail(e instanceof Error ? e.message : "Example unavailable.");
    } finally {
      if (!task.signal.aborted) wait(false);
    }
  }
  return { result, pending, error, run };
}
export function Examination() {
  const { result: r, pending, error, run } = useExample();
  const [answer, show] = useState(false);
  const index = r?.blocks?.[0]?.source ?? 1;
  const source =
    r?.action === "answer" &&
    (!r.warning || r.citations.length > 1) &&
    (!r.blocks?.length || r.blocks.every((b) => r.citations[b.source - 1]))
      ? r.citations[index - 1]?.chunk
      : undefined;
  return (
    <section className="examination">
      <div>
        <p className="folioNo">03　 /　 The evidence desk</p>
        <h2>
          Follow the
          <br />
          <em>evidence.</em>
        </h2>
        <p className="measure">
          Start with one question. Read the passage the assistant found, then
          compare it with the explanation.
        </p>
        <button
          className="press"
          disabled={pending}
          onClick={() => {
            show(false);
            run(samples[0]);
          }}
        >
          {pending
            ? "Looking up sources…"
            : r
              ? "Run again ↗"
              : "Find the evidence ↗"}
        </button>
        <p className="caption">Live example · Local sources only</p>
      </div>
      <div className="proof" aria-live="polite">
        <div className="folioNo">01　 /　 Question</div>
        <h3>{samples[0]}</h3>
        {r && source ? (
          <div className="reveal">
            <div className="folioNo">
              02　 /　 {source.organization} <Citation r={r} n={index} />
            </div>
            <p>
              {source.source_title} · {label(source.section)}
            </p>
            <blockquote>
              <mark>{source.text}</mark>
            </blockquote>
            {answer ? (
              <div className="reveal">
                <div className="folioNo">03　 /　 Explanation</div>
                <div className="explanation">
                  <AnswerBody r={r} />
                </div>
              </div>
            ) : (
              <button className="rule" onClick={() => show(true)}>
                Read the explanation ↓
              </button>
            )}
          </div>
        ) : (
          <p>
            {error ||
              (r
                ? "This example returned no inspectable passage. Try again later."
                : pending
                  ? "Checking the local collection…"
                  : "Run the example to open the source document here.")}
          </p>
        )}
      </div>
    </section>
  );
}
