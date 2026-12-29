"""Score, sound design and mix. python audio.py 1|2|3 -> audio/mix{n}.wav"""
import numpy as np, sys, os, math, re, subprocess, glob, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
from kit import TL, R
from cues import hits1
SR=48000; n=int(sys.argv[1]); T=TL(f"f{n}"); DUR=T.end; N=int(DUR*SR)+SR; rng=np.random.default_rng(100+n); Q=np.load(f"{R}/audio/cues.npz"); b=T.t0; w=T.w; e_=T.e; t1=T.t1
PK=f"{R}/assets/samples/pk/node_modules/"; NN={k:i for i,k in enumerate(["C","Cs","D","Ds","E","F","Fs","G","Gs","A","As","B"])}
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),"low",output="sos"),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),"high",output="sos"),x,axis=0)
def bp(x,a,c,o=2): return sosfilt(butter(o,[a/(SR/2),c/(SR/2)],"band",output="sos"),x,axis=0)
_L={}; _N={}
def load(p):
    if p not in _L:
        r=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout; x=np.frombuffer(r,np.float32).copy(); i=np.argmax(np.abs(x)>.02*np.abs(x).max()); _L[p]=x[max(0,i-200):]/(np.abs(x).max()+1e-9)
    return _L[p]
BANK={}
for ins in ("cello","harp","flute","piano","violin","contrabass"):
    B={}
    for p in glob.glob(PK+f"tonejs-instrument-{ins}-mp3/**/*.mp3",recursive=True):
        m=re.fullmatch(r"([A-G]s?)(\d)",os.path.basename(p)[:-4])
        if m: B[NN[m[1]]+12*(int(m[2])+1)]=p
    BANK[ins]=B
def note(ins,m,dur,rel=.4,att=.0):
    k=(ins,m,round(dur,2),rel,att)
    if k in _N: return _N[k]
    B=BANK[ins]; s=min(B,key=lambda q:abs(q-m)); x=load(B[s]); r=2**((m-s)/12); L=int((dur+rel)*SR)
    if ins in("cello","violin","flute","contrabass"):  # sustain by crossfade-looping the steady part
        a,c=int(.35*len(x)) if len(x)<2*SR else int(.6*SR),int(.8*len(x)); need=int(L*r)+10
        while len(x)<need:
            seg=load(B[s])[a:c]; xf=min(int(.18*SR),len(seg)//3); x=np.concatenate([x[:c] if len(x)>=c and x is load(B[s]) else x,]); f=np.linspace(0,1,xf); y=x.copy(); y[-xf:]=y[-xf:]*np.sqrt(1-f)+seg[:xf]*np.sqrt(f); x=np.concatenate([y,seg[xf:]])
    y=np.interp(np.arange(min(L,int((len(x)-2)/r)))*r,np.arange(len(x)),x).astype(np.float32); env=np.ones(len(y),np.float32); ra=int(att*SR)
    if ra: env[:ra]=np.linspace(0,1,ra)**1.5
    rl=min(int(rel*SR),len(y)); env[-rl:]*=np.linspace(1,0,rl)**1.6; _N[k]=y*env; return _N[k]
def pluck(m,dur=2.6,br=.5,bend=.0): # Karplus-Strong silk string (guqin/zheng colour)
    f=440*2**((m-69)/12); P=SR/f; Pn=int(P); r=np.random.default_rng(m); z=r.uniform(-1,1,Pn); z=lp(z,1500+6000*br,1); L=int(dur*SR); x=np.zeros(L); x[:Pn]=z; g=.5*.9975; y=lfilter([1.],np.r_[1.,np.zeros(Pn-1),-g,-g],x); y=y/np.abs(y).max()
    t=np.arange(L)/SR; v=1+bend*np.exp(-t*7)+.0016*np.sin(2*np.pi*5.2*t)*np.clip(t*2-.4,0,1); return (np.interp(np.cumsum(v),np.arange(L),y)*np.exp(-t*1.1)).astype(np.float32)
class Bus:
    def __init__(s): s.x=np.zeros((N,2),np.float32)
    def add(s,t,y,g=1.,pan=0.):
        i=int(t*SR); 
        if i>=N or len(y)==0: return
        if i<0: y=y[-i:]; i=0
        y=y[:N-i]; 
        if y.ndim==1: a=(pan+1)*math.pi/4; s.x[i:i+len(y),0]+=y*g*math.cos(a)*1.2; s.x[i:i+len(y),1]+=y*g*math.sin(a)*1.2
        else: s.x[i:i+len(y)]+=y*g
def ir(sec,bright=5000,pre=.015,seed=1):
    r=np.random.default_rng(seed); L=int(sec*SR); t=np.arange(L)/SR; x=r.normal(size=(L,2))*np.exp(-6.9*t/sec)[:,None]; x=lp(x,bright,1); x=hp(x,160,1); x=np.vstack([np.zeros((int(pre*SR),2)),x]); return (x/np.sqrt((x**2).sum(0))).astype(np.float32)
def rev(x,I): return np.stack([fftconvolve(x[:,c],I[:,c])[:len(x)] for c in (0,1)],1).astype(np.float32)
mus,dry,big=Bus(),Bus(),Bus()  # music, sfx, sfx->large reverb
# ---------------------------------------------------------------- instruments
def nz(d): return rng.normal(size=int(d*SR))
def envl(d,a,r,p=1.): L=int(d*SR); t=np.arange(L)/SR; return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)**p
def bigdrum(g=1.,f=54,d=2.6):
    t=np.arange(int(d*SR))/SR; ph=2*np.pi*np.cumsum(f*(1+.9*np.exp(-t*26)))/SR; y=np.sin(ph)*np.exp(-t*2.3)+.55*np.sin(ph*1.594+.4)*np.exp(-t*4.4)+.32*np.sin(ph*2.136)*np.exp(-t*6.)+.18*np.sin(ph*2.653)*np.exp(-t*8.5); k=nz(d)*np.exp(-t*70); y+=.55*lp(k,2600)+.30*bp(nz(d),90,420)*np.exp(-t*13)*2; return (np.tanh(y*1.3)*g*.8).astype(np.float32)
