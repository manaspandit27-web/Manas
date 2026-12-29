"""Hero sets: ward gate + street, cake shop, drum, lamps, mountains, studio."""
from eng import *
RED=(.36,.07,.035); CLAY=(.42,.24,.14); SKIN=(.62,.47,.30); SNOWC=(.8,.84,.9)
def rnd(s): return np.random.default_rng(s)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def cap(P,a,b,r,r2=None):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d+1e-9),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(r if r2 is None else r+(r2-r)*t)
def sdfmesh(f,lo,hi,h,col,m=9):
    from skimage.measure import marching_cubes
    ax=[np.arange(l,u,h) for l,u in zip(lo,hi)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=f(P); v,fc,n,_=marching_cubes(D,0,spacing=(h,)*3); v+=lo; b=Bld(); fc=fc[:,::-1]
    b.v=list(v[fc].reshape(-1,3)); b.n=list(n[fc].reshape(-1,3)); b.c=[(*col,m/255)]*len(b.v); return b
def donkey():
    """Clay donkey in the manner of a tomb figurine, carrying firewood. Faces -x, metres."""
    def f(P):
        Q=P.copy(); Q[...,2]=np.abs(Q[...,2]); D=cap(P,(-.42,.92,0),(.45,.95,0),.245,.26); D=smin(D,cap(P,(-.5,1.0,0),(-.82,1.32,0),.165,.12),.13); D=smin(D,cap(P,(-.80,1.36,0),(-1.12,1.14,0),.115,.072),.07)
        D=smin(D,cap(Q,(-.80,1.42,.06),(-.74,1.72,.10),.045,.022),.04)
        for x,kx in ((-.42,.02),(.48,-.03)): D=smin(D,cap(Q,(x,.80,.13),(x+kx,.42,.13),.095,.055),.10); D=smin(D,cap(Q,(x+kx,.42,.13),(x+kx*.5,.06,.13),.05,.046),.04); D=smin(D,cap(Q,(x+kx*.5,.06,.13),(x+kx*.5-.03,.03,.13),.062),.03)
        return smin(D,cap(P,(.68,1.05,0),(.80,.62,0),.035,.03),.05)
    b=sdfmesh(f,(-1.35,-.05,-.45),(1.,1.85,.45),.026,(.21,.15,.105)); r=rnd(5)
    for sg in (-1,1):
        for i in range(26): y=.98+r.uniform(-.2,.26); z=sg*(.40+r.uniform(-.11,.11)); l=r.uniform(.5,.68); q=Bld(); q.cyl(0,0,-l,l,.034,.03,(.19,.115,.07),3,7); V=np.array(q.v); N=np.array(q.n); q.v=list(np.stack([V[:,1],V[:,0]+V[:,1]*r.uniform(-.05,.05),V[:,2]],-1)+[r.uniform(-.06,.06),y,z]); q.n=list(np.stack([N[:,1],N[:,0],N[:,2]],-1)); b.v+=q.v; b.n+=q.n; b.c+=q.c
    b.box(-.12,-.06,1.17,1.21,-.5,.5,(.3,.2,.1),9); b.box(.16,.22,1.18,1.22,-.5,.5,(.3,.2,.1),9); return b
class Street:
    """Avenue along x. Ward wall on z=0, gate at x=0, camera side is +z."""
    def __init__(s,e):
        s.e=e; r=rnd(4); b=Bld(); L=170
        for a,c in ((-L,-10),(10,L)):  # wall with a slight batter and tiled coping
            n=int(abs(c-a)/6); xs=np.linspace(a,c,n+1)
            for i in range(n):
                x0,x1=xs[i],xs[i+1]; h=3.7+r.uniform(-.12,.12)
                b.quad((x0,0,.25),(x1,0,.25),(x1,h,-.15),(x0,h,-.15),EARTH,2); b.quad((x1,0,-2.2),(x0,0,-2.2),(x0,h,-1.8),(x1,h,-1.8),EARTH,2)
                b.quad((x0,h,.35),(x1,h,.35),(x1,h+.55,-.95),(x0,h+.55,-.95),TILE,1); b.quad((x1,h,-2.3),(x0,h,-2.3),(x0,h+.55,-.95),(x1,h+.55,-.95),TILE,1)
        for sg in (-1,1): x0,x1=sorted((sg*4.6,sg*10.2)); b.box(x0,x1,0,6.2,-4.6,1.4,EARTH,2)
        b.box(-4.7,4.7,5.0,6.2,-4.6,1.4,WOOD,3,True)
        for x in (-4.45,4.45): b.box(x-.28,x+.28,0,5.1,.9,1.5,WOOD,3); b.box(x-.28,x+.28,0,5.1,-4.6,-4.,WOOD,3)
        b.box(-4.7,4.7,4.55,5.05,.95,1.55,WOOD,3,True); b.box(-4.6,4.6,0,.22,.9,1.4,WOODD,3)
        b.add(hall(17,5.2,3.4,5,3.1,1.8,.35,True,True,True,8),0,6.2,-1.6)
        b.box(-1.7,1.7,5.15,6.1,1.42,1.6,(.05,.05,.06),0); s.b=b
        g=Bld(); S=900; g.quad((-S,0,S),(S,0,S),(S,0,-S),(-S,0,-S),(.36,.27,.18),4); s.gnd=g.mesh(e); s.gnd.nosh=True
        # ward interior: lane of houses, seen through the gate and over the wall
        H=[hall(12,7,3.1,3,2.8,1.4,.45,True,True,True,5),hall(15,8,3.4,5,3.2,1.5,.5,False,True,True,5,roofcol=(.12,.115,.11))]; P=[[],[]]
        for k in range(9):
            for sg in (-1,1): t=r.uniform(.85,1.1); P[r.integers(2)].append(inst(sg*r.uniform(14,15.5),0,-14-k*17+r.uniform(-1,1),-sg*np.pi/2,1,1,1,r.random(),(t,t,t)))
        for k in range(26):
            x=r.uniform(28,160)*r.choice([-1,1]); t=r.uniform(.8,1.1); P[r.integers(2)].append(inst(x,0,-16-r.uniform(0,90),r.choice([0,np.pi/2,0]),1,1,1,r.random(),(t,t,t)))
        s.h=[H[i].mesh(e,np.array(P[i],'f4')) for i in range(2)]
        T=[inst(x+r.uniform(-1,1),0,7.5+r.uniform(-.5,.5),r.random()*6,*(lambda q:(q,q*1.1,q))(r.uniform(9,12)),r.random(),(r.uniform(.8,1.2),)*3) for x in list(np.arange(-150,-20,15))+list(np.arange(42,150,15))]
        T+=[inst(r.uniform(-120,120),0,r.uniform(-90,-22),r.random()*6,*(r.uniform(8,13),)*3,r.random()) for _ in range(38) ]
        T=[t for t in T if abs(t[0])>9]; s.tr=tree2().mesh(e,np.array(T,'f4'))
        # cake shop, right of the gate, built against the wall
        c=Bld(); c.box(12.2,23.8,0,.25,.4,5.6,STONE,9)
        for x in (12.6,18,23.4): c.cyl(x,5.2,.25,3.3,.15,.13,WOOD,3,8,False)
        for i in range(24): x0=12+i*.5; q=.13*(i%2); c.quad((x0,3.05-q*.3,7.1),(x0+.5,3.05-(.13-q)*.3,7.1),(x0+.5,4.35,.3),(x0,4.35,.3),(.50,.30,.13) if i%4<2 else (.58,.47,.31),0)
        c.box(13,17.3,.25,1.25,4.2,5.0,WOODD,3); c.box(12.8,17.5,1.25,1.36,4.1,5.1,WOOD,3)
        for i in range(9): c.cyl(13.35+i*.46,4.5+.18*(i%2),1.36,1.44,.17,.17,(.72,.48,.24),9,9)
        for i in range(6): c.cyl(13.55+i*.46,4.62,1.44,1.52,.17,.17,(.74,.50,.25),9,9)
        c.cyl(20.6,3.0,.25,1.55,1.05,.62,CLAY,9,18,False); c.cyl(20.6,3.0,1.4,1.42,.62,.62,(1.,.36,.08),8,16)
        c.box(18.6,23,.25,.7,5.3,5.9,WOODD,3); s.shop=c.mesh(e,np.array([[0,0,0,0,1,1,1,.4,1,1,1,3.]],'f4'))
        d=Bld(); d.box(0,4.35,0,4.9,-.14,.14,(.33,.07,.04),3,True)
        for yy in np.linspace(.7,4.3,5):
            for xx in np.linspace(.5,3.9,7): blob(d,xx,yy,.15,.095,(.55,.42,.18),9,5,4); blob(d,xx,yy,-.15,.095,(.55,.42,.18),9,5,4)
        s.door=d.mesh(e); s.gate=b.mesh(e)
        s.people=None
    def doors(s,o):  # o=1 open .. 0 closed
        a=o*1.62; s.door.set_inst(np.array([inst(-4.32,.05,.1,a,1,1,1,.2),inst(4.32,.05,.1,np.pi-a,1,1,1,.7)],'f4'))
    def ms(s,shop=True): return [s.gate,s.door,*s.h,s.tr]+([s.shop] if shop else [])+[s.gnd]
def tree2():
    b=Bld(); r=rnd(11); b.cyl(0,0,0,.42,.030,.02,(.17,.115,.075),9,7,False)
    for k in range(5): a=k*1.3; 
    for i in range(15):
        a=r.random()*6.28; q=r.uniform(.05,.25); y=r.uniform(.42,.88); blob(b,q*np.cos(a),y,q*np.sin(a),r.uniform(.09,.15),(.15,.19,.075),7,7,5,r,.25)
    return b
class Drum:
    def __init__(s,e):
        s.e=e; b=Bld(); n=56; pr=[(-1.25,1.30),(-1.1,1.40),(-.6,1.60),(0,1.68),(.6,1.60),(1.1,1.40),(1.25,1.30)]; a=np.linspace(0,2*np.pi,n+1)
        pt=lambda r,t,z:(r*np.cos(t),r*np.sin(t)+2.55,z)
        for i in range(n):
            for (z0,r0),(z1,r1) in zip(pr,pr[1:]): b.quad(pt(r0,a[i],z0),pt(r0,a[i+1],z0),pt(r1,a[i+1],z1),pt(r1,a[i],z1),(.20,.024,.014),3); b.n[-6:]=[norm((v[0],v[1]-2.55,(r0-r1)/(z1-z0)*math.hypot(v[0],v[1]-2.55))) for v in b.v[-6:]]
        for sg in (1,-1):
            for i in range(44): t=i/44*6.2832; blob(b,1.375*np.cos(t),1.375*np.sin(t)+2.55,sg*1.13,.05,(.72,.52,.2),9,6,5)
            for i in range(44): t=(i+.5)/44*6.2832; blob(b,1.43*np.cos(t),1.43*np.sin(t)+2.55,sg*1.0,.035,(.72,.52,.2),9,5,4)
        for sx in (-1,1):
            for z in (-1.,1.): b.box(sx*1.95-.13,sx*1.95+.13,0,3.7,z-.13,z+.13,WOOD,3)
            b.box(sx*1.95-.1,sx*1.95+.1,2.45,2.65,-1.1,1.1,WOOD,3,True); b.box(sx*1.95-.16,sx*1.95+.16,3.62,3.8,-1.35,1.35,WOOD,3,True); b.box(sx*1.95-.16,sx*1.95+.16,0,.2,-1.5,1.5,WOOD,3)
        for z in (-1.,1.): b.box(-2.1,2.1,.5,.72,z-.09,z+.09,WOOD,3,True)
        s.body=b.mesh(e)
        k=Bld(); m=14
        for j in range(m):
            for i in range(n):
                r0,r1=1.32*j/m,1.32*(j+1)/m; t=1-.30*(j/m<.35)*(1-j/m/.35)*.6; c=tuple(np.array(SKIN)*t)
                k.quad((r0*np.cos(a[i]),r0*np.sin(a[i]),0),(r1*np.cos(a[i]),r1*np.sin(a[i]),0),(r1*np.cos(a[i+1]),r1*np.sin(a[i+1]),0),(r0*np.cos(a[i+1]),r0*np.sin(a[i+1]),0),c,9)
        s.skin=k.mesh(e); s.sv=np.array(k.v,'f4'); s.sn=np.array(k.n,'f4'); s.sc=np.array(k.c,'f4')
        st=Bld(); 
        for i in range(12): st.v=st.v
        q=Bld(); aa=np.linspace(0,2*np.pi,15)
        for i in range(14): q.quad((.05*np.cos(aa[i]),.05*np.sin(aa[i]),.15),(.05*np.cos(aa[i+1]),.05*np.sin(aa[i+1]),.15),(.035*np.cos(aa[i+1]),.035*np.sin(aa[i+1]),2.1),(.035*np.cos(aa[i]),.035*np.sin(aa[i]),2.1),WOOD,3)
        blob(q,0,0,.12,.17,(.62,.5,.36),9,14,10); s.stick=q.mesh(e)
        g=Bld(); g.quad((-60,0,60),(60,0,60),(60,0,-60),(-60,0,-60),(.13,.075,.05),3); s.gnd=g.mesh(e)
    def pose(s,dt,dn):  # dt since last hit, dn until next
        A=.10*math.exp(-dt*5.5) if dt<3 else 0; r=np.hypot(s.sv[:,0],s.sv[:,1])/1.32; w=np.cos(r*2.405*1.0)*np.cos(dt*34)+.35*np.cos(r*7.)*np.cos(dt*71)
        v=s.sv.copy(); v[:,2]=-A*w*(1-r*r)+1.262; v[:,1]+=2.55; s.skin.vb.write(np.hstack([v,s.sn,s.sc]).astype('f4').tobytes())
        d=min(dt/.55,1.); back=.16+1.25*math.sin(min(d,1)*np.pi/2); 
        if dn<.22: back=.16+1.25*(max(dn,0)/.22)**1.6
        s.stick.set_inst(np.array([inst(.18,2.62,1.262+back-.12,.28,1,1,1,.3)],'f4')); return [s.body,s.skin,s.stick,s.gnd]
def lamp_b():
    b=Bld(); n=20; a=np.linspace(0,2*np.pi,n+1); pr=[(.30,0),(.33,.05),(.16,.12),(.13,.30),(.17,.36),(.46,.52),(.50,.60),(.44,.58),(.12,.47)]
    for i in range(n):
        for (r0,y0),(r1,y1) in zip(pr,pr[1:]): b.quad((r0*np.cos(a[i+1]),y0,r0*np.sin(a[i+1])),(r0*np.cos(a[i]),y0,r0*np.sin(a[i])),(r1*np.cos(a[i]),y1,r1*np.sin(a[i])),(r1*np.cos(a[i+1]),y1,r1*np.sin(a[i+1])),CLAY,9)
        b.tri((0,.53,0),(.40*np.cos(a[i+1]),.545,.40*np.sin(a[i+1])),(.40*np.cos(a[i]),.545,.40*np.sin(a[i])),(.10,.05,.02),6)
    b.cyl(0,0,.53,.66,.022,.018,(.05,.04,.03),9,6); return b
class Lamps:
    def __init__(s,e,n=100):
        s.e=e; s.m=lamp_b().mesh(e); g=Bld(); g.quad((-90,0,90),(90,0,90),(90,0,-90),(-90,0,-90),(.15,.075,.042),3); s.gnd=g.mesh(e)
        s.N=n; s.box=(0,0,60,60); s.n=256; s.tx=None; s.sd=rnd(8).random(n)
    def scene(s,P,on,T,smoke=None):
        """P: (n,2) positions, on: brightness 0..1. returns meshes, sprites, lightmap"""
        import cv2
        t=np.array([inst(p[0],0,p[1],s.sd[i]*6,1,1,1,s.sd[i],(1,1,1)) for i,p in enumerate(P)],'f4'); s.m.set_inst(t)
        L=np.zeros((s.n,s.n),np.float32); fl=.86+.09*np.sin(T*9*(1+s.sd)+s.sd*40)+.06*np.sin(T*23+s.sd*90); k=s.n/60
        for i,p in enumerate(P):
            if on[i]>.01:
                u,v=(p[0]*k+s.n/2),(p[1]*k+s.n/2)
                if 0<=u<s.n-1 and 0<=v<s.n-1: 
                    a,b=int(u),int(v); fu,fv=u-a,v-b; q=on[i]*fl[i]; L[b,a]+=q*(1-fu)*(1-fv); L[b,a+1]+=q*fu*(1-fv); L[b+1,a]+=q*(1-fu)*fv; L[b+1,a+1]+=q*fu*fv
        L=cv2.GaussianBlur(L,(0,0),3.0)*30+cv2.GaussianBlur(L,(0,0),9)*70
        if s.tx: s.tx.release()
        s.tx=s.e.tex(np.stack([L,L*0],-1)); S=[]
        for i,p in enumerate(P):
            o=on[i]*fl[i]
            if on[i]>.02:
                S.append((p[0],.62+.36*on[i],p[1],.36*(.55+.45*on[i]),5.*o,3.6*o,1.9*o,1.,2.,s.sd[i])); S.append((p[0],.95,p[1],1.5,.30*o,.13*o,.035*o,1.,0.,0.))
        if smoke is not None:
            for i,q in enumerate(smoke):
                if 0<q<2.6:
                    for j in range(4): y=q*(.55+.18*j); S.append((P[i][0]+.12*math.sin(q*2+j+i),.7+y,P[i][1],.10+.16*y,.34,.34,.38,.26*(1-q/2.6),3.,s.sd[i]+j*.1))
        return [s.m,s.gnd],np.array(S,'f4').reshape(-1,10),s.tx
class Hills:
    """Southern mountains (back, -z) falling to the plain; a road runs along +z."""
    def __init__(s,e,seed=3):
        import cv2
        s.e=e; r=rnd(seed); n=300; S=3200.; s.S=S; f=np.zeros((n,n),np.float32)
        for o,a in ((4,1.),(8,.5),(16,.27),(32,.13),(64,.06)):
            q=r.random((o+3,o+3)).astype('f4'); q=1-np.abs(q*2-1); f+=a*cv2.resize(q,(n,n),interpolation=cv2.INTER_CUBIC)
        zz=np.linspace(-S/2,S/2,n); xx=zz; X,Z=np.meshgrid(xx,zz); m=np.clip((-Z-120)/1300,0,1)**1.25; rd=s.road(Z); dr=np.abs(X-rd); val=np.clip(dr/260,0,1)**1.3
        Y=(f-.35)*620*m*(.25+.75*val)+cv2.GaussianBlur(f,(0,0),2)*9*(1-m)-6; fl=np.clip(1-dr/16,0,1); Yb=cv2.GaussianBlur(Y,(0,0),3); Y=Y*(1-fl)+Yb*fl; s.Y=Y.astype('f4'); s.n=n
        V=np.stack([X,Y,Z],-1); gy,gx=np.gradient(Y,S/(n-1)); N=np.stack([-gx,np.ones_like(Y),-gy],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
        sl=1-N[...,1]; C=np.where((sl>.23)[...,None],np.array([.27,.24,.21]),np.array([.24,.21,.13])); C=np.where((dr<7)[...,None],np.array([.30,.215,.14]),C); A=np.full(Y.shape+(1,),4/255.)
        i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[:-1,1:],i[:-1,1:],i[1:,:-1],i[1:,1:]],-1).reshape(-1); C=np.concatenate([C,A],-1)
        s.ter=Mesh(e,V.reshape(-1,3)[q],N.reshape(-1,3)[q],C.reshape(-1,4)[q])
        T=[]; 
        while len(T)<15000:
            x,z=r.uniform(-S/2,S/2),r.uniform(-S/2,S/2); d=abs(x-s.road(z)); p=np.clip((-z+150)/700,.02,1)*np.clip((d-14)/40,0,1)
            if r.random()<p: h=r.uniform(8,17); T.append(inst(x,s.h(x,z)-.4,z,r.random()*6,h*.62,h,h*.62,r.random(),(r.uniform(.7,1.25),)*3))
        T=np.array(T,'f4'); s.tr=tree(1).mesh(e,T); s.stumps=None
    def road(s,z): return 60*np.sin(np.asarray(z)*.0042)+30*np.sin(np.asarray(z)*.011+1)
    def h(s,x,z):
        u=(x/s.S+.5)*(s.n-1); v=(z/s.S+.5)*(s.n-1); a,b=int(np.clip(u,0,s.n-2)),int(np.clip(v,0,s.n-2)); fu,fv=u-a,v-b; Y=s.Y; return float((Y[b,a]*(1-fu)+Y[b,a+1]*fu)*(1-fv)+(Y[b+1,a]*(1-fu)+Y[b+1,a+1]*fu)*fv)
    def ms(s): return [s.tr,s.ter]
