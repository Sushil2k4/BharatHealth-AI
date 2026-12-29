import { demo, recorded } from "#edition";
import { useEffect, useRef, useState } from "react";
import { api, label, type Library, type Answer } from "./api";
import { AnswerBody } from "./Education";
import { Citation } from "./Citation";

export const samples = [
  "How does dengue spread?",
  "Which medicine should I take for dengue?",
  "I cannot breathe and have chest pain",
  "Dengue and malaria",
  "What is chickenpox?",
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
      const response = demo
        ? (recorded("chat", { body: JSON.stringify({ text }) }) as Answer)
        : await api<Answer>("chat", {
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
  const [selected, choose] = useState(0);
  const index = selected + 1;
  const [documents, catalog] = useState<Library["sources"]>();
  const desk = useRef<HTMLElement>(null);
  useEffect(() => {
    const controller = new AbortController();
    const view = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        view.disconnect();
        api<Library>("library", { signal: controller.signal })
          .then((data) => {
            const ids = new Set(
              data.passages
                .filter(({ chunk }) => chunk.disease === "dengue")
                .map(({ chunk }) => chunk.source_id),
            );
            catalog(
              Object.fromEntries(
                Object.entries(data.sources).filter(([id]) => ids.has(id)),
              ),
            );
          })
          .catch(() => {});
      },
      { rootMargin: "250px" },
    );
    view.observe(desk.current!);
    return () => {
      view.disconnect();
      controller.abort();
    };
  }, []);

  const source =
    r?.action === "answer" &&
    (!r.warning || r.citations.length > 1) &&
    (!r.blocks?.length || r.blocks.every((b) => r.citations[b.source - 1]))
      ? r.citations[index - 1]?.chunk
      : undefined;
  return (
    <section
      className="examination"
      ref={desk}
      data-step={answer ? 3 : r ? 2 : 1}
    >
      <div className="caseDesk">
        <p className="folioNo">03　 /　 The evidence desk</p>
        <h2>
          Follow the
          <br />
          <em>evidence.</em>
        </h2>
        <p className="measure">
          {demo
            ? "Explore the source summary behind a recorded answer. Open a citation to visit the publisher."
            : "Start with one question. Read the passage the assistant found, then compare it with the explanation."}
        </p>
        <button
          className="press"
          disabled={pending}
          onClick={() => {
            show(false);
            choose(0);
            run(samples[0]);
          }}
        >
          {pending
            ? demo
              ? "Opening example…"
              : "Looking up sources…"
            : r
              ? demo
                ? "Replay ↗"
                : "Run again ↗"
              : "Find the evidence ↗"}
        </button>
        <p className="caption">
          {demo
            ? "Recorded example · Project summaries"
            : "Live example · Local sources only"}
        </p>
        {source && r ? (
          <div className="sourcePicker">
            <div className="folioNo">
              Cited passages　 /　 {r.citations.length}
            </div>
            {r.citations.map(({ chunk, id }, i) => (
              <button
                key={id}
                aria-pressed={i === selected}
                onClick={() => choose(i)}
              >
                <span>[{i + 1}]</span> {chunk.organization} ·{" "}
                {label(chunk.section)}
                <span>↗</span>
              </button>
            ))}
          </div>
        ) : null}
      </div>
      <div className="dossier">
        <div className="proof" aria-live="polite">
          <div className="folioNo">01　 /　 Question</div>
          <h3>{samples[0]}</h3>
          {r && source ? (
            <div key={source.source_id + source.section} className="reveal">
              <div className="folioNo">
                02　 /　 {source.organization} <Citation r={r} n={index} />
              </div>
              <p>
                {source.source_title} · {label(source.section)}
              </p>
              <blockquote lang="en">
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
            <div>
              {pending ? (
                <p role="status">
                  {demo ? "Opening example…" : "Checking the local collection…"}
                </p>
              ) : error || r ? (
                <p role="status">
                  {error ||
                    "This example returned no inspectable passage. Try again later."}
                </p>
              ) : (
                <div className="openCatalog">
                  <div className="folioNo">
                    Dengue collection　 /　 Before search
                  </div>
                  {documents ? (
                    Object.entries(documents).map(([key, doc]) => (
                      <a
                        href={doc.url}
                        key={key}
                        target="_blank"
                        rel="noreferrer"
                      >
                        <strong>{doc.organization}</strong>
                        <span>{doc.title}</span>↗
                      </a>
                    ))
                  ) : (
                    <p>
                      Open this example to inspect its supporting documents.
                    </p>
                  )}
                </div>
              )}
            </div>
          )}
          <div aria-hidden="true" className="paperEnd">
            <span>BH　/　03</span>
            <i /> <span>0{answer ? 3 : source ? 2 : 1}　 /　03</span>
          </div>
        </div>
      </div>
    </section>
  );
}