DR=[bigdrum(1.,f) for f in (54,53.2,54.7)]
def drum(t,g=1.,far=0.):
    y=DR[int(t*7)%3]
    if far>0: y=lp(y,1400*(1-far)+190,2)
    (dry if far<.5 else big).add(t,y,g*(1-.35*far),0); big.add(t,y,g*(.40+.5*far))
def whoosh(t,d=1.2,g=.3,up=True,f0=300,f1=3200): # centred so that its peak lands at t
    L=int(d*SR); x=nz(d); u=np.linspace(0,1,L); y=np.zeros(L); K=14
    for k in range(K): c=f0*(f1/f0)**((k+.5)/K if up else 1-(k+.5)/K); h=np.exp(-((u-(k+.5)/K)*K/1.1)**2); y+=bp(x,c*.7,min(c*1.4,20000),1)*h
    y*=np.sin(np.pi*u**1.6)**2; y/=np.abs(y).max()+1e-9; big.add(t-.62*d,y,g,0)
def tick(t,g=.12,f=2100,pan=0.): L=int(.05*SR); q=np.arange(L)/SR; dry.add(t,(np.sin(2*np.pi*f*q)*np.exp(-q*130)+.3*rng.normal(size=L)*np.exp(-q*600)).astype('f4'),g,pan)
def wood(t,g=.3,f=620,pan=0.): L=int(.16*SR); q=np.arange(L)/SR; y=np.sin(2*np.pi*f*q)*np.exp(-q*45)+.5*np.sin(2*np.pi*f*2.7*q)*np.exp(-q*80)+.4*bp(rng.normal(size=L),300,3000)*np.exp(-q*120); dry.add(t,y.astype('f4'),g,pan); big.add(t,y.astype('f4'),g*.25,pan)
def thud(t,g=.8,f=48,lpf=900): L=int(1.1*SR); q=np.arange(L)/SR; y=np.sin(2*np.pi*np.cumsum(f*(1+1.2*np.exp(-q*30)))/SR)*np.exp(-q*6)+.7*lp(rng.normal(size=L),lpf)*np.exp(-q*28)*2; y=np.tanh(y*1.4); dry.add(t,y.astype('f4'),g); big.add(t,y.astype('f4'),g*.35)
def bell(t,m=86,g=.08,pan=0.): L=int(2.4*SR); q=np.arange(L)/SR; f=440*2**((m-69)/12); y=sum(a*np.sin(2*np.pi*f*r*q)*np.exp(-q*d) for a,r,d in ((1,1,2.2),(.5,2.76,4),(.3,5.4,7),(.4,1.002,1.8))); big.add(t,y.astype('f4'),g,pan); dry.add(t,y.astype('f4'),g*.35,pan)
def puff(t,g=.12,pan=0.): L=int(.42*SR); q=np.arange(L)/SR; y=bp(rng.normal(size=L),350,2600,1)*np.clip(q/.03,0,1)*np.exp(-q*11); dry.add(t,y.astype('f4'),g,pan); big.add(t,y.astype('f4'),g*.4,pan)
def ignite(t,g=.12,pan=0.): L=int(.5*SR); q=np.arange(L)/SR; y=lp(rng.normal(size=L),1800)*np.sin(np.pi*np.clip(q/.5,0,1)**.45)**2; dry.add(t,y.astype('f4'),g,pan)
def bed(a,c,kind,g,fade=1.2):
    d=c-a+fade; L=int(d*SR); q=np.arange(L)/SR; o=np.zeros((L,2))
    slow=lambda r,s:np.interp(q,np.arange(0,d+r*2,r),np.random.default_rng(s).random(len(np.arange(0,d+r*2,r))))
    for ch in (0,1):
        x=rng.normal(size=L)
        if kind=="wind": y=bp(x,180,520,1)*(.35+.9*slow(1.9,ch+5)**1.6)*1.6+bp(x,700,1500,1)*slow(1.2,ch+9)**3*.9
        elif kind=="fire": y=lp(x,420,1)*.5; k=rng.random(L)<(9/SR); cr=np.zeros(L); cr[k]=rng.uniform(.3,1,k.sum())*rng.choice([-1,1],k.sum()); ker=rng.normal(size=int(.012*SR))*np.exp(-np.arange(int(.012*SR))/(.0022*SR)); y=y+fftconvolve(cr,ker)[:L]*1.5
        elif kind=="crowd": y=sum(bp(rng.normal(size=L),f,f*1.35,2)*slow(.16,int(f)+ch)**2 for f in (240,330,470,690,980))*1.5
        elif kind=="night": 
            y=bp(x,120,340,1)*.25; f=4300+140*ch; tr=(np.sin(2*np.pi*(19+ch)*q)>.1)*(np.sin(2*np.pi*.55*q+ch*1.7)>-.1); y=y+.10*np.sin(2*np.pi*f*q)*lp(tr.astype(float),160)
        elif kind=="room": y=lp(x,170,1)*.8
        elif kind=="rumble": y=lp(x,75,2)*3.
        elif kind=="field": y=bp(x,1800,5200,1)*(.2+.6*slow(1.5,ch+3)**2)*.6+bp(x,180,420,1)*.4*slow(2.2,ch+4)
        o[:,ch]=y
    f=np.clip(q/fade,0,1)*np.clip((d-q)/fade,0,1); dry.add(a-fade/2,(o*f[:,None]).astype('f4'),g)
