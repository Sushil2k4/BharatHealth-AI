import { useEffect, useRef, useState } from "react";
import { Pause, Play } from "lucide-react";
import { field } from "./anatomy";

export default function Portrait() {
  const mount = useRef<HTMLDivElement>(null);
  const [paused, pause] = useState(
    () => matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const stopped = useRef(paused);
  const [live, enable] = useState(false);
  useEffect(() => {
    stopped.current = paused;
  }, [paused]);
  useEffect(() => {
    const host = mount.current!;
    let gone = false,
      release = () => {};
    const compact = matchMedia("(max-width: 800px)").matches;
    const { xyz, rgb, sizes } = field(compact);
    // Static projected version also appears before WebGL initializes.
    const still = host.querySelector("canvas")!,
      ctx = still.getContext("2d");
    if (ctx) {
      ctx.globalCompositeOperation = "lighter";
      for (let i = 0; i < sizes.length; i++) {
        const j = i * 3;
        ctx.fillStyle = `rgba(112,255,215,${rgb[j + 1] * 0.78})`;
        ctx.fillRect(
          360 + xyz[j] * 7 + xyz[j + 2] * 1.6,
          334 - xyz[j + 1] * 7,
          sizes[i],
          sizes[i],
        );
      }
    }
    async function setup() {
      const T = await import("./rendering");
      if (gone) return;
      const surface = document.createElement("canvas");
      const context = surface.getContext("webgl2", {
        alpha: true,
        powerPreference: "low-power",
      });
      if (!context) return;
      const renderer = new T.WebGLRenderer({
        canvas: surface,
        context,
        alpha: true,
        powerPreference: "low-power",
        antialias: false,
      });
      const canvas = renderer.domElement,
        scene = new T.Scene(),
        camera = new T.PerspectiveCamera(36, 1, 1, 400);
      const geometry = new T.BufferGeometry();
      geometry.setAttribute("position", new T.Float32BufferAttribute(xyz, 3));
      geometry.setAttribute("tint", new T.Float32BufferAttribute(rgb, 3));
      geometry.setAttribute("size", new T.Float32BufferAttribute(sizes, 1));
      const material = new T.ShaderMaterial({
        transparent: true,
        blending: T.AdditiveBlending,
        depthWrite: false,
        uniforms: { clock: { value: 0 }, scale: { value: 1 } },
        vertexShader: `attribute float size;attribute vec3 tint;varying vec3 v;uniform float clock,scale;
 void main(){
 vec4 p=modelViewMatrix*vec4(position,1.);
 float beam=pow(max(0.,cos(position.y*.12+clock*1.7+position.z*.05)),12.);
 v=tint*(1.0+.58*beam)*smoothstep(-200.,-110.,p.z);
 gl_Position=projectionMatrix*p;
 gl_PointSize=max(1.,size*scale*150./-p.z);
 }`,
        fragmentShader: `varying vec3 v;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(v,1.-smoothstep(.12,.5,d));}`,
      });
      const points = new T.Points(geometry, material);
      scene.add(points);
      let t = 0,
        last = 0,
        frame = 0,
        x = 0,
        y = 0,
        visible = true;
      function resize() {
        const w = host.clientWidth || 1,
          h = host.clientHeight || 1;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        const ratio = Math.min(devicePixelRatio, compact ? 1.25 : 1.6);
        renderer.setPixelRatio(ratio);
        renderer.setSize(w, h, false);
        material.uniforms.scale.value =
          ((ratio * h) / 540) * (compact ? 1.65 : 1.15);
        draw();
      }
      function draw() {
        const scroll = stopped.current ? 0 : Math.min(1, scrollY / innerHeight);
        points.rotation.y =
          -0.37 + Math.sin(t * 0.38) * 0.14 + x * 0.37 - scroll * 0.6;
        points.rotation.x = 0.055 + y * 0.15;
        camera.position.z = 151 + scroll * 21;
        camera.position.y = -4 + scroll * 5;
        material.uniforms.clock.value = t;
        renderer.render(scene, camera);
      }
      function tick(now: number) {
        if (gone || !visible) return;
        if (!stopped.current && now - last > 32) {
          t += Math.min(0.06, (now - last) / 1000);
          last = now;
          draw();
        }
        frame = requestAnimationFrame(tick);
      }
      function move(e: PointerEvent) {
        if (e.pointerType !== "mouse" || stopped.current) return;
        const box = host.getBoundingClientRect();
        x = (e.clientX - box.left) / box.width - 0.5;
        y = (e.clientY - box.top) / box.height - 0.5;
      }
      function lost() {
        release();
        canvas.remove();
        still.hidden = false;
        enable(false);
      }
      canvas.addEventListener("webglcontextlost", lost);
      host.addEventListener("pointermove", move);
      const ro = new ResizeObserver(resize);
      const io = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        cancelAnimationFrame(frame);
        if (visible) frame = requestAnimationFrame(tick);
      });
      release = () => {
        io.disconnect();
        ro.disconnect();
        host.removeEventListener("pointermove", move);
        canvas.removeEventListener("webglcontextlost", lost);
        cancelAnimationFrame(frame);
        geometry.dispose();
        material.dispose();
        renderer.dispose();
        if (!context.isContextLost()) renderer.forceContextLoss();
        canvas.remove();
      };
      resize();
      host.append(canvas);
      still.hidden = true;
      enable(true);
      ro.observe(host);
      io.observe(host);
    }
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches)
      setup().catch(() => {
        release();
        still.hidden = false;
      });
    return () => {
      gone = true;
      release();
    };
  }, []);
  return (
    <div className="portrait">
      <div className="anatomy" ref={mount} aria-hidden="true">
        <canvas width="720" height="720" />
      </div>
      {live && (
        <button
          className="artControl"
          aria-label={paused ? "Play animation" : "Pause animation"}
          onClick={() => pause(!paused)}
        >
          {paused ? <Play size={14} /> : <Pause size={14} />}
        </button>
      )}
    </div>
  );
}
