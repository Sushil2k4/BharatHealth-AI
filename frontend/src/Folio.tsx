import { useRef, useState, useEffect } from "react";
import { Pause, Play } from "lucide-react";
export function Still() {
  return (
    <svg
      className="leaves"
      viewBox="0 0 1000 600"
      preserveAspectRatio="none"
      aria-hidden="true"
    >
      {[-1, 1].map((side) => (
        <g key={side} transform={"translate(500 510) scale(" + side + " 1)"}>
          {Array.from({ length: 30 }, (_, i) => (
            <path
              key={i}
              d={
                "M0 " +
                i * 3 +
                " Q210 " +
                (i * 5 - 50) +
                " " +
                (408 + i * 9) +
                " " +
                (i * 19 - 342) +
                " V400 H0Z"
              }
              fill={"hsl(22 77% " + (15 + (i % 5)) + "%)"}
              stroke="#eca95a"
              strokeWidth="1"
            />
          ))}
        </g>
      ))}
    </svg>
  );
}
export function Folio() {
  const ref = useRef<HTMLCanvasElement>(null);
  const [paused, pause] = useState(false),
    [staticOnly, still] = useState(false);
  useEffect(() => {
    const mq = matchMedia("(prefers-reduced-motion: reduce)");
    let dispose: (() => void) | undefined,
      alive = true;
    function fallback() {
      dispose?.();
      dispose = undefined;
      still(true);
    }
    function start() {
      if (mq.matches || paused) {
        fallback();
        return;
      }
      import("./leaves")
        .then(({ unfold }) => {
          if (!alive || mq.matches) return;
          const release = unfold(ref.current!, fallback);
          if (!release) fallback();
          else {
            dispose = release;
            still(false);
          }
        })
        .catch(() => {
          if (alive) fallback();
        });
    }
    start();
    mq.addEventListener("change", start);
    return () => {
      alive = false;
      mq.removeEventListener("change", start);
      dispose?.();
    };
  }, [paused]);
  return (
    <>
      <Still />
      <canvas
        aria-hidden="true"
        ref={ref}
        className="leaves"
        hidden={staticOnly}
      />
      {(!staticOnly || paused) && (
        <button
          className="pause"
          aria-label={paused ? "Play animation" : "Pause animation"}
          onClick={() => pause(!paused)}
        >
          {paused ? <Play size={16} /> : <Pause size={16} />}
        </button>
      )}
    </>
  );
}
