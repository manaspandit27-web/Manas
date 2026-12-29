from sets import *
OX=(.17,.105,.065)
def ox(col=OX):
    """Clay ox in the manner of a tomb figurine. Faces -x, metres."""
    def f(P):
        Q=P.copy(); Q[...,2]=np.abs(Q[...,2])
        D=cap(P*[1,1,1.05],(-.62,1.02,0),(.62,1.00,0),.37,.33); D=smin(D,cap(P,(-.60,1.22,0),(-.35,1.30,0),.20,.14),.16)
        D=smin(D,cap(P,(-.72,1.08,0),(-1.12,1.18,0),.25,.17),.16); D=smin(D,cap(P,(-.95,.86,0),(-.70,.72,0),.09,.12),.16)
        D=smin(D,cap(P,(-1.12,1.26,0),(-1.50,.98,0),.155,.095),.09); D=smin(D,cap(Q,(-1.46,.97,.03),(-1.55,.94,.05),.075),.05)
        D=smin(D,cap(Q,(-1.10,1.30,.12),(-1.06,1.24,.32),.055,.03),.04)
        h=np.minimum(cap(Q,(-1.13,1.38,.09),(-1.20,1.50,.26),.042,.034),cap(Q,(-1.20,1.50,.26),(-1.30,1.70,.27),.034,.012)); D=smin(D,h,.03)
        D=smin(D,cap(Q,(-1.32,1.17,.105),(-1.33,1.17,.115),.028),.012)
        for x,k in ((-.60,.03),(.62,-.05)):
            D=smin(D,cap(Q,(x,.85,.19),(x+k,.46,.19),.14,.075),.12); D=smin(D,cap(Q,(x+k,.46,.19),(x+k*.4,.10,.19),.066,.058),.05); D=smin(D,cap(Q,(x+k*.4,.07,.19),(x+k*.4-.05,.05,.19),.082),.04)
        return smin(D,cap(P,(.90,1.10,0),(.98,.50,0),.04,.035),.05)
    return sdfmesh(f,(-1.75,-.06,-.55),(1.15,1.85,.55),.030,col)
def tube(b,p,q,r,col,m=3,n=8):
    p,q=np.array(p,float),np.array(q,float); d=q-p; d/=np.linalg.norm(d); u=np.cross(d,(0,1,0) if abs(d[1])<.9 else (1,0,0)); u/=np.linalg.norm(u); v=np.cross(d,u); a=np.linspace(0,2*np.pi,n+1); c=lambda i,o:tuple(o+r*(u*np.cos(a[i])+v*np.sin(a[i])))
    for i in range(n): b.quad(c(i+1,p),c(i,p),c(i,q),c(i+1,q),col,m); b.tri(tuple(q),c(i+1,q),c(i,q),col,m); b.tri(tuple(p),c(i,p),c(i+1,p),col,m)
def wheel():
    b=Bld(); n=40; a=np.linspace(0,2*np.pi,n+1); R1,R0,w=.78,.66,.055
    P=lambda r,t,z:(r*np.cos(t),r*np.sin(t),z)
    for i in range(n):
        s,t=a[i],a[i+1]; c=(.15,.09,.055); b.quad(P(R0,s,w),P(R1,s,w),P(R1,t,w),P(R0,t,w),c,3); b.quad(P(R0,t,-w),P(R1,t,-w),P(R1,s,-w),P(R0,s,-w),c,3); b.quad(P(R1,s,w),P(R1,s,-w),P(R1,t,-w),P(R1,t,w),(.11,.09,.08),9); b.quad(P(R0,s,-w),P(R0,s,w),P(R0,t,w),P(R0,t,-w),c,3)
    for i in range(16): t=i/16*2*np.pi; tube(b,(.08*np.cos(t),.08*np.sin(t),0),(.68*np.cos(t),.68*np.sin(t),0),.024,(.17,.105,.062),3,6)
    tube(b,(0,0,-.13),(0,0,.17),.11,(.17,.10,.06),3,14); return b
