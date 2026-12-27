import { useState, useEffect } from "react";
import { api, type Library, label } from "./api";
import { worldKeys } from "./World";

export default function SourcePaths({ names }: { names: string[] }) {
  const [data, set] = useState<Library>(),
    [failed, fail] = useState(false),
    [selected, pick] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    api<Library>("library", { signal: controller.signal })
      .then(set)
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, []);
  if (!data)
    return (
      <p role="status">
        {failed
          ? "The source library is unavailable."
          : "Reading the source library…"}
      </p>
    );
  const passages = data.passages.filter(
    (p) => p.chunk.disease === worldKeys[selected],
  );
  const sources = Array.from(new Set(passages.map((p) => p.chunk.source_id)));
  return (
    <div className="sourcePaths">
      <div aria-label="Choose a condition" className="pathPicker">
        {names.map((name, i) => (
          <button
            key={name}
            aria-pressed={i === selected}
            onClick={() => pick(i)}
          >
            {name}
          </button>
        ))}
      </div>
      <svg viewBox="0 0 180 250" preserveAspectRatio="none" aria-hidden>
        {names.map((name, i) => (
          <path
            key={name}
            stroke={selected === i ? "var(--accent)" : "var(--line)"}
            d={`M0 ${25 + i * 50} C50 ${25 + i * 50} 50 125 90 125`}
          />
        ))}
        {sources.map((id, i) => (
          <path
            key={id}
            stroke="var(--sky)"
            d={`M90 125 C135 125 125 ${((i + 0.5) * 250) / sources.length} 180 ${((i + 0.5) * 250) / sources.length}`}
          />
        ))}
        <circle cx="90" cy="125" r="5" fill="var(--sun)" />
      </svg>
      <div className="pathList" aria-live="polite">
        {sources.map((id) => {
          const source = data.sources[id],
            part = passages.filter((p) => p.chunk.source_id === id);
          return (
            <a
              key={id}
              href={source?.url ?? part[0].chunk.source_url}
              target="_blank"
              rel="noreferrer"
            >
              <small>{part[0].chunk.organization} ↗</small>
              <strong>{part[0].chunk.source_title}</strong>
              <span>
                {Array.from(
                  new Set(part.map((p) => label(p.chunk.section))),
                ).join(" · ")}
              </span>
            </a>
          );
        })}
      </div>
    </div>
  );
}