# ---------------------------------------------------------------- score
def strings(t,d,ms,g=.16,ins="cello",att=1.1,rel=1.8):
    for i,m in enumerate(ms): y=note("contrabass" if m<43 else ins if m<72 else "violin",m,d,rel,att); mus.add(t+rng.uniform(0,.05),y,g*(1.1 if m<48 else .8),-.45+.9*i/max(1,len(ms)-1))
def harp(t,m,g=.2,pan=0.): mus.add(t,note("harp",m,2.6,.8),g,pan)
def zheng(t,m,g=.16,pan=0.,bend=.0,br=.5): mus.add(t,pluck(m,2.8,br,bend),g,pan)
def pno(t,m,d=1.6,g=.2,pan=0.): mus.add(t,lp(note("piano",m,d,1.2),2600,1),g,pan)
def flute(t,m,d,g=.16): 
    y=note("flute",m,d,.35,.06).copy(); q=np.arange(len(y))/SR; y+=.05*bp(rng.normal(size=len(y)),1500,6000,1)*np.abs(y).max()*np.exp(-q*5); mus.add(t,y,g,.12)
def shaker(t,g=.03): L=int(.07*SR); q=np.arange(L)/SR; mus.add(t,(hp(rng.normal(size=L),5200)*np.sin(np.pi*np.clip(q/.07,0,1))**2).astype('f4'),g,.3)
def tom(t,g=.2,f=88): mus.add(t,bigdrum(1.,f,1.2),g,-.1)
def theme(t,notes,ins="flute",beat=.62,g=.17,oct_=0):
    for m,d in notes:
        if m:
            if ins=="flute": flute(t,m+12*oct_,d*beat*.98,g)
            elif ins=="zheng": zheng(t,m+12*oct_,g,.1,.012)
            else: mus.add(t,note(ins,m+12*oct_,d*beat*1.0,.5,.09),g,-.1)
        t+=d*beat
    return t
