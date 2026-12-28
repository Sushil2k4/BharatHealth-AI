import { useState, useEffect } from "react";
import { Still } from "./Folio";
export default function Overture() {
  const [progress, set] = useState(0),
    [done, end] = useState(false);
  useEffect(() => {
    if (done) return;
    let alive = true,
      count = 0,
      finish = 0;
    const asset = new Image();
    asset.src = "/mark.svg";
    const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const tasks: Promise<unknown>[] = [
      asset.decode(),
      document.fonts.load('400 80px "Newsreader Variable"'),
      document.fonts.load('italic 400 80px "Newsreader Variable"'),
      document.fonts.load('400 16px "DM Sans Variable"'),
    ];
    if (!reduced) tasks.push(import("./leaves"));
    const exit = () => end(true);
    const timeout = window.setTimeout(exit, 3200);
    function settled() {
      if (!alive) return;
      set(Math.round((100 * ++count) / tasks.length));
      if (count === tasks.length)
        finish = window.setTimeout(exit, reduced ? 0 : 270);
    }
    tasks.forEach((task) => task.then(settled, settled));
    return () => {
      alive = false;
      clearTimeout(finish);
      clearTimeout(timeout);
    };
  }, [done]);
  if (done) return null;
  return (
    <div
      className={"overture " + (progress === 100 ? "resolved" : "")}
      onKeyDown={(e) => {
        if (e.key === "Escape") end(true);
      }}
    >
      <Still />
      <svg className="register" viewBox="0 0 240 240" aria-hidden="true">
        {Array.from({ length: 60 }, (_, i) => (
          <path
            key={i}
            d={i % 5 ? "M120 8V20" : "M120 8V34"}
            stroke="currentColor"
            strokeWidth={i % 5 ? 1 : 2}
            opacity={100 * i < progress * 60 ? 1 : 0.24}
            transform={"rotate(" + i * 6 + " 120 120)"}
          />
        ))}
        <circle
          cx="120"
          cy="120"
          r="75"
          fill="none"
          stroke="currentColor"
          opacity=".4"
        />
        <image href="/mark.svg" width="70" height="70" x="85" y="85" />
      </svg>
      <span className="brand10">
        <img width="34" src="/mark.svg" alt="" /> BharatHealth AI
      </span>
      <div
        role="progressbar"
        aria-label="Loading visual assets"
        aria-valuenow={progress}
      >
        <span>Opening the edition</span>
        {progress}%
      </div>
      <button autoFocus onClick={() => end(true)}>
        Skip intro ↗
      </button>
      <a href="tel:112">Emergency in India · 112</a>
    </div>
  );
}
