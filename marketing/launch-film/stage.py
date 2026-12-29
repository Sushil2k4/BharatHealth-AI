"""GPU stage. Coordinates use a 1080-line design grid and a perspective camera."""

from pathlib import Path
import moderngl as gl
import numpy as np
from PIL import Image
from functools import lru_cache
import typeplates

HEAD = """#version 330
uniform vec2 res;
uniform float T;
uniform vec3 rot;
mat2 spin(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 turn(vec3 p){
 p.yz=spin(rot.x)*p.yz;
 p.xz=spin(rot.y)*p.xz;
 p.xy=spin(rot.z)*p.xy;
 return p;
}
float hash(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
"""
VERT = (
    HEAD
    + """
uniform vec2 size,center;
uniform float focal;
uniform int mode;
in vec2 pt;
out vec2 uv;
void main(){
 vec2 q=(pt-.5)*size; if(mode==5||mode==8) q=spin(.71+.49*sin(T*.41))*q;vec3 p=turn(vec3(q,0));
 float w=1.-p.z/focal;
 gl_Position=vec4(p.xy*2./res+(center*2./res-1.)*w,0,w);
 uv=pt;
}
"""
)
FRAG = (
    HEAD
    + """
in vec2 uv;
uniform vec2 size;
uniform vec4 color,params,crop;
uniform int mode;
uniform sampler2D tex;
out vec4 pixel;
float rounded(vec2 p,vec2 b,float r){vec2 h=abs(p)-b+r;return length(max(h,0.))+min(max(h.x,h.y),0.)-r;}
void main(){
 vec2 p=uv-.5; vec2 px=p*size;
 float r=params.x;
 float d=rounded(px,.5*size,r);
 float a=color.a*(1.-smoothstep(-1.1,.0,d));
 vec3 c=color.rgb;
 if(mode==0){
    vec2 q=p*vec2(1.1,1.);
    float halo=exp(-4.*dot(q-vec2(.45,.27),q-vec2(.45,.27)));
    float halo2=exp(-5.*dot(q+vec2(.32,-.32),q+vec2(.32,-.32)));
    float light=0.5+0.5*sin(uv.x*4.2+uv.y*2.+T*.27);
    vec3 dim=vec3(.044,.042,.040)+vec3(.195,.102,.036)*halo+vec3(.062,.052,.043)*halo2+vec3(.024,.018,.014)*light;
    vec3 paper=vec3(.989,.975,.940)-vec3(.088,.103,.123)*dot(p,p)-vec3(.045,.06,.09)*halo;
    c=mix(dim,paper,params.y);
    c+=(hash(floor(gl_FragCoord.xy))-.5)*.016;
    a=1.;
 }else if(mode==1||mode==2){
    vec4 s=texture(tex,mix(crop.xy,crop.zw,uv));
    if(mode==1)c*=s.rgb;
    a*=s.a;
    if(uv.y>params.z||uv.x>params.w) a=0.;
    if(mode==1 && params.y>0.){
       float band=uv.x+.35*uv.y-params.y;
       c+=vec3(.14,.124,.115)*exp(-48.*band*band);
    }
 }else if(mode==3){
    float blur=params.y;
    a=color.a*exp(-pow(max(0.,rounded(px,.5*size-blur*2.,r))/blur,2.));
 }else if(mode==4){
    float l=sin(uv.x*12.+uv.y*2.+T*1.14)*.27+.35;
    c*=.36+l;
    c+=vec3(.47,.39,.27)*exp(-120.*pow(abs(uv.x-.22+.08*uv.y),2.));
 }else if(mode==5){
    float e=params.y;
    float edge=exp(-abs(d+3.)*.45)+.32*exp(-abs(d+16.)*.8);
    float rad=length(px);
    float axis=abs(rad-88.);
    float circuit=exp(-.55*axis)+.48*exp(-.8*abs(rad-99.));
    float spec=exp(-pow(abs(p.x+.45*p.y-.3*sin(T*1.9))*6.,2.));
    vec2 cell=mod(px+14.,28.)-14.;
    float dots=1.-smoothstep(1.2,2.4,length(cell));
    float wave=exp(-.00036*pow(abs(rad-mod(T*143.,550.)),2.));
    float rails=exp(-abs(abs(px.x)-196.))+.58*exp(-abs(abs(px.y)-196.));
    float wire=exp(-.7*min(abs(px.x),abs(px.y)));
    vec3 gold=vec3(1.,.63,.255);
    c=vec3(.11,.106,.098)+vec3(.11,.101,.084)*spec+gold*(.12*e+edge*(.53+.66*e+spec)+.43*circuit+.12*rails+.31*dots+.11*wire+e*(wave*(.18+.68*dots)+1.45*exp(-rad*.038)));
    a*=min(1.,.77+edge+circuit+e*.14);
 }else if(mode==6){
    float mask=uv.x+.065*(uv.y-.5);
    float edge=mask-params.y;
    a=color.a*(1.-smoothstep(.003,.014,edge));
    c+=vec3(.23,.145,.05)*exp(-abs(edge)*34.);
 }
 pixel=vec4(c,a);
}"""
)
# Full geometry for the curved leaves, with analytic tangents and traveling reflections.
LEAF = (
    HEAD
    + """
in vec2 pt;
uniform vec2 center;
uniform float zoom,op;
out vec3 wpos,nor;
out vec2 uv;
flat out float sheet;
vec3 field(float u,float v,float i){
 float x=(u-.5)*3500.;
 float b=x*.00154-.35+T*.29+i*.036;
 float twist=sin(b)*.49+.09*i-.88;
 float rib=(i-14.)*21.;
 float width=540.;
 float y=sin(b)*188.+rib*cos(twist)+v*width*sin(twist);
 float z=cos(b*.84)*140.+rib*sin(twist)-v*width*cos(twist);
 return turn(vec3(x,y,z));
}
void main(){
 float j=float(gl_InstanceID);
 vec3 p=field(pt.x,pt.y,j);
 vec3 dx=field(pt.x+.0001,pt.y,j)-p;
 vec3 dy=field(pt.x,pt.y+.002,j)-p;
 nor=normalize(cross(dx,dy));wpos=p;
 float w=1.-p.z/2400.;
 gl_Position=vec4(p.xy*zoom*2./res+(center*2./res-1.)*w,-p.z/2400.,w);
 uv=pt;
 sheet=j;
}
"""
)
COPPER = (
    HEAD
    + """
in vec3 wpos,nor;
in vec2 uv;
flat in float sheet;
uniform float op;
out vec4 pixel;
void main(){
 vec3 n=normalize(nor);
 vec3 eye=normalize(vec3(0.,0.,2400.)-wpos);
 vec3 h=normalize(eye+normalize(vec3(.24,-.61,.91)));
 float spec=abs(dot(h,n));
 float x=uv.x*9.-T*.65;
 float rolling=.5+.5*cos(x+sheet*.085);
 float gloss=.5+.5*cos(x*1.88-sheet*.05);
 float light=rolling*rolling;
 float rim=pow(1.-min(1.,abs(dot(eye,n))),3.);
 float side=exp(-uv.y*10.);
 float edge=exp(-uv.y/max(.003,fwidth(uv.y)*1.38));
 float metal=pow(spec,18.)*.62+.26*rim;
 float grains=hash(floor(uv*vec2(1830,16000)));
 vec3 dark=vec3(.055,.045,.036);
 vec3 copper=vec3(.76,.356,.123);
 vec3 foil=vec3(1.,.735,.406);
 vec3 c=dark+copper*(.14+metal+.52*side)*(.24+light)*(.6+grains*.12);
 c+=foil*((.35+light*1.45)*edge+pow(gloss,18.)*(.2*rim+.152)*side+pow(spec,65.)*.87);
 c*=.5+.5*smoothstep(0.,5.,sheet);
 pixel=vec4(c,op);
}
"""
)


