"""Small cinematic GL renderer (runs on llvmpipe). Units: metres, y up, north = -z."""
import os, numpy as np, moderngl, math
W, H = 1920, 1080
R=os.environ.get("LIFE800",os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ---------------------------------------------------------------- maths
def norm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def look(eye, at, up=(0, 1, 0)):
    eye = np.asarray(eye, float); f = norm(np.asarray(at, float) - eye); s = norm(np.cross(f, up)); u = np.cross(s, f)
    m = np.eye(4); m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f; m[:3, 3] = -m[:3, :3] @ eye; return m
def persp(fov, asp, n, f):
    t = 1 / math.tan(math.radians(fov) / 2); m = np.zeros((4, 4)); m[0, 0] = t / asp; m[1, 1] = t
    m[2, 2] = (f + n) / (n - f); m[2, 3] = 2 * f * n / (n - f); m[3, 2] = -1; return m
def ortho(r, n, f):
    m = np.eye(4); m[0, 0] = 1 / r; m[1, 1] = 1 / r; m[2, 2] = -2 / (f - n); m[2, 3] = -(f + n) / (f - n); return m
def B(m): return np.asarray(m, np.float32).T.tobytes()
def lerp(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x): t = clamp((x - a) / (b - a)) if b != a else float(x >= a); return t * t * (3 - 2 * t)
def ease(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
def eout(t): return 1 - (1 - clamp(t)) ** 3

# ---------------------------------------------------------------- shaders
COMMON = """
float h21(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){return vn(p)*.55+vn(p*2.13+7.)*.3+vn(p*4.7+3.)*.15;}
"""
VS = """#version 330
in vec3 p; in vec3 n; in vec4 c; in vec4 i0; in vec4 i1; in vec4 i2;
// i0 = xyz pos, rotY ; i1 = scale xyz, seed ; i2 = tint rgb, spare
uniform mat4 VP, V;
out vec3 wp, wn; out vec4 col; out vec3 lp; flat out float seed; flat out float spare; out float vd;
uniform float expl; out vec2 lo;
void main(){ float s=sin(i0.w),k=cos(i0.w); vec3 q=p*i1.xyz; vec3 nn=n/i1.xyz;
 q=vec3(k*q.x+s*q.z,q.y,-s*q.x+k*q.z); nn=vec3(k*nn.x+s*nn.z,nn.y,-s*nn.x+k*nn.z);
 wp=q+i0.xyz; lo=vec2(0); if(expl!=0.&&i2.w>1.){ float id=i2.w; lo=(vec2(mod(id,1024.),floor(id/1024.))-512.)*10.*expl; wp.xz+=lo; } wn=nn; col=vec4(c.rgb*i2.rgb,c.a); seed=i1.w; spare=i2.w; lp=p*i1.xyz;
 vd=-(V*vec4(wp,1)).z; gl_Position=VP*vec4(wp,1);} """
FS = """#version 330
in vec3 wp, wn; in vec4 col; in vec3 lp; flat in float seed; flat in float spare; in float vd; in vec2 lo; out vec4 o;
uniform vec3 sunD, sunC, skyC, gndC, fogC, fogS, eye, warmC; uniform float fogK, fogH, night, snow, T, winFrac, shadowTexel, waveT, waveW, waveOn, lightK, detail, hiOn, ghost;
uniform vec4 lmap; uniform vec4 hiBox; uniform vec4 PL[4]; uniform vec3 PC[4]; uniform float festR;
uniform mat4 LVP; uniform sampler2DShadow sh; uniform sampler2D lm; uniform sampler2D wm; uniform float useShadow;
""" + COMMON + """
float shadow(vec3 P,vec3 N){ if(useShadow<.5) return 1.; vec4 q=LVP*vec4(P+N*shadowTexel*1.6,1); vec3 s=q.xyz*.5+.5;
 if(s.x<0.||s.x>1.||s.y<0.||s.y>1.||s.z>1.) return 1.; float r=0.; float e=1./float(textureSize(sh,0).x);
 float a=6.2831*h21(gl_FragCoord.xy); mat2 m=mat2(cos(a),sin(a),-sin(a),cos(a));
 vec2 k[5]=vec2[5](vec2(0),vec2(.9,.3),vec2(-.4,.95),vec2(-.95,-.35),vec2(.4,-.9));
 for(int i=0;i<5;i++) r+=texture(sh,vec3(s.xy+m*k[i]*e*1.5,s.z-.0006)); return r*.2; }
void main(){ vec3 N=normalize(wn); vec3 A=col.rgb; int mt=int(col.a*255.+.5); vec3 E=vec3(0); float ao=1.; float spec=0.;
 vec3 VD=normalize(eye-wp); if(dot(N,VD)<0.&&mt!=7) N=-N;
 float dn=1./(1.+vd*vd/(detail*detail));            // detail fades with distance
 if(mt==1){ // roof tiles: ribs run down-slope
   float along=abs(N.x)>abs(N.z)?lp.z:lp.x; float rib=.5+.5*sin(along*20.); A*=mix(.86,mix(.55,1.12,rib),dn);
   A*=.86+.28*vn(wp.xz*.9+seed*31.); }
 else if(mt==2){ // rammed earth: strata
   float y=wp.y; float st=vn(vec2(y*5.5,floor(y*5.5)*3.+dot(wp.xz,vec2(.04)))); A*=mix(1.,.80+.34*st,dn); A*=.8+.35*fbm(vec2(dot(wp.xz,vec2(.25,.22)),y*.8)); ao=mix(.62,1.,smoothstep(0.,2.6,y)); }
 else if(mt==3){ A*=.75+.5*vn(vec2(lp.x*9.+lp.z*9.,lp.y*1.3)+seed*9.)*dn+.12*(1.-dn); spec=.05; }
 else if(mt==4){ // ground
   float f=fbm(wp.xz*.035); float g=vn(wp.xz*2.1); A*=.76+.34*f+.2*(g-.5)*dn;
   ao=1.-.62*texture(lm,(wp.xz-lo-lmap.xy)/lmap.zw+.5).g; }
 else if(mt==5){ // window
   float on=step(fract(seed*17.31+floor(lp.x*.9)*.37),winFrac); float fl=.86+.14*sin(T*(3.+seed*5.)+seed*60.);
   vec2 g=abs(fract(lp.xy*vec2(3.2,3.2))-.5); float gr=mix(1.,smoothstep(.5,.40,max(g.x,g.y)),dn);
   E=warmC*night*on*fl*3.2*(.25+.75*gr); A*=mix(.5,1.,gr); }
 else if(mt==6){ float w=vn(wp.xz*.2+T*.15)+vn(wp.xz*.5-T*.2); N=normalize(vec3((w-1.)*.06,1.,(vn(wp.zx*.3+T*.1)-.5)*.06)); spec=1.4; }
 else if(mt==7){ A*=.7+.5*vn(wp.xz*.8+wp.y); ao=mix(.55,1.,smoothstep(-.2,.9,lp.y/max(1.,lp.y+.8))); }
 else if(mt==8){ E=A*col.rgb*0.; E=col.rgb*spare; A=vec3(0); }
 else if(mt==9){ A*=.82+.32*fbm(lp.xz*3.+lp.y*2.+seed*11.); }
 if(snow>0.&&mt!=5&&mt!=8&&mt!=6){ float s=smoothstep(.35,.75,N.y+.35*(vn(wp.xz*.6)-.5))*snow; if(mt==4) s*=smoothstep(.12,.4,vn(wp.xz*.21)+.45*vn(wp.xz*1.7)+snow-.72); A=mix(A,vec3(.80,.84,.90),s); }
 float nl=max(dot(N,sunD),0.); float s=nl>0.?shadow(wp,N):0.; if(mt==7) nl=nl*.6+.25;
 vec3 amb=mix(gndC,skyC,N.y*.5+.5)*ao; vec3 L=sunC*nl*s+amb;
 vec2 lu=(wp.xz-lo-lmap.xy)/lmap.zw+.5; vec4 lmv=texture(lm,lu); float lt=lmv.r; if(festR>0.) lt+=lmv.b*smoothstep(0.,500.,festR-length(wp.xz-vec2(0.,-2700.))); // warm night light field
 L+=warmC*lt*lightK*exp(-max(wp.y-1.,0.)*.13)*(.45+.55*max(N.y,.35));
 for(int i=0;i<4;i++){ if(PL[i].w>0.){ vec3 q=PL[i].xyz-wp; float r2=dot(q,q); L+=PC[i]*max(dot(N,q/sqrt(r2))*.8+.2,0.)*exp(-r2/(PL[i].w*PL[i].w))/(1.+r2*.12); } }
 vec3 C=A*L+E; if(spec>0.){ vec3 hv=normalize(sunD+VD); C+=sunC*s*spec*pow(max(dot(N,hv),0.),60.); if(mt==6) C=mix(C,mix(fogC,skyC*1.6,.5),.35+.5*pow(1.-max(dot(N,VD),0.),3.)); }
 if(waveOn>0.&&lu.x>0.&&lu.x<1.&&lu.y>0.&&lu.y<1.){ float a=texture(wm,lu).r*60.; float d=waveT-a; if(d>0.){ float f=exp(-d/waveW)*smoothstep(0.,.12,d); float band=exp(-d*d/.05); vec2 le=smoothstep(vec2(0.),vec2(.035),lu)*smoothstep(vec2(0.),vec2(.035),1.-lu); C+=vec3(1.,.55,.18)*(f*.55+band*1.6)*waveOn*le.x*le.y*(.35+.65*max(N.y,0.)); } }
 if(hiOn>0.){ vec2 q=abs(wp.xz-hiBox.xy)-hiBox.zw; float ins=1.-smoothstep(-2.,14.,max(q.x,q.y)); C*=mix(1.,mix(.16,1.35,ins),hiOn); }
 float d=length(wp-eye); vec3 vd3=(wp-eye)/d; float hf=exp(-max(wp.y,0.)*fogH); float f=1.-exp(-d*fogK*mix(.35,1.,hf));
 vec3 fc=mix(fogC,fogS,pow(max(dot(vd3,sunD),0.),6.)); C=mix(C,fc,f);
 o=vec4(C,vd);} """
SHV = """#version 330
in vec3 p; in vec4 i0; in vec4 i1; uniform mat4 VP; void main(){ float s=sin(i0.w),k=cos(i0.w); vec3 q=p*i1.xyz; q=vec3(k*q.x+s*q.z,q.y,-s*q.x+k*q.z); gl_Position=VP*vec4(q+i0.xyz,1);} """
SKYV = "#version 330\nin vec2 p; out vec2 u; void main(){u=p; gl_Position=vec4(p,.99999,1);}"
SKYF = """#version 330
in vec2 u; out vec4 o; uniform mat4 iVP; uniform vec3 eye,sunD,sunC,skyT,fogC,fogS; uniform float stars,cloud,T,moon; uniform vec3 moonD;
""" + COMMON + """
void main(){ vec4 a=iVP*vec4(u,1,1); vec3 d=normalize(a.xyz/a.w-eye); float h=max(d.y,0.); vec3 c=mix(fogC,skyT,pow(smoothstep(0.,.55,h),.6));
 float sd=max(dot(d,sunD),0.); c=mix(c,fogS,pow(sd,6.)*(1.-smoothstep(0.,.5,h))); c+=sunC*.25*pow(sd,300.);
 if(cloud>0.){ vec2 q=d.xz/(h+.12); float f=fbm(q*1.3+T*.01)+.5*fbm(q*4.+T*.02)-.45; f=smoothstep(.15,.75,f)*smoothstep(0.,.15,h); c=mix(c,mix(fogC,fogS,.5)*1.06+.02,f*cloud); }
 if(stars>0.&&d.y>0.){ vec2 q=vec2(atan(d.z,d.x)*140.,d.y*190.); vec2 i=floor(q); float r=h21(i); if(r>.985){ vec2 f=fract(q)-.5-(vec2(h21(i+3.),h21(i+9.))-.5)*.6; c+=stars*vec3(.8,.88,1.)*smoothstep(.16,.0,length(f))*(r-.985)*70.*(.7+.3*sin(T*2.+r*900.))*smoothstep(0.,.2,h);} }
 if(moon>0.){ float m=dot(d,moonD); float disk=smoothstep(.99966,.99973,m); vec3 md=vec3(1.,.95,.82)*(1.05-.25*fbm(d.xy*190.)); c=mix(c,md*1.7,disk*moon); c+=vec3(.5,.55,.7)*moon*.16*pow(max(m,0.),420.); }
 o=vec4(c,1e6);} """
# textured relief figures (museum cut-outs)
FGV = """#version 330
in vec3 p; in vec3 n; in vec2 t; uniform mat4 VP,V,M; out vec2 uv; out vec3 wn,wp; out float vd; void main(){ vec4 w=M*vec4(p,1); wp=w.xyz; wn=mat3(M)*n; uv=t; vd=-(V*w).z; gl_Position=VP*w; }"""
FGF = """#version 330
in vec2 uv; in vec3 wn,wp; in float vd; out vec4 o; uniform sampler2D tx; uniform vec3 keyD,keyC,rimD,rimC,ambC,tint,fogC,eye; uniform float gray,fogK,fade,dark; uniform vec3 tA,tB,tC;
void main(){ vec4 c=texture(tx,uv); if(c.a<.45) discard; vec3 A=pow(c.rgb,vec3(2.2)); float l=dot(c.rgb,vec3(.3,.59,.11));
 vec3 g=l<.5?mix(tA,tB,l*2.):mix(tB,tC,l*2.-1.); A=mix(A,g,gray)*tint; vec3 N=normalize(wn);
 float k=max(dot(N,keyD)*.72+.28,0.); vec3 VD=normalize(eye-wp); float rim=pow(1.-max(dot(N,VD),0.),2.6)*max(dot(N,rimD)*.7+.3,0.);
 vec3 C=A*(keyC*k*k*1.25+ambC)+rimC*rim; C=mix(C,fogC,1.-exp(-vd*fogK)); C*=dark; o=vec4(C*fade,vd);} """
# soft sprites (flames, glows, snow, smoke)
SPV = """#version 330
in vec2 q; in vec4 a; in vec4 b; in vec2 k; uniform mat4 VP,V; uniform float asp; out vec2 u; out vec4 c; flat out vec2 kk; out float vd;
void main(){ vec4 v=V*vec4(a.xyz,1); vec3 r=vec3(V[0][0],V[1][0],V[2][0]), up=k.x>1.5&&k.x<2.5?vec3(0,1,0):vec3(V[0][1],V[1][1],V[2][1]);
 float sx=a.w*(k.x>1.5&&k.x<2.5?.42:1.); vec3 w=a.xyz+r*q.x*sx+up*q.y*a.w; u=q; c=b; kk=k; vd=-v.z; gl_Position=VP*vec4(w,1);} """
SPF = """#version 330
in vec2 u; in vec4 c; flat in vec2 kk; in float vd; out vec4 o; uniform float T; uniform float spFog; """ + COMMON + """
void main(){ float r=length(u); float a; vec3 C=c.rgb;
 if(kk.x<.5) a=pow(max(1.-r,0.),2.2);                                   // glow
 else if(kk.x<1.5) a=smoothstep(1.,.35,r);                               // disc
 else if(kk.x<2.5){ vec2 q=u; float y=q.y*.5+.5; q.x+=.22*(vn(vec2(y*2.2-T*2.6,kk.y*13.))-.5)*y*2.4+.10*sin(T*2.1+kk.y*30.)*y; float w=.62*pow(max(1.-y,0.),.62)*smoothstep(-.02,.22,y); float d=abs(q.x)/max(w,.001); a=smoothstep(1.,.25,d)*smoothstep(0.,.06,y);
   float core=smoothstep(.95,.1,d)*smoothstep(.95,.2,y); C=mix(c.rgb*vec3(1.,.42,.10),c.rgb*vec3(1.,.86,.52),core); C=mix(C,c.rgb*vec3(.32,.42,.95),smoothstep(.17,.03,y)*.55); }
 else { float n=fbm(u*1.7+kk.y*17.+vec2(0.,-T*.12)); a=smoothstep(1.,.05,r+.75*(n-.5))*.9; }                      // smoke
 a*=c.a*exp(-vd*spFog); o=vec4(C*a,kk.x<1.||(kk.x>1.5&&kk.x<2.5)?0.:a);} """
POSTV = "#version 330\nin vec2 p; out vec2 u; void main(){u=p*.5+.5; gl_Position=vec4(p,0,1);}"
DOWN = """#version 330
in vec2 u; out vec4 o; uniform sampler2D s; uniform float thr; void main(){ vec2 e=1./vec2(textureSize(s,0)); vec3 c=vec3(0);
 c+=min(texture(s,u+e*vec2(-1,-1)).rgb,20.);c+=min(texture(s,u+e*vec2(1,-1)).rgb,20.);c+=min(texture(s,u+e*vec2(-1,1)).rgb,20.);c+=min(texture(s,u+e*vec2(1,1)).rgb,20.); c*=.25; float l=max(c.r,max(c.g,c.b)); c*=thr>0.?smoothstep(thr*.6,thr*1.6,l):1.; o=vec4(c,1);} """
BLUR = """#version 330
in vec2 u; out vec4 o; uniform sampler2D s; uniform vec2 d; void main(){ vec3 c=texture(s,u).rgb*.227; vec2 e=d/vec2(textureSize(s,0));
 c+=(texture(s,u+e*1.385).rgb+texture(s,u-e*1.385).rgb)*.316; c+=(texture(s,u+e*3.231).rgb+texture(s,u-e*3.231).rgb)*.0703; o=vec4(c,1);} """
POST = """#version 330
in vec2 u; out vec4 o; uniform sampler2D s,b0,b1,b2,b3; uniform float foc,apt,maxc,bloom,expo,vig,grain,seed,sat,con,tilt,fadeb; uniform vec3 lift,gain; uniform vec2 res;
""" + COMMON + """
float coc(float d){ if(tilt>0.) return min(abs(u.y-foc)*abs(u.y-foc)*tilt*maxc*6.,maxc); return min(abs(d-foc)/max(d,.01)*apt,maxc); }
vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec4 c=texture(s,u); vec3 C=min(c.rgb,30.);
 if(maxc>0.){ float r=coc(c.a); { vec3 A=C; float w=1.; float a=h21(gl_FragCoord.xy)*6.28; float R=max(r,maxc*.5);
   for(int i=1;i<=22;i++){ float k=sqrt(float(i)/22.)*R; a+=2.39996; vec2 q=u+vec2(cos(a),sin(a))*k/res; vec4 t=texture(s,q); float cr=coc(t.a); float m=smoothstep(k-1.,k+1.,t.a<c.a-.02*c.a?cr:min(cr,r+.0)); if(tilt>0.) m=smoothstep(k-1.,k+1.,r); A+=min(t.rgb,30.)*m; w+=m; } C=A/w; } }
 vec3 bl=texture(b0,u).rgb*.38+texture(b1,u).rgb*.30+texture(b2,u).rgb*.20+texture(b3,u).rgb*.12; C+=bl*bloom;
 C*=expo; vec2 q=u-.5; q.x*=1.25; C*=1.-vig*smoothstep(.18,.85,length(q)); C=aces(C); C=pow(C,vec3(1./2.2));
 C=(C-.5)*con+.5; float l=dot(C,vec3(.3,.59,.11)); C=mix(vec3(l),C,sat); C=C*gain+lift*(1.-C); C+=(h21(gl_FragCoord.xy+seed*vec2(17.3,9.1))-.5)*grain*(1.2-l); o=vec4(clamp(C,0.,1.)*fadeb,1);} """

DEF = dict(sunD=(.45, .55, .35), sunC=(2.6, 2.1, 1.6), skyC=(.42, .52, .72), gndC=(.26, .22, .18), fogC=(.62, .66, .72), fogS=(1., .82, .6), skyT=(.22, .38, .66),
           fogK=.00012, fogH=.004, night=0., snow=0., T=0., winFrac=.5, warmC=(1., .52, .20), waveT=0., waveW=1.2, waveOn=0., lightK=0., detail=160., hiOn=0., hiBox=(0, 0, 1, 1), ghost=0.,
           stars=0., cloud=0., moon=0., moonD=(0, .5, -1), foc=100., apt=0., maxc=0., bloom=.5, expo=1., vig=.55, grain=.035, sat=1.05, con=1.04, tilt=0., lift=(0, 0, 0), gain=(1, 1, 1), fadeb=1., bloomThr=1.0,
           festR=0., expl=0., shR=0., shC=(0, 0, 0), shKey=None, spFog=0.)

class Mesh:
    def __init__(s, e, v, n, c, inst=None, chunks=None):
        s.e = e; v = np.asarray(v, 'f4').reshape(-1, 3); n = np.asarray(n, 'f4').reshape(-1, 3); c = np.asarray(c, 'f4').reshape(-1, 4)
        s.nv = len(v); s.vb = e.ctx.buffer(np.hstack([v, n, c]).astype('f4').tobytes())
        s.set_inst(np.array([[0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0]], 'f4') if inst is None else inst, chunks)
    def set_inst(s, inst, chunks=None):
        inst = np.asarray(inst, 'f4').reshape(-1, 12); s.ni = len(inst); s.inst = inst; s.chunks = chunks
        s.ib = s.e.ctx.buffer(inst.tobytes()) if s.ni else None
        if s.ni:
            s.va = s.e.ctx.vertex_array(s.e.main, [(s.vb, '3f 3f 4f', 'p', 'n', 'c'), (s.ib, '4f 4f 4f/i', 'i0', 'i1', 'i2')])
            s.vs = s.e.ctx.vertex_array(s.e.shp, [(s.vb, '3f 28x', 'p'), (s.ib, '4f 4f 16x/i', 'i0', 'i1')])

class Fig:
    """A museum cut-out inflated to a relief mesh so it can be lit and turned slightly."""
    def __init__(s, e, path, height, gray=0., flip=False, thick=.32, nx=72):
        import cv2
        from PIL import Image
        im = Image.open(path).convert("RGBA"); im = im.transpose(0) if flip else im; a = np.array(im); h, w = a.shape[:2]
        al = (a[..., 3] > 110).astype(np.uint8); d = cv2.distanceTransform(cv2.copyMakeBorder(al, 2, 2, 2, 2, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[2:-2, 2:-2]
        lum = cv2.GaussianBlur(cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, (0, 0), w / 90); base = cv2.GaussianBlur(lum, (0, 0), w / 14)
        z = np.sqrt(np.clip(1 - (1 - np.clip(d / (w * .17), 0, 1)) ** 2, 0, 1)); z = cv2.GaussianBlur(z.astype(np.float32), (0, 0), w / 60) + (lum - base) * .35
        s.w = height * w / h; s.h = height; ny = int(nx * h / w); ny = min(ny, 200)
        gx, gy = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); zz = cv2.remap(z, (gx * (w - 1)).astype('f4'), (gy * (h - 1)).astype('f4'), 1)
        dep = zz * s.w * thick; X = (gx - .5) * s.w; Y = (1 - gy) * height; dzdx = np.gradient(dep, axis=1) / (s.w / (nx - 1)); dzdy = np.gradient(dep, axis=0) / (-height / (ny - 1))
        N = np.stack([-dzdx, -dzdy, np.ones_like(dep)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        V = np.concatenate([np.stack([X, Y, dep], -1), N, np.stack([gx, gy], -1)], -1).astype('f4').reshape(-1, 8)
        i = np.arange(ny * nx).reshape(ny, nx); q = np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:], i[:-1, 1:], i[1:, :-1], i[1:, 1:]], -1).reshape(-1).astype('i4')
        rgb = a.copy(); m = al == 0; rgb[m, :3] = cv2.inpaint(cv2.resize(a[..., :3], None, fx=.25, fy=.25), cv2.resize(m.astype(np.uint8), None, fx=.25, fy=.25, interpolation=0), 3, cv2.INPAINT_TELEA).repeat(4, 0).repeat(4, 1)[:h, :w][m[:, :]] if h % 4 == 0 and w % 4 == 0 else np.array([120, 105, 85], np.uint8)
        s.tx = e.ctx.texture((w, h), 4, rgb.tobytes()); s.tx.build_mipmaps(); s.tx.anisotropy = 4.; s.gray = gray
        s.va = e.ctx.vertex_array(e.figp, [(e.ctx.buffer(V.tobytes()), '3f 3f 2f', 'p', 'n', 't')], e.ctx.buffer(q.tobytes()))

class Eng:
    def __init__(s, w=W, h=H, samples=4):
        s.w, s.h = w, h; c = s.ctx = moderngl.create_standalone_context(backend="egl"); f = c.simple_framebuffer
        s.main = c.program(vertex_shader=VS, fragment_shader=FS); s.shp = c.program(vertex_shader=SHV, fragment_shader="#version 330\nvoid main(){}")
        s.sky = c.program(vertex_shader=SKYV, fragment_shader=SKYF); s.figp = c.program(vertex_shader=FGV, fragment_shader=FGF); s.spp = c.program(vertex_shader=SPV, fragment_shader=SPF)
        s.down = c.program(vertex_shader=POSTV, fragment_shader=DOWN); s.blur = c.program(vertex_shader=POSTV, fragment_shader=BLUR); s.post = c.program(vertex_shader=POSTV, fragment_shader=POST)
        s.fq = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes())
        Q = lambda p: c.vertex_array(p, [(s.fq, '2f', 'p')]); s.qs, s.qd, s.qb, s.qp = Q(s.sky), Q(s.down), Q(s.blur), Q(s.post)
        s.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=samples, dtype='f2')], c.depth_renderbuffer((w, h), samples=samples))
        s.ct = c.texture((w, h), 4, dtype='f2'); s.ct.filter = (moderngl.LINEAR, moderngl.LINEAR); s.ct.repeat_x = s.ct.repeat_y = False; s.rs = c.framebuffer([s.ct])
        s.bl = []
        for k in (2, 4, 8, 16):
            z = (w // k, h // k); a, b = (c.texture(z, 4, dtype='f2') for _ in range(2));
            for t in (a, b): t.repeat_x = t.repeat_y = False
            s.bl.append((a, c.framebuffer([a]), b, c.framebuffer([b])))
        s.ot = c.texture((w, h), 4); s.of = c.framebuffer([s.ot])
        s.SH = 4096; s.sd = c.depth_texture((s.SH, s.SH)); s.sd.compare_func = '<='; s.sd.filter = (moderngl.LINEAR, moderngl.LINEAR); s.sf = c.framebuffer(depth_attachment=s.sd); s.shkey = None
        s.blank = c.texture((1, 1), 4, bytes(4)); s.maps = {}
        s.spq = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes())
    def tex(s, arr):  # float map -> texture
        a = np.asarray(arr, 'f4'); a = a[..., None] if a.ndim == 2 else a
        if a.shape[2] < 4: a = np.concatenate([a, np.zeros(a.shape[:2] + (4 - a.shape[2],), 'f4')], 2)
        t = s.ctx.texture((a.shape[1], a.shape[0]), 4, a.astype('f2').tobytes(), dtype='f2'); t.filter = (moderngl.LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False; return t
    @staticmethod
    def setu(p, d):
        for k, v in d.items():
            if k in p and k not in ('PL','PC'):
                p[k].value = tuple(float(x) for x in v) if np.ndim(v) else float(v)
    def cull(s, m, VP):
        if m.chunks is None: return [(0, m.ni)]
        out = []
        for a, n, c, r in m.chunks:
            q = VP @ np.array([c[0], c[1], c[2], 1.]);
            if q[3] < -r: continue
            R = r * s.fscale
            if abs(q[0]) > q[3] + R or abs(q[1]) > q[3] + R: continue
            if out and out[-1][0] + out[-1][1] == a: out[-1] = (out[-1][0], out[-1][1] + n)
            else: out.append((a, n))
        return out
    def render(s, meshes, eye, at, fov=40, near=1., far=30000., figs=(), sprites=None, lmap=None, wmap=None, lbox=(0, 0, 1, 1), up=(0, 1, 0), sky=True, bg=None, **k):
        u = dict(DEF); u.update(k); c = s.ctx; u['sunD'] = tuple(norm(u['sunD'])); u['moonD'] = tuple(norm(u['moonD'])); eye = np.asarray(eye, float)
        V = look(eye, at, up); P = persp(fov, s.w / s.h, near, far); VP = P @ V; s.VP = VP; s.V = V; s.fscale = 1.5 / math.tan(math.radians(fov) / 2)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); c.disable(moderngl.CULL_FACE)
        LVP = np.eye(4); usesh = u['shR'] > 0
        if usesh:
            C = np.asarray(u['shC'], float); d = np.array(u['sunD']); r = u['shR']; LV = look(C + d * r * 3, C, (0, 1, 0) if abs(d[1]) < .99 else (0, 0, 1)); LVP = ortho(r, r * .5, r * 6) @ LV
            key = (u['shKey'], tuple(np.round(d, 4)), tuple(np.round(C, 2)), r)
            if u['shKey'] is None or key != s.shkey:
                s.sf.use(); s.sf.clear(depth=1.); s.shp['VP'].write(B(LVP)); s.fscale, kf = 1., s.fscale
                for m in meshes:
                    if m.ni and not getattr(m, 'nosh', False):
                        for a, n in s.cull_o(m, LVP, r): s.vsr(m, a, n)
                s.fscale = kf; s.shkey = key
        s.ms.use(); s.ms.clear(*(bg if bg else u['fogC']), 1e6, depth=1.)
        if sky:
            c.disable(moderngl.DEPTH_TEST); s.sky['iVP'].write(B(np.linalg.inv(VP))); s.setu(s.sky, {**u, 'eye': eye}); s.qs.render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST)
        p = s.main; p['VP'].write(B(VP)); p['V'].write(B(V)); p['LVP'].write(B(LVP)); s.setu(p, {**u, 'eye': eye, 'useShadow': float(usesh), 'shadowTexel': 2 * u['shR'] / s.SH, 'lmap': lbox})
        s.sd.use(0); (lmap or s.blank).use(1); (wmap or s.blank).use(2); pl=(list(u.get('PL',[]))+[((0,0,0,0),(0,0,0))]*4)[:4]; p['PL'].value=[tuple(map(float,x[0])) for x in pl]; p['PC'].value=[tuple(map(float,x[1])) for x in pl]; p['sh'].value = 0; p['lm'].value = 1; p['wm'].value = 2
        for m in meshes:
            if m.ni:
                for a, n in s.cull(m, VP): s.var(m, a, n)
        fp = s.figp; fp['VP'].write(B(VP)); fp['V'].write(B(V))
        for f in figs:
            g, pos = f[0], f[1]; o = f[2] if len(f) > 2 else {}; ry = o.get('ry', 0.) + (math.atan2(eye[0] - pos[0], eye[2] - pos[2]) if o.get('face', True) else 0.); M = np.eye(4); M[0, 0] = math.cos(ry); M[0, 2] = math.sin(ry); M[2, 0] = -math.sin(ry); M[2, 2] = math.cos(ry);
            rz = o.get('rz', 0.); Z = np.eye(4); Z[0, 0] = Z[1, 1] = math.cos(rz); Z[0, 1] = -math.sin(rz); Z[1, 0] = math.sin(rz); M = M @ Z @ np.diag([o.get('sc', 1.)] * 3 + [1.]); M[:3, 3] = pos; fp['M'].write(B(M))
            s.setu(fp, dict(keyD=norm(o.get('keyD', (-.5, .5, .7))), keyC=o.get('keyC', (1.15, 1.0, .82)), rimD=norm(o.get('rimD', (.9, .3, -.4))), rimC=o.get('rimC', (.2, .25, .35)), ambC=o.get('ambC', (.16, .17, .2)), tint=o.get('tint', (1, 1, 1)), fogC=u['fogC'], eye=eye,
                   gray=o.get('gray', g.gray), fogK=o.get('fogK', u['fogK']), fade=o.get('fade', 1.), dark=o.get('dark', 1.), tA=o.get('tA', (.020, .013, .010)), tB=o.get('tB', (.20, .125, .08)), tC=o.get('tC', (.78, .62, .45))))
            g.tx.use(3); fp['tx'].value = 3; g.va.render(moderngl.TRIANGLES)
        if sprites is not None and len(sprites):
            S = np.asarray(sprites, 'f4').reshape(-1, 10); z = -(V[2, :3] @ S[:, :3].T + V[2, 3]); S = S[z > near]; z = z[z > near]; S = S[np.argsort(-z)]
            if len(S):
                b = c.buffer(S.tobytes()); va = c.vertex_array(s.spp, [(s.spq, '2f', 'q'), (b, '4f 4f 2f/i', 'a', 'b', 'k')]); s.spp['VP'].write(B(VP)); s.spp['V'].write(B(V)); s.setu(s.spp, dict(T=u['T'], spFog=u['spFog']))
                c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE); s.ms.depth_mask = False; va.render(moderngl.TRIANGLE_STRIP, instances=len(S)); s.ms.depth_mask = True; c.disable(moderngl.BLEND); va.release(); b.release()
        c.copy_framebuffer(s.rs, s.ms); c.disable(moderngl.DEPTH_TEST)
        src = s.ct
        for i, (a, fa, b, fb) in enumerate(s.bl):
            fa.use(); src.use(0); s.down['s'].value = 0; s.down['thr'].value = u['bloomThr'] if i == 0 else 0.; s.qd.render(moderngl.TRIANGLE_STRIP)
            for _ in range(2 if i > 1 else 1):
                fb.use(); a.use(0); s.blur['s'].value = 0; s.blur['d'].value = (1.2, 0.); s.qb.render(moderngl.TRIANGLE_STRIP); fa.use(); b.use(0); s.blur['d'].value = (0., 1.2); s.qb.render(moderngl.TRIANGLE_STRIP)
            src = a
        s.of.use(); s.ct.use(0); p = s.post; p['s'].value = 0
        for i in range(4): s.bl[i][0].use(i + 1); p[f'b{i}'].value = i + 1
        s.setu(p, {**u, 'res': (s.w, s.h), 'seed': (u['T'] * 24.) % 97}); s.qp.render(moderngl.TRIANGLE_STRIP)
        return np.frombuffer(s.of.read(components=4), np.uint8).reshape(s.h, s.w, 4)[::-1].copy()
    def var(s, m, a, n): m.va.render(moderngl.TRIANGLES, instances=n) if a == 0 and n == m.ni else s._sub(m, a, n, 0)
    def vsr(s, m, a, n): m.vs.render(moderngl.TRIANGLES, instances=n) if a == 0 and n == m.ni else s._sub(m, a, n, 1)
    def _sub(s, m, a, n, w):
        k = (a, n, w); d = m.__dict__.setdefault('_c', {})
        if k not in d:
            if len(d) > 400:
                for x in d.values(): x.release()
                d.clear()
            # instance offset through a sliced buffer binding
            o = a * 48; b = s.ctx.buffer(m.inst[a:a + n].tobytes())
            d[k] = s.ctx.vertex_array(s.main, [(m.vb, '3f 3f 4f', 'p', 'n', 'c'), (b, '4f 4f 4f/i', 'i0', 'i1', 'i2')]) if w == 0 else s.ctx.vertex_array(s.shp, [(m.vb, '3f 28x', 'p'), (b, '4f 4f 16x/i', 'i0', 'i1')])
        d[k].render(moderngl.TRIANGLES, instances=n)
    def cull_o(s, m, LVP, r):
        if m.chunks is None: return [(0, m.ni)]
        out = []
        for a, n, c, cr in m.chunks:
            q = LVP @ np.array([c[0], c[1], c[2], 1.]);
            if abs(q[0]) > 1 + cr / r or abs(q[1]) > 1 + cr / r: continue
            if out and out[-1][0] + out[-1][1] == a: out[-1] = (out[-1][0], out[-1][1] + n)
            else: out.append((a, n))
        return out
    def proj(s, p):
        q = s.VP @ np.append(np.asarray(p, float), 1.); return ((q[0] / q[3] * .5 + .5) * W, (.5 - q[1] / q[3] * .5) * H, q[3]) if q[3] > 0 else (-9999, -9999, -1)

