// The cover stays an SVG until the worker reports its first WebGL frame.
export function unfold(
  slot: HTMLDivElement,
  ready: () => void,
  failed: () => void,
) {
  const canvas = document.createElement("canvas");
  if (!canvas.transferControlToOffscreen || !window.Worker) return;
  const screen = canvas.transferControlToOffscreen();
  const worker = new Worker(new URL("./fold.worker.ts", import.meta.url), {
    type: "module",
  });
  const area = slot.parentElement!;
  canvas.className = "leaves";
  slot.appendChild(canvas);
  let width = 0,
    height = 0,
    busy = false,
    first = true,
    dirty = true;
  worker.onerror = failed;
  worker.onmessage = ({ data }) => {
    if (data !== "painted") {
      failed();
      return;
    }
    busy = false;
    if (first) {
      first = false;
      ready();
    }
    if (dirty && paused) paint();
  };
  worker.postMessage(screen, [screen]);
  let x = 0,
    y = 0,
    tx = 0,
    ty = 0,
    frame = 0,
    visible = false,
    paused = false,
    previous = 0,
    time = 0,
    interval = 32,
    scroll = 0,
    moved = true;
  function scrolled() {
    moved = true;
  }
  function fit() {
    const w = area.clientWidth,
      h = area.clientHeight;
    const d = Math.min(
      devicePixelRatio,
      w < 680 ? 1.22 : 1.5,
      1920 / w,
      1280 / h,
    );
    interval = w < 680 ? 40 : 32;
    width = Math.round(w * d);
    height = Math.round(h * d);
    moved = true;
    dirty = true;
    if (paused) paint();
  }
  function draw(now: number) {
    // At rest only the slow specular sweep moves. Resume full cadence on input.
    const active =
      moved || dirty || Math.abs(tx - x) + Math.abs(ty - y) > 0.002;
    const delta = Math.min(100, now - previous);
    if (delta >= (active ? interval : 80)) {
      time += delta;
      previous = now;
      const ease = 1 - Math.pow(0.88, delta / 33);
      x += (tx - x) * ease;
      y += (ty - y) * ease;
      paint();
    }
    frame = requestAnimationFrame(draw);
  }
  function paint() {
    if (busy || !width || !height) return;
    busy = true;
    dirty = false;
    if (moved) {
      const rect = area.getBoundingClientRect();
      scroll = Math.min(1, Math.max(0, -rect.top / Math.max(1, rect.height)));
      moved = false;
    }
    worker.postMessage({ width, height, x, y, scroll, time });
  }
  function toggle() {
    cancelAnimationFrame(frame);
    if (visible && !document.hidden && !paused)
      frame = requestAnimationFrame(draw);
  }
  function track(e: PointerEvent) {
    if (e.pointerType === "mouse") {
      tx = (e.clientX / innerWidth) * 2 - 1;
      ty = (e.clientY / innerHeight) * 2 - 1;
    }
  }
  const size = new ResizeObserver(fit),
    view = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      toggle();
    });
  size.observe(area);
  view.observe(area);
  area.addEventListener("pointermove", track);
  window.addEventListener("scroll", scrolled, { passive: true });
  document.addEventListener("visibilitychange", toggle);

  return {
    pause(value: boolean) {
      paused = value;
      toggle();
    },
    dispose() {
      cancelAnimationFrame(frame);
      view.disconnect();
      size.disconnect();
      area.removeEventListener("pointermove", track);
      window.removeEventListener("scroll", scrolled);
      document.removeEventListener("visibilitychange", toggle);

      worker.onmessage = null;
      worker.onerror = null;
      worker.terminate();
      canvas.remove();
    },
  };
}