def rgb(code):
    return tuple(bytes.fromhex(code)) if isinstance(code, str) else code


class Stage:
    def __init__(self, width, height):
        self.gl = g = gl.create_standalone_context(require=330)
        print(g.info["GL_RENDERER"], width, height, flush=True)
        self.W, self.H = (1080, 1920) if height > width else (1920, 1080)
        self.fb = g.simple_framebuffer((width, height), components=4)
        self.fb.use()
        self.program = g.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.metal = g.program(vertex_shader=LEAF, fragment_shader=COPPER)
        for program in [self.program, self.metal]:
            program["res"].value = (self.W, self.H)
        self.quad = g.simple_vertex_array(
            self.program, g.buffer(np.array([[0, 0], [0, 1], [1, 0], [1, 1]], "f")), "pt"
        )
        # Equal parameter distances for the extruded leaves.
        grid = np.array(
            [(u, v) for u in np.linspace(0, 1, 301) for v in (0, 0.003, 0.009, 0.045, 0.24, 1)], "f"
        )
        ids = np.array(
            [[i, i + 1, i + 6, i + 6, i + 1, i + 7] for i in range(len(grid) - 6) if i % 6 < 5], "i"
        )
        self.mesh = g.simple_vertex_array(
            self.metal, g.buffer(grid), "pt", index_buffer=g.buffer(ids)
        )
        g.enable(gl.BLEND)
        g.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.empty = g.texture((1, 1), 4, bytes([255] * 4))

    @lru_cache(maxsize=90)
    def texture(self, item):
        if isinstance(item, str):
            f = Path("captures") / (item + ".webp")
            im = Image.open(f).convert("RGBA")
        else:
            im = Image.open(typeplates.key(*item)).convert("RGBA")
        tex = self.gl.texture(im.size, 4, im.tobytes())
        tex.repeat_x = tex.repeat_y = False
        tex.build_mipmaps()
        tex.anisotropy = 4
        return tex

    def begin(self, t):
        self.fb.clear()
        for p in (self.program, self.metal):
            p["T"].value = t

    def quad_draw(
        self,
        x,
        y,
        w,
        h,
        c,
        a,
        mode=7,
        r=0,
        param=0,
        rot=(0, 0, 0),
        tex=None,
        crop=(0, 0, 1, 1),
        reveal=1,
        cut=1,
        focal=2300,
    ):
        if a < 0.001 or w <= 0 or h <= 0:
            return
        pr = self.program
        (tex or self.empty).use()
        pr["size"].value = (w, h)
        pr["center"].value = (x, y)
        pr["rot"].value = rot
        pr["mode"].value = mode
        pr["params"].value = (r, param, reveal, cut)
        pr["crop"].value = crop
        pr["focal"].value = focal
        pr["color"].value = (*(v / 255 for v in rgb(c)), min(1, a))
        self.quad.render(gl.TRIANGLE_STRIP)

    def leaf(self, x, y, zoom, rot, a):
        if a < 0.001:
            return
        pr = self.metal
        pr["center"].value = x, y
        pr["rot"].value = rot
        pr["zoom"].value = zoom
        pr["op"].value = a
        self.gl.enable(gl.DEPTH_TEST)
        self.mesh.render(instances=29)
        self.gl.disable(gl.DEPTH_TEST)

    def pixels(self):
        return self.fb.read(components=4)