# ---------------------------------------------------------------- mesh builders
class Bld:
    def __init__(s): s.v, s.n, s.c = [], [], []
    def tri(s, a, b, c, col, m):
        a, b, c = (np.asarray(x, float) for x in (a, b, c)); n = np.cross(b - a, c - a); l = np.linalg.norm(n); n = n / l if l > 0 else np.array([0, 1, 0]); s.v += [a, b, c]; s.n += [n] * 3; s.c += [(*col, m / 255)] * 3
    def quad(s, a, b, c, d, col, m=0): s.tri(a, b, c, col, m); s.tri(a, c, d, col, m)
    def box(s, x0, x1, y0, y1, z0, z1, col, m=0, bottom=False, top=True):
        p = lambda x, y, z: (x, y, z)
        s.quad(p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1), col, m); s.quad(p(x1, y0, z0), p(x0, y0, z0), p(x0, y1, z0), p(x1, y1, z0), col, m)
        s.quad(p(x1, y0, z1), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), col, m); s.quad(p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0), col, m)
        if top: s.quad(p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0), col, m)
        if bottom: s.quad(p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1), col, m)
    def cyl(s, x, z, y0, y1, r0, r1, col, m=0, n=10, cap=True):
        a = np.linspace(0, 2 * np.pi, n + 1)
        for i in range(n):
            c0, s0, c1, s1 = np.cos(a[i]), np.sin(a[i]), np.cos(a[i + 1]), np.sin(a[i + 1])
            s.quad((x + r0 * c1, y0, z + r0 * s1), (x + r0 * c0, y0, z + r0 * s0), (x + r1 * c0, y1, z + r1 * s0), (x + r1 * c1, y1, z + r1 * s1), col, m)
            if cap: s.tri((x, y1, z), (x + r1 * c1, y1, z + r1 * s1), (x + r1 * c0, y1, z + r1 * s0), col, m)
    def add(s, o, dx=0, dy=0, dz=0, ry=0., sc=1.):
        k, q = math.cos(ry), math.sin(ry); Rm = np.array([[k, 0, q], [0, 1, 0], [-q, 0, k]])
        s.v += list((np.array(o.v) * sc) @ Rm.T + [dx, dy, dz]); s.n += list(np.array(o.n) @ Rm.T); s.c += o.c; return s
    def mesh(s, e, inst=None, chunks=None): return Mesh(e, s.v, s.n, s.c, inst, chunks)

