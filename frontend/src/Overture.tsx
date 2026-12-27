import { useEffect, useState } from "react";
import { field } from "./anatomy";
import { useRef } from "react";

export default function Overture() {
  const ref = useRef<HTMLCanvasElement>(null);
  const [progress, set] = useState(0);
  const [skip, end] = useState(false);
  useEffect(() => {
    const canvas = ref.current!;
    const ctx = canvas.getContext("2d");
    const start = performance.now();
    let frame = 0,
      alive = true,
      ready = 0,
      shown = 0;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const { xyz, rgb, sizes } = field(true);
    if (ctx) {
      ctx.globalCompositeOperation = "lighter";
      for (let i = 0; i < sizes.length; i += 2) {
        const j = i * 3,
          x = xyz[j],
          y = xyz[j + 1],
          z = xyz[j + 2];
        if (y < -10) continue;
        ctx.fillStyle =
          (y > 12 && y < 30 ? "rgba(255,184,94," : "rgba(98,212,255,") +
          rgb[j + 1] * 0.55 +
          ")";
        ctx.fillRect(176 + 5 * x, 230 - y * 5, 1.7, 1.7);
        ctx.fillRect(480 + 6 * z, 230 - y * 5, 1.65, 1.65);
        if (y > 5) ctx.fillRect(790 + 6 * z, 146 + 5 * x, 1.6, 1.6);
      }
    }
    const logo = new Image();
    logo.src = "/mark.svg";
    const assets = [
      logo.decode(),
      document.fonts.load('550 42px "Manrope Variable"'),
      document.fonts.load('400 16px "DM Sans Variable"'),
      reduce ? Promise.resolve() : import("./rendering"),
    ];
    assets.forEach((task) =>
      task.then(
        () => ready++,
        () => ready++,
      ),
    );
    function step(now: number) {
      if (!alive) return;
      // Smooth the display up to the resolved asset count, never ahead of it.
      shown = Math.min(
        (100 * ready) / assets.length,
        reduce ? 100 : Math.max(0, Math.floor((now - start) / 9)),
      );
      set(shown);
      if (shown < 100 && now - start < 3300)
        frame = requestAnimationFrame(step);
      else if (shown < 100) end(true);
    }
    frame = requestAnimationFrame(step);
    return () => {
      alive = false;
      cancelAnimationFrame(frame);
    };
  }, []);
  useEffect(() => {
    if (progress !== 100) return;
    const id = setTimeout(
      () => end(true),
      matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 520,
    );
    return () => clearTimeout(id);
  }, [progress]);
  if (skip) return null;
  return (
    <div
      className={"overture " + (progress === 100 ? "resolved" : "")}
      onKeyDown={(e) => {
        if (e.key === "Escape") end(true);
      }}
    >
      <div className="brand10">
        <img width="38" src="/mark.svg" alt="" />
        BharatHealth <b>AI</b>
      </div>
      <button autoFocus onClick={() => end(true)}>
        Skip intro ↗
      </button>
      <canvas ref={ref} width="960" height="340" aria-hidden="true" />
      <a href="tel:112">Emergency in India · 112</a>
      <div
        role="progressbar"
        aria-label="Loading visual assets"
        aria-valuenow={progress}
      >
        <span>LOADING</span>
        {progress}%
      </div>
    </div>
  );
}