class Kiln:
    def __init__(s,e):
        b=sdfmesh(lambda P:np.minimum(smin(np.linalg.norm((P-[0,-.7,0])*[1,1.05,1],axis=-1)-2.75-.10*np.sin(P[...,0]*3.1+P[...,1]*2)*np.sin(P[...,2]*2.7)-.05*np.sin(P[...,0]*8+P[...,2]*7),cap(P,(0,1.7,0),(0,2.35,0),.34),.35),9.) if False else np.maximum(smin(np.linalg.norm((P-[0,-.7,0])*[1,1.05,1],axis=-1)-2.75-.10*np.sin(P[...,0]*3.1+P[...,1]*2)*np.sin(P[...,2]*2.7)-.05*np.sin(P[...,0]*8+P[...,2]*7),cap(P,(0,1.7,0),(0,2.35,0),.34),.35),-cap(P,(0,.35,1.8),(0,.35,4.),.52)),(-3.4,-.4,-3.4),(3.4,3.,3.4),.09,(.27,.185,.12)); b.cyl(0,2.05,.0,.9,.5,.4,(1.,.28,.05),8,14)
        s.k=b.mesh(e,np.array([[0,0,0,0,1,1,1,.4,1,1,1,2.4]],'f4')); l=Bld(); a=np.linspace(0,6.2832,11)
        for i in range(10): l.quad((-1,np.sin(a[i])*.13,np.cos(a[i])*.13),(1,np.sin(a[i])*.13,np.cos(a[i])*.13),(1,np.sin(a[i+1])*.13,np.cos(a[i+1])*.13),(-1,np.sin(a[i+1])*.13,np.cos(a[i+1])*.13),(.27,.18,.115),3); l.tri((1,0,0),(1,np.sin(a[i+1])*.13,np.cos(a[i+1])*.13),(1,np.sin(a[i])*.13,np.cos(a[i])*.13),(.62,.45,.27),9); l.tri((-1,0,0),(-1,np.sin(a[i])*.13,np.cos(a[i])*.13),(-1,np.sin(a[i+1])*.13,np.cos(a[i+1])*.13),(.62,.45,.27),9)
        s.log=l.mesh(e); s.pile=lambda x,z,w,h,ry=0.,q=.27:[inst(x+math.sin(ry)*(i-(w-j)/2)*q,.13+j*q*.86,z+math.cos(ry)*(i-(w-j)/2)*q,ry,1,1,1,(i*7+j*3)%11/11,(.85+.3*((i*5+j)%7)/7,)*3) for j in range(h) for i in range(w-j)]