TILE = (.115, .125, .135); TILE2 = (.16, .17, .18); WOOD = (.30, .085, .045); WOODD = (.16, .085, .05); PLAS = (.70, .62, .50); EARTH = (.43, .29, .175); STONE = (.42, .40, .37); GROUND = (.33, .25, .165); PAPER = (.75, .62, .42)

def simple_house(roof=TILE):  # unit footprint 1x1, wall height .5 (scaled by instance)
    b = Bld(); b.box(-.42, .42, 0, .5, -.40, .40, PLAS, 0, top=False); b.quad((-.30, .1, .405), (.30, .1, .405), (.30, .42, .405), (-.30, .42, .405), PAPER, 5)
    y0, y1, e = .46, 1., .5
    for sg in (1, -1):
        A, Bq, C, D = (-.5, y0, sg * e), (.5, y0, sg * e), (.5, .68, sg * e * .52), (-.5, .68, sg * e * .52); E_, F = (.5, y1, 0), (-.5, y1, 0)
        if sg > 0: b.quad(A, Bq, C, D, roof, 1); b.quad(D, C, E_, F, roof, 1)
        else: b.quad(Bq, A, D, C, roof, 1); b.quad(C, D, F, E_, roof, 1)
    for x in (-.42, .42):
        q = [(x, .5, .40), (x, .5, -.40), (x, .95, 0)]; b.tri(*(q if x > 0 else q[::-1]), PLAS, 0)
    return b

