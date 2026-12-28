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
    time = 0;
  function fit() {
    const d = Math.min(
      devicePixelRatio,
      area.clientWidth < 680 ? 1.22 : 1.5,
      1920 / area.clientWidth,
      1280 / area.clientHeight,
    );
    width = Math.round(area.clientWidth * d);
    height = Math.round(area.clientHeight * d);
    dirty = true;
    if (paused) paint();
  }
  function draw(now: number) {
    const delta = Math.min(64, now - previous);
    if (delta >= (area.clientWidth < 680 ? 40 : 32)) {
      time += delta;
      previous = now;
      x += (tx - x) * 0.12;
      y += (ty - y) * 0.12;
      paint();
    }
    frame = requestAnimationFrame(draw);
  }
  function paint() {
    if (busy || !width || !height) return;
    busy = true;
    dirty = false;
    const scroll = Math.min(
      1,
      Math.max(0, -area.getBoundingClientRect().top / area.clientHeight),
    );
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
      document.removeEventListener("visibilitychange", toggle);

      worker.onmessage = null;
      worker.onerror = null;
      worker.terminate();
      canvas.remove();
    },
  };
}
