// Draw the nearest opaque strips first so depth testing can discard hidden fragments.
const vertex = `#version 300 es
uniform vec4 gesture;
uniform float narrow;
out vec3 paper;
out vec3 world;
void main(){
 float s=float(gl_VertexID/2)/96.;
 float h=float(gl_VertexID%2);
 float side=gl_InstanceID%2==0?-1.:1.;
 float layer=float(29-gl_InstanceID/2)/29.;
 float arc=sin(s*3.141593);
 float travel=smoothstep(0.,.92,gesture.z);
 float width=mix(.86,1.24,layer)-.054*side*(1.-narrow);
 float depth=.23*layer+.058*arc+.048*side*arc*(.6-layer);
 float spine=mix(.166,.102,narrow);
 float fan=pow(1.-layer,.87);
 float lip=mix(.753,.47,narrow)+.072*side*(1.-narrow)+travel*.16;
 // Shape the two banks around a common binding. Twist the far edges out of plane.
 float turn=sin(3.141593*layer+s*1.8)*arc;
 float rise=fan*(lip-spine)*s*s + .043*arc*(fan-.5)
   +(.064+.058*travel)*side*turn -layer*(.148+.142*s);
 float exposed=layer>.999?1.:.20;
 float cut=(1.-h)*exposed;
 float ridge=(1.-cos(3.141593*s))*.5;
 vec3 p=vec3(side*width*s,2.*(spine+rise)-1.,depth+ridge*.045*side);
 p.y-=cut*(.87+.63*s);
 p.z-=cut*.18;
 // Camera revolves around the binding, with a small forward dolly on exit.
 float yaw=gesture.x*.082+.066*travel;
 float pitch=gesture.y*.046-.06*travel;
 mat2 yRot=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw));
 mat2 xRot=mat2(cos(pitch),-sin(pitch),sin(pitch),cos(pitch));
 p.xz=yRot*p.xz;
 p.yz=xRot*p.yz;
 p.x+=.038*(1.-narrow)+.04*travel;
 world=p;
 float w=1.-.68*p.z-.11*travel;
 gl_Position=vec4(p.x,p.y+1.-w,-p.z,w);
 paper=vec3(s,1.-cut,layer);
}`;
const fragment = `#version 300 es
precision highp float;
uniform vec4 gesture;
in vec3 paper;
in vec3 world;
out vec4 color;
void main(){
 float s=paper.x,h=paper.y,l=paper.z;
 float brush=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5;
 float edge=1.-smoothstep(0.,1.38,(1.-h)/max(fwidth(h),.00001));
 float end=1.-smoothstep(0.,1.32,(1.-s)/max(fwidth(s),.00001));
 vec3 eye=normalize(vec3(0.,.22,1.48)-world);
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 if(dot(n,eye)<0.)n=-n;
 vec3 light=normalize(vec3(-.61+.3*gesture.x,1.06,.69)-world);
 float wrap=max(dot(n,light),0.);
 vec3 mirrored=reflect(-eye,n);
 float grazing=pow(1.-max(0.,dot(n,eye)),3.);
 // Two long studio lights reflected across the brushed surfaces.
 float u=world.x+.28*mirrored.x+.22*l-.07*gesture.w;
 float strip=exp(-34.*(u-.51)*(u-.51))+.78*exp(-49.*(u+.67)*(u+.67));
 float sheen=pow(max(dot(n,normalize(eye+light)),0.),14.);
 float occlusion=.28+.8*exp(-53.*(1.-h));
 vec3 copper=mix(vec3(.285,.09,.043),vec3(.96,.48,.195),.24+.48*wrap+.26*strip);
 vec3 base=occlusion*copper*(.76+.51*strip+.36*sheen+.12*brush);
 base+=vec3(.21,.109,.056)*exp(-25.*s);
 vec3 glint=mix(vec3(.65,.275,.09),vec3(1.,.925,.696),clamp(.16+.73*strip+.31*sheen+.25*grazing,0.,1.));
 float polish=exp(-38.*pow(abs(s-.55+.29*l-.048*gesture.w),2.));
 glint+=vec3(.33,.25,.16)*polish;
 base+=vec3(.42,.23,.085)*polish*exp(-104.*(1.-h));
 vec3 result=mix(base,glint,max(edge,end));
 color=vec4(mix(vec3(.21,.105,.064),result,.85+.15*l)+.04*brush,1.);
}`;

type Draw = {
  width: number;
  height: number;
  x: number;
  y: number;
  scroll: number;
  time: number;
};
function renderer(canvas: OffscreenCanvas) {
  const context = canvas.getContext("webgl2", {
    alpha: true,
    antialias: true,
    depth: true,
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
  gl.enable(gl.DEPTH_TEST);
  gl.depthFunc(gl.LEQUAL);
  const move = gl.getUniformLocation(program, "gesture"),
    narrow = gl.getUniformLocation(program, "narrow");

  canvas.addEventListener("webglcontextlost", () => self.postMessage("lost"));
  return ({ width, height, x, y, scroll, time }: Draw) => {
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    gl.viewport(0, 0, width, height);
    gl.uniform1f(
      narrow,
      Math.min(1, Math.max(0, (1.32 - width / height) * 1.3)),
    );
    gl.uniform4f(move, x, y, scroll, 0.85 * Math.sin(time * 0.00045));
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 194, 60);
  };
}
let render: ReturnType<typeof renderer>;
self.onmessage = (event: MessageEvent<OffscreenCanvas | Draw>) => {
  if (event.data instanceof OffscreenCanvas) {
    render = renderer(event.data);
    if (!render) self.postMessage("lost");
  } else if (render) {
    render(event.data);
    self.postMessage("painted");
  }
};
export {};