def hall(w=16, d=9, h=4.2, bays=5, rise=3.6, over=1.9, base=.7, hip=True, tiles=True, lit=True, seg=7, roofcol=TILE, open_mid=0, plat=True):
    """Detailed Tang-style hall: stone platform, red columns, plaster, lattice windows, curved tiled roof."""
    b = Bld()
    if plat: b.box(-w / 2 - 1.3, w / 2 + 1.3, 0, base, -d / 2 - 1.3, d / 2 + 1.3, STONE, 9)
    xs = np.linspace(-w / 2, w / 2, bays + 1); y0 = base
    for x in xs:
        for z in (-d / 2, d / 2): b.cyl(x, z, y0, y0 + h, .27, .24, WOOD, 3, 8, False)
    for z, sg in ((d / 2, 1), (-d / 2, -1)):
        for i in range(bays):
            a, c = xs[i] + .25, xs[i + 1] - .25; mid = abs(i - (bays - 1) / 2) < open_mid
            if mid: continue
            zz = z - sg * .1
            def F(x0, x1, ya, yb, col, m, off=0.):
                q = [(x0, ya, zz + sg * off), (x1, ya, zz + sg * off), (x1, yb, zz + sg * off), (x0, yb, zz + sg * off)]; b.quad(*(q if sg > 0 else [q[1], q[0], q[3], q[2]]), col, m)
            F(a, c, y0, y0 + h, PLAS, 0); F(a + .25, c - .25, y0 + 1.0, y0 + h - .75, PAPER, 5 if lit else 0, .03)
            for xx in (a + .2, c - .2): b.box(xx - .06, xx + .06, y0 + .9, y0 + h - .65, zz - .08, zz + .08, WOOD, 3)
            for yy in (y0 + .95, y0 + h - .7): b.box(a + .14, c - .14, yy - .06, yy + .06, zz - .08, zz + .08, WOOD, 3)
    for x, sg in ((-w / 2, -1), (w / 2, 1)):
        q = [(x, y0, d / 2), (x, y0, -d / 2), (x, y0 + h, -d / 2), (x, y0 + h, d / 2)]; b.quad(*(q if sg > 0 else q[::-1]), PLAS, 0)
    for z in (-d / 2, d / 2): b.box(-w / 2 - .5, w / 2 + .5, y0 + h - .32, y0 + h + .05, z - .2, z + .2, WOOD, 3, True)
    for x in (-w / 2, w / 2): b.box(x - .2, x + .2, y0 + h - .32, y0 + h + .05, -d / 2 - .5, d / 2 + .5, WOOD, 3, True)
    for x in xs:  # simplified bracket sets
        for z, sg in ((d / 2, 1), (-d / 2, -1)):
            b.box(x - .55, x + .55, y0 + h + .05, y0 + h + .32, z - .16, z + .16, WOOD, 3, True); za, zb = sorted((z, z + sg * 1.15)); b.box(x - .13, x + .13, y0 + h + .32, y0 + h + .55, za, zb, WOOD, 3, True)
    ye = y0 + h + .55; EX, EZ = w / 2 + over, d / 2 + over; rx = (w / 2 - d * .12) if hip else EX - .2
    prof = lambda t: rise * (t ** 1.55)          # concave sweep, eave t=0 -> ridge t=1
    lift = lambda s: .55 * abs(s) ** 5           # corners kick up
    def P(face, s_, t):
        if face in 'NS':
            z = EZ * (1 - t); hx = EX + (rx - EX) * t if hip else EX; y = ye + prof(t) + lift(s_) * (1 - t) ** 2; return np.array([s_ * hx, y, z if face == 'S' else -z])
        x = EX + (rx - EX) * t; y = ye + prof(t) + lift(s_) * (1 - t) ** 2; return np.array([x if face == 'E' else -x, y, s_ * EZ * (1 - t)])
    for face in ('NSEW' if hip else 'NS'):
        L = 2 * (EX if face in 'NS' else EZ); n = int(L / .42) if tiles else 10; sg = 1 if face in 'SW' else -1
        S = np.linspace(-1, 1, n + 1)
        for i in range(n):
            for j in range(seg):
                t0, t1 = j / seg, (j + 1) / seg; a, b_, c, d_ = P(face, S[i], t0), P(face, S[i + 1], t0), P(face, S[i + 1], t1), P(face, S[i], t1)
                if face in 'SW' and face == 'W': a, b_, c, d_ = a, b_, c, d_
                q = (a, b_, c, d_) if face in 'SW' and face == 'S' else (b_, a, d_, c) if face == 'N' else (b_, a, d_, c) if face == 'E' else (a, b_, c, d_)
                b.quad(*q, TILE2 if tiles else roofcol, 0 if tiles else 1)
                if tiles and np.linalg.norm(c - b_) > .05:  # raised rib
                    m0, m1 = (a + b_) / 2, (c + d_) / 2; hw0, hw1 = (b_ - a) * .24, (c - d_) * .24; up = np.array([0, .13, 0]);
                    for l0, r0, l1, r1 in ((m0 - hw0, m0 + up, m1 - hw1, m1 + up), (m0 + up, m0 + hw0, m1 + up, m1 + hw1)): b.quad(l0, r0, r1, l1, roofcol, 9)
            if tiles: a, b_ = P(face, S[i], 0), P(face, S[i + 1], 0); dn = np.array([0, -.2, 0]); b.quad(a + dn, b_ + dn, b_, a, roofcol, 9)
    ry = ye + rise
    b.box(-rx - .2, rx + .2, ry - .1, ry + .42, -.22, .22, TILE, 9)
    for sg in (-1, 1): b.box(sg * rx - .22, sg * rx + .22, ry + .3, ry + 1.15, -.2, .2, TILE, 9)
    # soffit
    b.quad((-EX, ye - .02, -EZ), (EX, ye - .02, -EZ), (EX, ye - .02, EZ), (-EX, ye - .02, EZ), WOODD, 3)
    if not hip:
        for x in (-w / 2, w / 2): b.tri((x, ye, d / 2), (x, ye, -d / 2), (x, ye + rise * .92, 0), PLAS, 0)
    return b

