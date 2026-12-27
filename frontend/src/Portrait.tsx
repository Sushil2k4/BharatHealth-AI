import { useEffect, useRef, useState } from "react";
import { Pause, Play } from "lucide-react";
import { field } from "./anatomy";

export default function Portrait() {
  const mount = useRef<HTMLDivElement>(null);
  const [paused, pause] = useState(
    () => matchMedia("(prefers-reduced-motion: reduce)").matches,
  );
  const stopped = useRef(paused);
  const wake = useRef(() => {});
  const [live, enable] = useState(false);
  useEffect(() => {
    stopped.current = paused;
    wake.current();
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
        ctx.fillStyle = `rgba(99,209,255,${rgb[j + 1] * 0.78})`;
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
        uniforms: {
          lightX: { value: 0 },
          clock: { value: 0 },
          scale: { value: 1 },
        },
        vertexShader: `attribute float size;attribute vec3 tint;varying vec3 v;uniform float lightX,clock,scale;
 void main(){
 vec4 p=modelViewMatrix*vec4(position,1.);
 float beam=pow(max(0.,cos(position.y*.12+clock*1.7+position.z*.05)),12.);
 vec3 n=normalize(position-vec3(0.,19.,0.));
 float edge=pow(1.-abs(n.z),2.);
 float key=clamp(dot(n,normalize(vec3(-.76+lightX,.7,.25))),0.,1.);
 float core=1.-smoothstep(8.,21.,distance(position,vec3(2.,22.,0.)));
 vec3 spectral=mix(vec3(.43,.26,1.),vec3(.07,.96,1.),key+.15);
 spectral=mix(spectral,vec3(1.,.52,.11),max(core,smoothstep(.8,1.,tint.r/max(.001,tint.g))));
 v=spectral*tint.g*(.48+.56*key+.74*edge+.58*beam)*smoothstep(-200.,-110.,p.z);
 gl_Position=projectionMatrix*p;
 gl_PointSize=max(1.,size*scale*150./-p.z);
 }`,
        fragmentShader: `varying vec3 v;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(v,1.-smoothstep(.12,.5,d));}`,
      });
      const points = new T.Points(geometry, material);
      scene.add(points);
      // Curving stream below the face. Each strand occupies a different depth plane.
      const stream = new T.BufferGeometry();
      const beads: number[] = [];
      const steps = compact ? 240 : 480;
      for (let lane = 0; lane < (compact ? 24 : 52); lane++) {
        for (let j = 0; j < steps; j++)
          beads.push(
            j / steps,
            lane / (compact ? 24 : 52),
            Math.sin(j * 117 + lane * 373),
          );
      }
      stream.setAttribute("position", new T.Float32BufferAttribute(beads, 3));
      const silk = new T.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: T.AdditiveBlending,
        uniforms: material.uniforms,
        vertexShader: `uniform float clock,scale;varying vec3 v;
      void main(){
      float u=position.x, h=position.y-.5;
      float a=6.283*u+clock*.16;
      vec3 pos=vec3(129.*u-64.,-22.+10.*sin(u*6.6+.5+h*.8)+h*12.*cos(a+u*4.),14.+15.*cos(a+2.*h));
      pos.y+=2.*sin(h*7.+u*14.+clock*.4)+position.z*.1;
      vec4 p=modelViewMatrix*vec4(pos,1.);
      vec3 c=mix(vec3(.09,.98,.77),vec3(.18,.44,1.),smoothstep(.12,.6,u));
      c=mix(c,vec3(.82,.36,1.),smoothstep(.5,.75,u));
      float glint=pow(max(0.,sin(12.*u-clock*.65+h)),16.);
      v=c*(.32+.14*position.z+.46*glint)*smoothstep(0.,.24,u)*(1.-smoothstep(.85,1.,u));
      gl_Position=projectionMatrix*p;gl_PointSize=max(1.,scale*1.55);
      }`,
        fragmentShader: material.fragmentShader,
      });
      const ribbon = new T.Points(stream, silk);
      ribbon.frustumCulled = false;
      scene.add(ribbon);
      let t = 0,
        last = 0,
        frame = 0,
        tx = 0,
        ty = 0,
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
        x += (tx - x) * 0.085;
        y += (ty - y) * 0.085;
        ribbon.rotation.y = 0.1 - x * 0.34 + scroll * 0.62;
        ribbon.position.y = scroll * 28;
        material.uniforms.lightX.value = x;
        points.rotation.y =
          -0.37 + Math.sin(t * 0.38) * 0.14 + x * 0.37 - scroll * 0.6;
        points.rotation.x = 0.055 + y * 0.15;
        camera.position.z = 151 + scroll * 21;
        camera.position.y = -4 + scroll * 5;
        material.uniforms.clock.value = t;
        renderer.render(scene, camera);
      }
      function tick(now: number) {
        if (gone || !visible || stopped.current || document.hidden) return;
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
        tx = (e.clientX - box.left) / box.width - 0.5;
        ty = (e.clientY - box.top) / box.height - 0.5;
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
      function schedule() {
        cancelAnimationFrame(frame);
        if (visible && !document.hidden && !stopped.current && !gone)
          frame = requestAnimationFrame(tick);
      }
      wake.current = schedule;
      document.addEventListener("visibilitychange", schedule);
      const io = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        schedule();
      });
      release = () => {
        document.removeEventListener("visibilitychange", schedule);
        wake.current = () => {};
        io.disconnect();
        ro.disconnect();
        host.removeEventListener("pointermove", move);
        canvas.removeEventListener("webglcontextlost", lost);
        cancelAnimationFrame(frame);
        geometry.dispose();
        stream.dispose();
        silk.dispose();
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
    const preference = matchMedia("(prefers-reduced-motion: reduce)");
    const change = () => {
      if (preference.matches) pause(true);
    };
    preference.addEventListener("change", change);
    if (!preference.matches)
      setup().catch(() => {
        release();
        still.hidden = false;
      });
    return () => {
      preference.removeEventListener("change", change);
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