class Mood:
    """each mood fills [a,c] with bars of length `bar`, walking through chords."""
    def __init__(s,root,prog): s.root=root; s.prog=prog
    def drone(s,a,c,g=1.,hi=False):
        t=a; i=0
        while t<c-.5: d=min(8.,c-t); r=s.root+s.prog[i%len(s.prog)][0]; strings(t,d,[r-12,r-5,r]+([r+12,r+19] if hi else []),.13*g,att=1.8,rel=2.4); t+=8.; i+=1
    def curious(s,a,c,bpm=96,g=1.,lv=2,perc=True): # plucked ostinato, the "thinking" cue
        st=60/bpm/2; t=a; k=0; span=c-a
        while t<c-.2:
            ch=s.prog[(k//16)%len(s.prog)]; r=s.root+ch[0]; tn=[r+x for x in ch[1]]; pat=[0,2,1,3,2,4,1,3,0,2,3,1,4,2,3,1]; x=tn[pat[k%16]%len(tn)]+(12 if pat[k%16]>=len(tn) else 0); f=min(1,(t-a)/6+.35)*min(1,(c-t)/2.5+.15); acc=1.25 if k%8==0 else 1. if k%4==0 else .72
            zheng(t,x,.105*g*f*acc,-.35+.7*((k*5)%8)/8,br=.35)
            if k%2==0: pno(t,x+12 if k%16 in(6,14) else x,1.2,.085*g*f*acc,.2)
            if k%16==0: strings(t,16*st*.98,[r-12,r-5 if ch[1][2]-7==0 else r-12+ch[1][2],r+ch[1][1]],.085*g*f,att=.7,rel=1.2); pno(t,r-12,3.,.16*g*f)
            if perc and lv>1:
                if k%4==2: shaker(t,.022*g*f)
                if k%16 in(0,6,10): tom(t,.09*g*f,82)
                if lv>2 and k%8==4: wood_m(t,.05*g*f)
            t+=st; k+=1
    def build(s,a,c,bpm=108,g=1.):
        st=60/bpm/2; t=a; k=0
        while t<c-.05:
            u=(t-a)/(c-a); ch=s.prog[(k//16)%len(s.prog)]; r=s.root+ch[0]; tn=[r+x for x in ch[1]]; x=tn[[0,1,2,1,3,1,2,1][k%8]%len(tn)]; gg=g*(.45+.75*u); mus.add(t,note("cello",x-(0 if x<60 else 12),st*.62,.12,.012),.11*gg*(1.3 if k%4==0 else .8),-.3)
            zheng(t,x+12,.06*gg,.35)
            if k%4==0: tom(t,(.10+.12*u)*g,74)
            if u>.5 and k%2==1: tom(t,.06*g*u,110)
            if k%16==0: strings(t,16*st,[r-12,r,r+7]+([r+12+ch[1][1]] if u>.4 else []),.10*gg,att=.5,rel=.9)
            t+=st; k+=1
    def tender(s,a,c,bar=4.,g=1.):
        t=a; i=0
        while t<c-1.:
            ch=s.prog[i%len(s.prog)]; r=s.root+ch[0]; d=min(bar,c-t); strings(t,d,[r-12,r+ch[1][1],r+ch[1][2]],.085*g,att=1.3,rel=2.)
            for j,x in enumerate([0,ch[1][2],12+ch[1][1],12,ch[1][2]]):
                if t+j*bar/5<c-.6: pno(t+j*bar/5+rng.uniform(0,.02),r+x,2.4,.15*g*(1 if j==0 else .72),-.15+.07*j)
            t+=bar; i+=1
def wood_m(t,g): L=int(.09*SR); q=np.arange(L)/SR; mus.add(t,(np.sin(2*np.pi*1150*q)*np.exp(-q*60)).astype('f4'),g,.4)
mi=(0,3,7,10,12); ma=(0,4,7,9,12); su=(0,5,7,10,12)
def bd(i): return T.t0(i)
def impacts(t0): return [t0+1.7*x for x in (1/2.6,2/2.6,.995)]
if n==1:
    M=Mood(50,[(0,mi),(-4,ma),(-7+0,mi),(-2,ma)]); M2=Mood(53,[(0,ma),(-3,mi),(2,mi),(-5,ma)]); TH=[(69,2),(72,1),(74,3),(72,1),(69,1),(67,2),(65,1),(67,1),(69,4)]; TH2=[(74,2),(77,1),(79,2),(77,1),(74,1),(72,2),(69,1),(72,1),(74,5)]
    for x,g in hits1(T): drum(x,.95*g if g>.7 else .62*g,0. if g>.7 else .25)
    M.drone(b("c1")+2,b("c4"),.8); M.build(b("c4"),b("title"),112,.8); thud(b("title")+.1,.8); whoosh(b("title")+.1,1.8,.35); theme(b("title")+.5,TH[:6],"flute",.5,.17); strings(b("title"),4.6,[38,50,57,62,65],.16,att=.3)
    M2.tender(b("a1")-.2,b("a4"),4.4,1.); theme(b("a2")+.6,TH2,"flute",.62,.10); M.curious(b("a4"),b("a7"),100,1.,2); thud(w("a7","lock"),.7,60,1400); drum(w("a7","lock"),.5,.6); M.drone(b("a7")+.6,b("b1"),1.)
    M.curious(b("b1"),b("b2")+3,92,.8,1); M.curious(b("b3"),b("b6")-.2,100,.95,3); M.drone(b("b6"),b("b8"),1.,True); M.build(b("b8"),b("b10")+1.,116,1.05); strings(b("b10"),b("d1")-b("b10")-.6,[38,50,57,62,69,74],.17,att=.4); theme(b("b10")+.3,TH,"violin",.55,.13); theme(b("b10")+.3,TH,"flute",.55,.12)
    # relay heard through the city
    s0=w("b8","one"); s1=t1("b8")
    for x in np.sort(Q["dt"]):
        if x<=9: tt=s0+x/9*(s1-s0); drum(tt,.42,.35+.03*x); 
    a0=b("b9")+.3; a1=w("b9","seconds",0,True)
    for x in np.sort(Q["dt"]): drum(a0+x/float(Q["arrmax"])*(a1-a0),.30,.62)
    whoosh(b("b10")+.1,2.,.4); bed(b("b10"),b("d1"),"rumble",.10)
    w1=w("b3","takes")-1.2; dur=w("b3","get",0)-w1+1.
    for k in range(25): tick(w1+dur*k/24.5,.05,1500)
    whoosh(w1,1.4,.25); drum(w1,.5,.3); wood(w("b5","four"),.2)
    for i in range(14): a_=w("b4","start"); c_=w("b4","forty"); harp(a_+(c_-a_)*i/13,86-[0,2,5,7,9,12,14,17,19,21,24,26,29,31][i],.12*(1-.04*i))
    M.curious(b("d1")+1.2,b("d5"),120,.7,1,False); M.build(b("d5"),b("d6")+1.,112,.7); q=b("d6")-.1+(b("e1")-b("d6")+.1)*.66; thud(q,.95,46,1100); wood(q+.05,.3,300); M.drone(q,b("e1"),1.)
    M2.tender(b("e1"),b("e3"),4.4,.8); theme(b("e2")-.5,TH2,"flute",.5,.13); bed(b("e3")-.1,b("g1")-.2,"night",.10); bed(b("e4")-.5,b("g1")-.1,"fire",.16); M2.tender(b("e3"),b("g1"),5.,.75); theme(b("e4")+1.,[(65,3),(69,1),(72,4),(69,2),(67,2),(65,4)],"cello",.62,.11)
    thud(w("g1","prison"),.6,90,3000); M.drone(b("g1"),b("g3"),.9); M.curious(b("g3"),b("g5"),92,.8,2); bed(b("g4"),b("g5"),"night",.08); bed(b("g4"),b("g5"),"crowd",.035); whoosh(w("g5","takes"),2.4,.45); M.build(b("g5"),b("h1")-.4,104,.75); whoosh(w("g5","drums")+1.,2.,.35,False); drum(w("g5","drums"),.7)
    M2.drone(b("h1")-.2,b("h2")+1.,1.,True); x=w("h2","lantern")
    for i in range(46): bell(x+i*.16+rng.uniform(0,.12),[77,81,84,86,89,91,93,96][rng.integers(8)],.030*(1-.3*i/46),rng.uniform(-.8,.8))
    whoosh(x+.4,2.4,.4); strings(x,b("h3")-x+.5,[41,53,60,65,69,72],.15,att=1.); M2.tender(b("h3"),b("i1"),4.,1.15); theme(b("h3")-.0,TH2+[(0,1)]+TH2,"violin",.62,.10); theme(b("h3"),TH2+[(0,1)]+TH2,"flute",.62,.11); bed(b("h3"),b("h5")+3,"crowd",.05,2.)
    M.tender(b("i1")-.2,b("i2")+4,4.6,.9); o=w("i1","one")
    for i in range(29): drum(o+.1+i*.085,.10*(1-i/40),.8)
    d0=w("i1","doors")
    for i in range(26): wood(d0+rng.uniform(0,3.6),.045,rng.uniform(260,460),rng.uniform(-.8,.8))
    strings(t1("i2")+.6,7.,[38,50,57,62],.15,att=.4,rel=3.); theme(t1("i2")+3.6,TH[:9],"flute",.5,.13); bed(w("i2","drum")-.8,DUR-1.2,"wind",.03)
if n==2:
    M=Mood(52,[(0,mi),(-4,ma),(3,ma),(-2,ma)]); MD=Mood(52,[(0,mi),(5,mi),(-4,ma),(0,mi)]); TH=[(71,2),(74,1),(76,3),(74,1),(71,1),(69,2),(67,1),(69,1),(71,1),(64,5)]
    for a_,c_,g in ((0.3,b("c2"),.30),(b("title"),b("a1"),.24),(b("a3"),b("a4"),.12),(b("b1"),b("b2"),.16),(b("b3"),b("b4"),.16),(b("b6"),b("d1"),.38),(b("e1"),b("e4"),.26),(b("e4"),b("e7"),.18),(b("e9"),b("f1"),.20),(b("h1"),b("h3"),.24)): bed(a_,c_,"wind",g)
    def cart(a,c,g=.10):
        t=a
        while t<c:
            f=rng.uniform(420,640); L=int(rng.uniform(.18,.34)*SR); q=np.arange(L)/SR; fm=f*(1+.10*np.sin(2*np.pi*rng.uniform(2,4)*q)); y=np.sign(np.sin(2*np.pi*np.cumsum(fm)/SR))*.3*(1+.8*np.sin(2*np.pi*38*q)); y=bp(y,400,2400,1)*np.sin(np.pi*q/q[-1])**2; dry.add(t,y.astype('f4'),g*.5,.1); wood(t+rng.uniform(.25,.5),g*.7,rng.uniform(150,230)); t+=rng.uniform(.8,1.2)
    for i in ("b1","b3","e2"): cart(b(i)+.2,e_(i)-.2)
    cart(w("e6","turn")+.4,e_("e6"),.09)
    def hoof(a,c,g0,g1,sp=.21):
        t=a; k=0
        while t<c: u=(t-a)/(c-a); wood(t,(g0+(g1-g0)*u)*(1 if k%2==0 else .7),rng.uniform(170,240),-.5+.4*u); t+=sp*(1.+(k%2)*.35); k+=1
    hoof(b("e4")+4.6,b("e5")+1.7,.02,.30); hoof(w("e6","turn")+1.,e_("e6"),.12,.05,.36)
    M.drone(.4,b("c2"),.9); theme(3.6,TH[:5],"cello",.62,.12,-1); M.tender(b("c2"),b("c4"),4.6,.8); M.build(b("c4"),b("title"),112,.85); whoosh(b("title")+.1,1.8,.35); thud(b("title")+.1,.8); strings(b("title"),4.6,[40,52,59,64,67],.16,att=.3); theme(b("title")+.4,TH[:6],"flute",.52,.17)
    M.tender(b("a1"),b("a3"),4.8,.85); theme(b("a2")+1.,TH,"cello",.8,.09,-1); M.curious(b("a3"),b("a4")+6.4,96,.85,2); bed(b("a4")+(b("a5")-b("a4"))*.42,b("a5"),"fire",.34,2.); bed(b("a4")+(b("a5")-b("a4"))*.42,b("a5"),"rumble",.08,2.); whoosh(w("a4","sets"),1.3,.35); M.curious(b("a5"),b("a6"),100,.9,3); whoosh(w("a5","one"),1.4,.25)
    for x in ("stacks","buries","sets","starves"): wood(w("a4",x),.22,300)
    M.curious(b("b1"),b("b6")-.3,100,.95,2); [thud(w("b2",x),.45,70,1500) for x in ("fifteen","thirty")]; bell(w("b2","twice"),83,.07)
    for i in range(52): u=i/52; tq=b("b5")+.2+3.0*float(np.interp(u,np.array([x*x*(3-2*x) for x in np.linspace(0,1,50)]),np.linspace(0,1,50))); wood(tq,.10,rng.uniform(210,330),rng.uniform(-.3,.3))
    m0=w("b5","six")
    for i in range(6): harp(m0-.8+i*.15,[64,67,69,71,74,76][i],.18)
    M.drone(b("b6"),b("d3"),1.); theme(b("d1")+3.4,TH,"cello",.62,.12,-1); M.curious(b("d3"),w("d5","pulling")-.3,96,.9,2); 
    for i in range(12): harp(w("d4","suffers")-.9+i*.13,[52,55,57,59,62,64,67,69,71,74,76,79][i],.10); harp(w("d4","price")-.9+i*.14,[52,55,57,59,62,64,67,69,71,74,76,79][i]+7,.10)
    M.drone(w("d5","pulling")-.3,b("e1"),1.3,True); bell(w("d5","picks"),88,.06)
    strings(b("e1")-.1,3.,[52,59,64,71],.10,att=1.); 
    for i in range(14): bell(b("e1")+i*.35,[83,86,88,91,93,95][rng.integers(6)],.022,rng.uniform(-.8,.8))
    M.tender(b("e2"),b("e4"),4.6,1.); theme(b("e2")+.4,TH+[(0,1)]+TH,"flute",.62,.13); M2=Mood(55,[(0,ma),(-3,mi),(5,ma),(2,mi)]); M2.tender(b("e4"),b("e5")-.3,3.6,1.1); tom(b("e5"),.5,60)
    MD.build(b("e5"),b("e7"),92,.95); MD.curious(b("e7"),b("e9"),92,.95,2); [tick(w("e8","hundred")-.6+i*.03,.05,rng.uniform(2800,4200),-.4) for i in range(20)]; [tick(w("e8","take")+2.4*(i/110)**.8,.045,rng.uniform(2600,4600),rng.uniform(0,.6)) for i in range(110)]
    MD.tender(b("e9"),b("f1"),5.,1.); theme(b("e9")+1.2,TH,"cello",.8,.13,-1); M.drone(b("f1"),b("f2"),.7); thud(w("f1","chronicle")-.3,.5,60,900); M.curious(b("f2"),b("f3"),92,.8,2); [wood(w("f2",x,k),.25,260) for x,k in (("takes",0),("silk",0),("gate",0),("donkey",1))]
    MD.tender(b("f3"),b("f4"),4.8,.9); MD.drone(b("f4"),b("f5")-.2,1.4,True); theme(b("f4")+1.,TH,"cello",.9,.11,-1); z=w("f5","punched"); thud(z+.02,1.15,58,2600); drum(z+.03,.9)
    M.curious(b("f6")+.2,b("f7"),108,.95,3); thud(w("f6","fired"),.4,80); [wood(w("f6","ten")-.3+.13*i,.22,360+i*28) for i in range(10)]; M.drone(b("f7"),b("g1"),1.)
    M.build(b("g1"),b("g4"),104,.9); [wood(w("g3","forest")-.3+k*.11,.12,240+k*14) for k in range(15)]; strings(b("g4"),10.,[40,52,59,64,71,76],.17,att=1.); theme(b("g4")+.4,TH,"violin",.62,.13); theme(b("g4")+.4,TH,"flute",.62,.12); f0=w("g4","fire"); bed(f0-.8,w("g4","out")+.4,"fire",.42,1.); bed(f0-.8,w("g4","out")+.4,"rumble",.13,1.); whoosh(f0,2.,.4); bed(w("g4","feed")-.8,b("h1"),"fire",.30,.8)
    M.tender(b("h1"),t1("h3")-1.5,4.6,.95); theme(b("h1")+4,TH,"flute",.8,.10); theme(b("h2")+.5,TH,"cello",.72,.11,-1); theme(b("h3")+2.,TH+[(0,2)]+TH,"flute",.72,.10); strings(t1("h3")-1.2,7.5,[40,52,59,64,67],.15,att=1.,rel=3.); theme(t1("h3")+1.,TH[:6],"zheng",.7,.2); [bell(w("h3","hoped")+i*.4,[83,86,88,91,95][rng.integers(5)],.02,rng.uniform(-.8,.8)) for i in range(16)]
if n==3:
    M=Mood(55,[(0,ma),(-3,mi),(-7,ma),(-5,ma)]); MS=Mood(52,[(0,mi),(-4,ma),(3,ma),(-2,ma)]); TH=[(74,2),(76,1),(79,3),(76,1),(74,1),(71,2),(69,1),(71,1),(74,4)]; THS=[(71,2),(74,1),(76,3),(74,1),(71,2),(69,1),(67,2),(64,4)]
    MS.drone(.2,b("c3"),.8,True); thud(w("c1","thirty"),.55,52); [tick(w("c2",x,k),.10,1200) for x,k in (("twenty",0),("twenty",1),("thirty",0))]; whoosh(w("c3","completely"),.9,.3); thud(w("c3","completely")+.15,.5,70,1500); MS.curious(b("c3"),b("c4"),96,.8,1)
    ST=np.random.default_rng(21); ST.permutation(100); STAG=ST.random(100); [ignite(w("c4","hundred")-.5+1.8*(i/100/1.12),.10,rng.uniform(-.7,.7)) for i in range(0,100,2)]; strings(b("c4"),b("title")-b("c4")+.3,[43,55,62,67],.13,att=1.5); whoosh(b("title")+.1,1.8,.3); strings(b("title"),4.6,[43,55,62,67,71],.16,att=.3); theme(b("title")+.4,TH[:6],"flute",.52,.17)
    M.tender(b("a1"),b("a2"),4.4,.9); M.curious(b("a2"),b("a4")-.6,92,.85,1,False); bed(b("a4")-1,b("b1")+1.,"room",.10); MS.drone(b("a4")-.4,b("a8"),.9)
    for i,x in enumerate(np.sort(Q["TD"])): puff(float(x),.13 if x<b("a8") else .11,rng.uniform(-.7,.7))
    for i,x in enumerate(np.sort(Q["TD"])[:34]): zheng(float(x)+.02,[64,67,69,71,74,76][i%6]-12,.035,rng.uniform(-.4,.4))
    M.tender(b("a8"),b("b1"),4.4,.95); theme(b("a9")+.6,TH,"cello",.7,.11,-1); 
    [harp(b("b1")+.6+2.4*i/30,[55,59,62,64,67,71,74,76,79,83][i%10]+(12 if i>20 else 0),.075,rng.uniform(-.6,.6)) for i in range(30)]; M.curious(b("b1")+.3,b("b4"),100,.9,3); x=w("b4","there"); thud(x,.6,52); bell(x+.1,79,.07); M.curious(b("b4")+1.2,b("d1"),96,.8,2)
    y=w("d1","wrong"); MS.drone(b("d1"),b("d2")+1.,.9); whoosh(y,.9,.3); thud(y+.1,.55,70,1500); MS.curious(b("d2")+.6,b("d4")-.2,96,.85,2)
    def die(t0,g=.5): 
        for k,x in enumerate(impacts(t0)): thud(x,g*(.6,.45,.18)[k],105,2600); wood(x,g*(.8,.6,.3)[k],330)
    die(w("d2","roll")-1.,.8); die(b("d3")-.2,.7); [die(w("d4",z)-.5,.42) for z in ("rolling","husband","sister","best")]; MS.tender(b("d4"),b("d5")+.6,4.6,.9); [ignite(w("d4","six")-.5+i*.13,.16) for i in range(6)]; puff(b("d5")+.95,.34); MS.drone(b("d5")+.6,b("e1"),1.)
    bed(b("e1")-.3,b("e4")+4,"fire",.05); bed(b("e1"),b("f1"),"room",.12); MS.tender(b("e1"),b("e4"),5.,.9); theme(b("e1")+1.,THS,"cello",.8,.12,-1); theme(b("e3")+.3,THS,"zheng",.7,.16)
    k=w("e4","nephew",1); MS.drone(b("e4"),k,.9); puff(k+.4,.45); strings(b("e5"),8.,[40,52,59],.10,att=2.); theme(b("e5")+.3,THS,"cello",.85,.15,-1); MS.drone(b("e6"),b("e7"),.9); [whoosh(w("e6",q)-o_,.5,.12,True,900,5000) for q,o_ in (("second",1.),("letter",.2))]; thud(w("e6","seventeenth"),.5,50); bed(b("e7"),b("e8"),"wind",.15); [wood(b("e7")+i*.29,.07*(1-i/26),200,.3-i*.04) for i in range(21)]; MS.tender(b("e7"),b("f1"),5.,.85); theme(b("e8")-.4,THS,"flute",.7,.13)
    M.curious(b("f1"),b("f3"),100,.9,3); whoosh(w("f2","today")+1.2,2.6,.35); [harp(w("f2","today")+.4+2.8*i/26,[55,59,62,64,67,71,74,76,79,83][i%10]+(12 if i>14 else 0),.08,rng.uniform(-.6,.6)) for i in range(26)]; M.tender(b("f3"),b("g1"),3.8,1.15); theme(b("f3")+.4,TH+TH[:5],"violin",.62,.10); theme(b("f3")+.4,TH+TH[:5],"flute",.62,.10)
    bed(b("g1")-.2,b("g3"),"field",.16,1.6); M.tender(b("g1"),b("g3"),4.8,.85); theme(b("g1")+1.,[(m,d) for m,d in TH],"flute",.8,.12); theme(b("g2")+1.,THS+[(0,1)]+THS[:4],"cello",.8,.10,-1); bed(b("g3"),b("g4"),"fire",.05); MS.tender(b("g3"),b("g4"),4.6,.9); [harp(w("g3",x),m,.2) for x,m in (("birthday",67),("fifteen",71),("sixty",74))]
    M.tender(b("g4"),t1("g4")+.4,4.4,1.05); theme(b("g4")+.5,TH+[(0,1)]+TH,"cello",.72,.12,-1); q=t1("g4"); [ignite(q+.1+2.4*i/60,.09,rng.uniform(-.7,.7)) for i in range(60)]; strings(q+.3,DUR-q-3.4,[43,55,62,67,71,74],.17,att=1.2,rel=3.); theme(q+.5,TH,"flute",.5,.15); theme(q+.5,TH,"violin",.5,.10)
# ---------------------------------------------------------------- voice
vo=Bus(); vq=Bus()
for x in T.L:
    if x.get("wav") and x["text"]:
        y,sr=sf.read(x["wav"] if os.path.isabs(x["wav"]) else f"{R}/audio/{x['wav']}" if os.path.exists(f"{R}/audio/{x['wav']}") else f"{R}/audio/vo/{x['wav']}"); y=y if y.ndim==1 else y.mean(1); y=np.interp(np.arange(int(len(y)*SR/sr))*sr/SR,np.arange(len(y)),y) if sr!=SR else y
        y=hp(y,75); y=y+.22*bp(y,2500,6500,1)-.18*bp(y,220,420,1); y=y/np.sqrt((y[np.abs(y)>.02]**2).mean())*.12; e=np.sqrt(np.maximum(lp(y**2,12,1),1e-9)); y=y*np.minimum(1,(.10/np.maximum(e,1e-4))**.38); (vo if x["v"]=="N" else vq).add(x["t0"],y.astype('f4'),1. if x["v"]=="N" else 1.05)
V=vo.x+vq.x; V=V+rev(vo.x,ir(.35,6000,.004,3))*.035+rev(vq.x,ir(1.7,3800,.02,4))*.10
env=np.sqrt(np.maximum(lp((vo.x+vq.x).mean(1)**2,3.,1),0)); act=np.clip(env/.045,0,1); k=int(.35*SR); act=np.maximum(act,np.roll(act,-k)); act=lp(act,1.6,1); act=np.clip(act,0,1)
MU=mus.x+rev(mus.x,ir(3.2,5200,.03,7))*.34; MU=hp(MU,32)
if n==2: z=int((w("f5","punched")+.10)*SR); c=int(b("f6")*SR); MU[z:c]*=np.linspace(.25,0,c-z)[:,None]**.5*.0
FX=dry.x+rev(big.x,ir(4.2 if n==1 else 2.8,4200,.02,9))*.55
def rms(x): q=x[np.abs(x).sum(1)>1e-3]; return np.sqrt((q**2).mean())
MU*=.060/rms(MU); print("rms v,m,fx",rms(V),rms(MU),rms(FX))
duck=(1-.60*act)[:,None]; dfx=(1-(.62 if n==1 else .42)*act)[:,None]; X=V*1.0+MU*duck*1.05+FX*dfx*.78
import pyloudnorm as pyln
X=X[:int(DUR*SR)]; f=int(.05*SR); X[:f]*=np.linspace(0,1,f)[:,None]; f=int(.8*SR); X[-f:]*=np.linspace(1,0,f)[:,None]; m=pyln.Meter(SR); X*=10**((-14.5-m.integrated_loudness(X))/20)
def limit(X,c=.86): # look-ahead peak limiter
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    p=np.abs(X).max(1); L=int(.006*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(p,2*L+1),1e-6)); g=uniform_filter1d(g,2*L+1); return X*g[:,None]
for _ in range(2): X=limit(X); X*=10**((-14.2-m.integrated_loudness(X))/20)
X=limit(X); sf.write(f"{R}/audio/mix{n}.wav",X.astype('f4'),SR,subtype="PCM_24"); print("film",n,"LUFS",round(m.integrated_loudness(X),2),"peak",np.abs(X).max(),"len",len(X)/SR)
S=lambda q,a,c: 20*np.log10(rms(q[int(a*SR):int(c*SR)]+1e-9)+1e-9)
for i in T.b: 
    a,c=T.t0(i),T.t1(i); print(i,"v%.0f m%.0f fx%.0f"%(S(V,a,c) if c>a+.1 else -99,S(MU*duck,a,max(c,a+.5)),S(FX*dfx*.78,a,max(c,a+.5))),end=" | ")