class Studio:
    def __init__(s,e,col=(.10,.075,.06)): g=Bld(); g.quad((-60,0,60),(60,0,60),(60,0,-60),(-60,0,-60),col,9); s.g=g.mesh(e)
DUSK=dict(sunD=(-.8,.20,.42),sunC=(2.7,1.35,.62),skyC=(.20,.22,.36),gndC=(.10,.075,.06),fogC=(.40,.30,.30),fogS=(1.15,.55,.24),skyT=(.09,.13,.30),fogK=.000035,cloud=.7,night=.14,lightK=.2)
DAY=dict(sunD=(-.55,.52,.5),sunC=(2.6,2.05,1.45),skyC=(.22,.29,.42),gndC=(.12,.095,.07),fogC=(.46,.48,.52),fogS=(.85,.72,.55),skyT=(.12,.26,.50),fogK=.000028,cloud=.6)
NIGHT=dict(sunD=(.4,.55,-.5),sunC=(.10,.14,.25),skyC=(.030,.045,.095),gndC=(.02,.02,.035),fogC=(.022,.032,.065),fogS=(.03,.04,.08),skyT=(.008,.012,.035),fogK=.00005,night=1.,stars=1.,lightK=.5,winFrac=.5)
SNOWY=dict(sunD=(-.6,.36,.5),sunC=(1.35,1.12,.92),skyC=(.34,.40,.50),gndC=(.24,.25,.28),fogC=(.52,.56,.62),fogS=(.80,.72,.64),skyT=(.36,.42,.52),fogK=.00006,cloud=.4,snow=1.)
def mixd(a,b,t):
    o=dict(a); 
    for k in set(a)|set(b):
        x,y=a.get(k,DEF.get(k)),b.get(k,DEF.get(k)); 
        if isinstance(x,str) or x is None: continue
        o[k]=tuple(lerp(x,y,t)) if np.ndim(x) else x*(1-t)+y*t
    return o
def flakes(c,n,T,R=26,seed=1,sz=.035,wind=(1.2,0,.3),b=.9):
    r=rnd(seed); p=r.random((n,3)); v=r.uniform(.8,1.5,n); q=np.empty((n,3)); 
    for k,(w,o) in enumerate(((wind[0],c[0]),(-1.,c[1]),(wind[2],c[2]))): q[:,k]=((p[:,k]*2*R+T*(w if k!=1 else -1.6*v))-o+R)%(2*R)-R+o
    q[:,0]+=.3*np.sin(T*1.3+p[:,0]*40); return np.concatenate([q,np.full((n,1),sz)*(.6+.9*r.random((n,1))),np.tile([[b,b,b*1.04,.85]],(n,1)),np.tile([[1.,0.]],(n,1))],1)