def tree(kind=0):
    b = Bld(); rng = np.random.default_rng(3 + kind)
    if kind == 0:  # round street tree (pagoda tree / elm)
        b.cyl(0, 0, 0, .45, .035, .025, (.18, .12, .08), 9, 5, False)
        for x, y, z, r in ((0, .66, 0, .30), (.15, .52, .06, .20), (-.13, .53, -.08, .21)): blob(b, x, y, z, r, (.155, .205, .085), 7, 5, 4, rng)
    else:  # conifer: ragged drooping whorls
        b.cyl(0, 0, 0, .9, .022, .004, (.15, .10, .07), 9, 5, False); L = 9
        for k in range(L):
            y = .13 + .80 * (k / (L - 1)) ** .92; r = .235 * (1 - k / L) ** .85 + .012; m = 9 if k < 6 else 6; o = rng.random() * 6; g = .75 + .5 * rng.random()
            for i in range(m):
                a0, a1 = o + 6.2832 * i / m, o + 6.2832 * (i + 1) / m; am = (a0 + a1) / 2; rr = r * rng.uniform(.72, 1.18); dy = rng.uniform(.03, .07) + r * .25; c = tuple(np.array((.045, .075, .05)) * g * rng.uniform(.8, 1.25))
                top = (0, y + .11, 0); tip = (rr * math.cos(am), y - dy, rr * math.sin(am)); p0 = (rr * .55 * math.cos(a0), y - dy * .1, rr * .55 * math.sin(a0)); p1 = (rr * .55 * math.cos(a1), y - dy * .1, rr * .55 * math.sin(a1))
                b.tri(top, tip, p0, c, 7); b.tri(top, p1, tip, c, 7)
    return b
def blob(b, x, y, z, r, col, m, nu=8, nv=6, rng=None, j=.16):
    q = np.zeros((nv + 1, nu + 1, 3))
    for i in range(nv + 1):
        for k in range(nu + 1):
            t = np.pi * i / nv; a = 2 * np.pi * (k % nu) / nu; rr = r * (1 + (rng.uniform(-j, j) if rng is not None and 0 < i < nv and k < nu else 0)); q[i, k] = (x + rr * math.sin(t) * math.cos(a), y + rr * math.cos(t), z + rr * math.sin(t) * math.sin(a))
        q[i, nu] = q[i, 0]
    for i in range(nv):
        for k in range(nu):
            b.quad(q[i, k], q[i, k + 1], q[i + 1, k + 1], q[i + 1, k], col, m)
            if rng is None: c0 = np.array([x, y, z]); b.n[-6:] = [(np.asarray(v) - c0) / r for v in b.v[-6:]]
def inst(x, y, z, ry=0, sx=1, sy=1, sz=1, seed=0, tint=(1, 1, 1), sp=0): return (x, y, z, ry, sx, sy, sz, seed, *tint, sp)
