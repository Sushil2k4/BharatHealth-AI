// One curved strip per leaf. Draw from the back of the book to the reader.
const vertex = `#version 300 es
uniform vec4 gesture;
uniform float narrow;
out vec3 paper;
void main(){
 float s=float(gl_VertexID/2)/96.;
 float h=float(gl_VertexID%2);
 float side=gl_InstanceID%2==0?-1.:1.;
 float layer=float(gl_InstanceID/2)/29.;
 float arc=sin(s*3.14159);
 float turn=gesture.z*.16+gesture.x*side*.048+gesture.y*.018;
 // Clip the buried part of each opaque leaf to limit fragment overdraw.
 float visiblePart=layer>.999?1.:.17;
 float z=layer*.19+arc*.07+s*s*turn*.15-.18*(1.-h)*visiblePart;
 float spine=mix(.17,.11,narrow);
 float height=mix(.75,.49,narrow)+turn;
 float reach=.82+layer*.47;
 float x=s*reach;
 float f=pow(1.-layer,.85);
 float y=spine+f*(height-spine)*s*s + .057*arc*(f-.42)
           -layer*(.15+.12*s)-(.46+.28*s)*(1.-h)*visiblePart;
 float w=1.-z;
 gl_Position=vec4(x*side,2.*y-w,-z,w);
 paper=vec3(s,1.-(1.-h)*visiblePart,layer);
}`;
const fragment = `#version 300 es
precision highp float;
uniform vec4 gesture;
in vec3 paper;
out vec4 color;
void main(){
 float x=paper.x, h=paper.y, l=paper.z;
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
 float edge=1.-smoothstep(0.,1.55,(1.-h)/fwidth(h));
 float tip=1.-smoothstep(0.,1.35,(1.-x)/fwidth(x));
 float depth=exp(-66.*(1.-h));
 float line=step(.91,fract(158.*x))*step(.75,fract(23.*h));
 float glow=.5+.5*cos(11.*x-6.*l+gesture.w+gesture.x);
 float band=exp(-50.*pow(abs(x-.56+.24*l+.07*gesture.x),2.));
 vec3 base=mix(vec3(.145,.064,.039),vec3(.78,.31,.072),.24+.36*glow+.27*band);
 base*=.31+.83*depth+.24*band;
 base+=vec3(.38,.22,.11)*exp(-39.*x);
 vec3 trim=mix(vec3(.71,.36,.13),vec3(1.,.91,.67),.28+.55*glow+.17*band);
 color=vec4(mix(base,trim,max(edge,tip))+.076*(grain-.5)+.065*line,1.);
}`;
export function unfold(canvas: HTMLCanvasElement, failed: () => void) {
  const context = canvas.getContext("webgl2", {
    alpha: true,
    antialias: true,
    depth: false,
  });
  if (!context) return;
  const gl = context;
  const program = gl.createProgram()!;
  for (const [type, source] of [
    [gl.VERTEX_SHADER, vertex],
    [gl.FRAGMENT_SHADER, fragment],
  ] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    gl.deleteProgram(program);
    return;
  }
  gl.useProgram(program);
  const move = gl.getUniformLocation(program, "gesture"),
    narrow = gl.getUniformLocation(program, "narrow");
  const area = canvas.parentElement!;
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
      1.5,
      1920 / area.clientWidth,
      1280 / area.clientHeight,
    );
    canvas.width = Math.round(area.clientWidth * d);
    canvas.height = Math.round(area.clientHeight * d);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform1f(
      narrow,
      Math.min(1, Math.max(0, (1.32 - canvas.width / canvas.height) * 1.3)),
    );
    if (paused) paint();
  }
  function draw(now: number) {
    const delta = Math.min(64, now - previous);
    if (delta >= 32) {
      time += delta;
      previous = now;
      x += (tx - x) * 0.12;
      y += (ty - y) * 0.12;
      paint();
    }
    frame = requestAnimationFrame(draw);
  }
  function paint() {
    const top = area.getBoundingClientRect().top;
    gl.uniform4f(
      move,
      x,
      y,
      Math.min(1, Math.max(0, -top / area.clientHeight)),
      0.85 * Math.sin(time * 0.00045),
    );
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 194, 60);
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
  canvas.addEventListener("webglcontextlost", failed);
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
      canvas.removeEventListener("webglcontextlost", failed);
      gl.deleteProgram(program);
    },
  };
}