class Cart:
    """Ox + two-wheeled cart, facing -x. load: 'char' or 'wood'. silk: red gauze on the horns."""
    def __init__(s,e,load="char",seed=2):
        r=rnd(seed); b=Bld(); wd=(.17,.10,.06); s.e=e
        for z in (-.46,.46): tube(b,(-1.0,1.02,z*.92),(2.75,.98,z*1.05),.045,wd,3,8)
        tube(b,(-.92,1.40,-.42),(-.92,1.40,.42),.055,wd); tube(b,(-.92,1.40,-.40),(-1.0,1.02,-.43),.032,wd); tube(b,(-.92,1.40,.40),(-1.0,1.02,.43),.032,wd)
        b.box(.05,2.6,1.0,1.06,-.62,.62,wd,3); tube(b,(1.35,.80,-.98),(1.35,.80,.98),.05,wd)
        for z in (-.62,.62):
            for y in (1.22,1.44): tube(b,(.05,y,z),(2.6,y,z),.028,wd,3,6)
            for x in np.linspace(.08,2.57,8): tube(b,(x,1.03,z),(x,1.50,z*1.03),.026,wd,3,6)
        for x in (.05,2.6):
            for y in (1.22,1.44): tube(b,(x,y,-.62),(x,y,.62),.028,wd,3,6)
            for z in (-.3,.05,.35): tube(b,(x,1.03,z),(x,1.50,z),.024,wd,3,6)
        if load=="char":
            hy=lambda x,z:1.06+.62*max(0,1-((x-1.32)/1.32)**4)**.5*max(0,1-(z/.66)**4)**.5
            for i in range(620):
                x,z=r.uniform(.12,2.54),r.uniform(-.55,.55); y=hy(x,z)-r.random()**2*.10; g=r.uniform(.010,.030); th,ph=r.random()*6.28,r.uniform(-.5,.5); l=r.uniform(.09,.22); d=np.array([np.cos(th)*np.cos(ph),np.sin(ph),np.sin(th)*np.cos(ph)])*l; tube(b,np.array([x,y,z])-d/2,np.array([x,y,z])+d/2,r.uniform(.028,.06),(g,g*.97,g),9,6)
            for z in (-.57,.57):
                for i in range(130): x=r.uniform(.12,2.54); y=r.uniform(1.08,1.42); g=r.uniform(.010,.026); l=r.uniform(.1,.2); th=r.uniform(-.8,.8); tube(b,(x-l/2,y-l*th/2,z),(x+l/2,y+l*th/2,z),r.uniform(.03,.055),(g,g,g),9,6)
        else:
            for j in range(9):
                for i in range(9-j//3):
                    y=1.13+j*.115; z=(i-(8-j//3)/2)*.135; k=r.uniform(.8,1.2); c=(.27*k,.18*k,.11*k); x0=r.uniform(-.02,.12); x1=r.uniform(2.5,2.72); tube(b,(x0,y,z),(x1,y+r.uniform(-.02,.02),z+r.uniform(-.02,.02)),r.uniform(.05,.066),c,3,8)
                    for xx,sg in ((x0-.002,-1),(x1+.002,1)): tube(b,(xx,y,z),(xx+sg*.004,y,z),.05,(.58,.42,.25),9,8)
        s.b=b.mesh(e); s.ox=ox().mesh(e); s.w=wheel().mesh(e); q=Bld()
        for k,(z0,z1) in enumerate(((-.30,.30),)):
            n=26
            for i in range(n):
                f=lambda u:(-1.21-.05*math.sin(u*9),1.50+.02*math.sin(u*14)-.10*(4*u*(1-u)),-.27+.54*u); u0,u1=i/n,(i+1)/n; a,c=f(u0),f(u1); q.quad(a,c,(c[0]-.09,c[1]-.075,c[2]),(a[0]-.09,a[1]-.075,a[2]),(.62,.03,.03),9); q.quad((a[0]-.09,a[1]-.075,a[2]),(c[0]-.09,c[1]-.075,c[2]),c,a,(.62,.03,.03),9)
        for sg in (-1,1):
            n=22
            for i in range(n):
                f=lambda u:np.array([-1.24+.10*math.sin(u*5+sg)-.02,1.50-1.02*u,sg*(.29+.10*u+.05*math.sin(u*7))]); a,c=f(i/n),f((i+1)/n); w=np.array([.075,.0,.05*sg]); c1=(.62,.03,.03); q.quad(tuple(a-w),tuple(c-w),tuple(c+w),tuple(a+w),c1,9); q.quad(tuple(a+w),tuple(c+w),tuple(c-w),tuple(a-w),c1,9)
        s.silk=q.mesh(e)
    def at(s,x,y,z,ry=0.,roll=0.,silk=False,ms=None):
        """instances at a pose. several carts: pass list of (x,y,z,ry,roll) in ms"""
        L=ms or [(x,y,z,ry,roll)]; B=[];O=[];WH=[]
        for i,(x,y,z,ry,roll) in enumerate(L):
            c,sn=math.cos(ry),math.sin(ry); lx=lambda a,b:(x+a*c+b*sn,z-a*sn+b*c); B.append(inst(x,y,z,ry,1,1,1,.3+i*.13)); O.append(inst(x,y+.012*abs(math.sin(roll*1.6)),z,ry,1,1,1,.6+i*.17)); WH+=[(lx(1.35,.80),ry,roll,y),(lx(1.35,-.80),ry,roll,y)]
        s.b.set_inst(np.array(B,'f4')); s.ox.set_inst(np.array(O,'f4')); s.silk.set_inst(np.array(B,'f4'))
        V=getattr(s,"_wv",None)
        if V is None:
            w=wheel(); s._wv=V=np.array(w.v,'f4'); s._wn=np.array(w.n,'f4'); s._wc=np.array(w.c,'f4')
        a=roll/.78; R_=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]],'f4'); s.w.vb.write(np.hstack([V@R_.T,s._wn@R_.T,s._wc]).astype('f4').tobytes())
        s.w.set_inst(np.array([inst(p[0],yy+.78,p[1],r_,1,1,1,.4) for p,r_,_,yy in WH],'f4')); return [s.b,s.ox,s.w]+([s.silk] if silk else [])
