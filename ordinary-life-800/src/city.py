"""Procedural Tang Chang'an, laid out from the surveyed plan (9,721 x 8,652 m)."""
import numpy as np, cv2
from eng import *
HX,HZ=9721/2,8652/2
CW=[562,700,1032,1032,1125]; CS=[77,67,54,68,34]  # ward widths outward from the axis; street before each
def cols():
    x=0; o=[]
    for w,s in zip(CW,CS): x+=s; o.append((x,x+w)); x+=w
    return o
CO=cols(); ROWS=[]
z=-HZ+30
for d in (830,830,650,650): ROWS.append((z,z+d)); z+=d+60
for k in range(9): ROWS.append((z,z+545)); z+=545+50
IMPS=ROWS[3][1]; PALN=-HZ+20; IMPN=PALN+1492; PW=1410
WARDS=[]; MARK=[]
for sx in (-1,1):
    for ci,(a,b) in enumerate(CO):
        for ri,(z0,z1) in enumerate(ROWS):
            if ci<2 and ri<4: continue
            x0,x1=(a,b) if sx>0 else (-b,-a); r=(x0,x1,z0,z1)
            if ci==2 and ri in (4,5): MARK.append((r,sx)); continue
            if sx>0 and ci==4 and ri>=11: continue      # Qujiang park corner
            WARDS.append((*r,ci,ri))
MK={}
for sx in (-1,1): q=[r for r,s in MARK if s==sx]; MK[sx]=(q[0][0],q[0][1],q[0][2],q[1][3])
WM=MK[-1]; EM=MK[1]
def wbox(b,x0,x1,z0,z1,h,t,gates,col=EARTH,gh=0):  # walled rectangle with gaps at gates
    pass
class City:
    def __init__(s,e,seed=7):
        s.e=e; rng=np.random.default_rng(seed); H=[];TR=[];WL=[];GT=[];CN=[];chH=[];chT=[]; s.drums=[]; s.wins=[]
        def wall(x0,x1,z0,z1,h,t=3.):  # one wall segment as instance of unit box
            WL.append(inst((x0+x1)/2,0,(z0+z1)/2,0,max(x1-x0,t),h,max(z1-z0,t),rng.random()))
        def fill(x0,x1,z0,z1,dens=1.,big=1.):  # courtyard compounds
            nx=max(1,int((x1-x0)/(44*big))); nz=max(1,int((z1-z0)/(50*big))); dx,dz=(x1-x0)/nx,(z1-z0)/nz
            for i in range(nx):
                for j in range(nz):
                    if rng.random()>dens:
                        for _ in range(3): TR.append(inst(x0+dx*(i+rng.random()),0,z0+dz*(j+rng.random()),rng.random()*6,*(lambda q:(q,q*1.05,q))(rng.uniform(8,13)),rng.random(),(rng.uniform(.8,1.15),)*3))
                        continue
                    cx,cz=x0+dx*(i+.5),z0+dz*(j+.5); w,d=dx-rng.uniform(5,9),dz-rng.uniform(5,9); t=rng.uniform(.8,1.12); tn=(t,t*rng.uniform(.96,1.02),t*rng.uniform(.92,1.)); sd=rng.random()
                    if rng.random()<.22: tn=(t*2.9,t*2.2,t*1.35)  # thatch
                    hh=rng.uniform(5.2,7.4)
                    H.append(inst(cx+rng.uniform(-1,1),0,cz-d*.30,0,w*rng.uniform(.62,.86),hh,d*.27,sd,tn))
                    H.append(inst(cx,0,cz+d*.36,0,w*rng.uniform(.6,.9),hh*.8,d*.19,rng.random(),tn))
                    if rng.random()<.8: H.append(inst(cx-w*.37,0,cz+d*.04,np.pi/2,d*.42,hh*.78,w*.21,rng.random(),tn))
                    if rng.random()<.65: H.append(inst(cx+w*.37,0,cz+d*.04,-np.pi/2,d*.42,hh*.78,w*.21,rng.random(),tn))
                    if rng.random()<.6: q=rng.uniform(6,11); TR.append(inst(cx+rng.uniform(-6,6),0,cz+rng.uniform(-3,8),rng.random()*6,q,q,q,rng.random(),(rng.uniform(.75,1.2),)*3))
        def gate(x,z,ry,sc=1.): GT.append(inst(x,0,z,ry,sc,sc,sc,rng.random()))
        def ward(x0,x1,z0,z1,ns=True,mk=False):
            a,b=len(H),len(TR); cx,cz=(x0+x1)/2,(z0+z1)/2; g=9
            for zz in (z0,z1):
                if ns: wall(x0,cx-g,zz,zz,3.4); wall(cx+g,x1,zz,zz,3.4); gate(cx,zz,0 if zz==z1 else np.pi)
                else: wall(x0,x1,zz,zz,3.4)
            for xx in (x0,x1): wall(xx,xx,z0,cz-g,3.4); wall(xx,xx,cz+g,z1,3.4); gate(xx,cz,np.pi/2 if xx==x1 else -np.pi/2)
            m=8; st=8
            if mk:
                for i in range(3):
                    for j in range(3):
                        xa,xb=x0+m+(x1-x0-2*m)*i/3+st,x0+m+(x1-x0-2*m)*(i+1)/3-st; za,zb=z0+m+(z1-z0-2*m)*j/3+st,z0+m+(z1-z0-2*m)*(j+1)/3-st; fill(xa,xb,za,zb,.97,.62)
            else:
                xs=[(x0+m,cx-st),(cx+st,x1-m)] if ns else [(x0+m,cx-3),(cx+3,x1-m)]
                for xa,xb in xs:
                    for za,zb in ((z0+m,cz-st),(cz+st,z1-m)):
                        mx,mz=(xa+xb)/2,(za+zb)/2
                        for p,q in ((xa,mx-2),(mx+2,xb)):
                            for r_,t_ in ((za,mz-2),(mz+2,zb)): fill(p,q,r_,t_,.90)
            r=np.hypot(x1-x0,z1-z0)/2+20; chH.append((a,len(H)-a,(cx,0,cz),r)); chT.append((b,len(TR)-b,(cx,0,cz),r))
        for w in WARDS: ward(*w[:4],ns=w[4]>=2)
        s.nw=len(WARDS)
        for q in (WM,EM): ward(*q,mk=True)
        # palace + imperial city
        BG=[]
        def bigwall(x0,x1,z0,z1,gx=()):
            for zz in (z0,z1):
                pts=[x0]+[v for g in gx for v in (g-16,g+16)]+[x1]
                for i in range(0,len(pts),2): wall(pts[i],pts[i+1],zz,zz,10.5,14.)
                for g in gx: BG.append(inst(g,8.5,zz,0,1.9,1.9,1.9,rng.random())); WL.append(inst(g,0,zz,0,44,9.6,18,rng.random()))
            for xx in (x0,x1): wall(xx,xx,z0,z1,10.5,14.)
        bigwall(-PW,PW,PALN,IMPN,(-700,0,700)); bigwall(-PW,PW,IMPN+110,IMPS,(-700,0,700))
        a,b=len(H),len(TR)
        for i in range(-6,6):
            for j in range(6): 
                xa=i*232+10; za=IMPN+140+j*275
                if xa+90>IMPS+9e9: continue
                if abs(xa+106)<120: continue
                fill(xa+(8 if xa<0 else 26),xa+212,za,za+248,.93,1.35)
        for k,(zz,sc) in enumerate(((PALN+1180,5.2),(PALN+930,4.2),(PALN+700,4.),(PALN+470,3.4),(PALN+250,3.))): BG.append(inst(0,1.,zz,0,sc,sc*.95,sc,.5))
        for sx in (-1,1):
            for k in range(5):
                for q in (330,640,980,1230): BG.append(inst(sx*q,0,PALN+230+k*235,0,*(rng.uniform(1.9,2.7),)*3,rng.random()))
            for _ in range(260): q=rng.uniform(9,14); TR.append(inst(sx*rng.uniform(150,1370),0,PALN+rng.uniform(40,1440),0,q,q,q,rng.random()))
        chH.append((a,len(H)-a,(0,0,IMPN+950),1700)); chT.append((b,len(TR)-b,(0,0,PALN+750),1700))
        # outer wall with gates
        gx=(-CO[1][0]-300,0,CO[1][0]+300); 
        for zz,g in ((HZ-14,(-CO[1][1]-27,0,CO[1][1]+27)),(-HZ,(-2600,))):
            pts=[-HX]+[v for q in g for v in (q-20,q+20)]+[HX]
            for i in range(0,len(pts),2): wall(pts[i],pts[i+1],zz,zz,7.,12.)
            for q in g: BG.append(inst(q,7.4,zz,0,2.4 if q==0 else 1.7,2.1,2.,rng.random())); WL.append(inst(q,0,zz,0,60,8.4,17,rng.random()))
        for xx in (-HX,HX):
            g=[ROWS[2][1]+30,ROWS[5][1]+23,ROWS[8][1]+23]; pts=[-HZ]+[v for q in g for v in (q-16,q+16)]+[HZ]
            for i in range(0,len(pts),2): wall(xx,xx,pts[i],pts[i+1],7.,12.)
            for q in g: BG.append(inst(xx,7.4,q,np.pi/2,1.6,1.8,1.7,rng.random())); WL.append(inst(xx,0,q,0,17,8.4,50,rng.random()))
        # street trees along avenues
        a=len(TR); ch=[]
        for sx in (-1,1):
            for off in (58,):
                for zz in np.arange(IMPS+60,HZ-60,17): q=rng.uniform(8,12); TR.append(inst(sx*off,0,zz+rng.uniform(-3,3),rng.random()*6,q,q,q,rng.random(),(rng.uniform(.8,1.2),)*3))
        chT.append((a,len(TR)-a,(0,0,2000),2900))
        for (p,q) in CO[:4]:
            for sx in (-1,1):
                a=len(TR); xx=sx*(q+12)
                for zz in np.arange(IMPS+60,HZ-60,24): k=rng.uniform(7,10); TR.append(inst(xx,0,zz+rng.uniform(-4,4),rng.random()*6,k,k,k,rng.random(),(rng.uniform(.8,1.2),)*3))
                chT.append((a,len(TR)-a,(xx,0,2000),2900))
        # drum towers: at the palace gate, then along six main streets
        s.drums=[(0,IMPN+60)]
        for sx in (0,-1,1):
            for zz in np.linspace(IMPS+30,HZ-200,6): s.drums.append((sx*(CO[1][1]+27)+(70 if sx==0 else 0),zz))
        for sx in (-1,1):
            for zz in (ROWS[1][1]+30,ROWS[3][1]+30,ROWS[6][1]+23,ROWS[9][1]+23,ROWS[11][1]+23): s.drums.append((sx*(CO[3][1]+30),zz))
        s.H=np.array(H,'f4'); s.TR=np.array(TR,'f4'); s.WL=np.array(WL,'f4'); s.GT=np.array(GT,'f4')
        def code(A):  # tag every instance with the centre of the block it belongs to
            A[:,11]=0
            BL=[(w[0]-20,w[1]+20,w[2]-20,w[3]+20) for w in WARDS]+[(q[0]-20,q[1]+20,q[2]-20,q[3]+20) for q in (WM,EM)]+[(-PW-30,PW+30,PALN-20,IMPS+20)]
            for x0,x1,z0,z1 in BL: m=(A[:,0]>x0)&(A[:,0]<x1)&(A[:,2]>z0)&(A[:,2]<z1); A[m,11]=round((x0+x1)/20)+512+1024*(round((z0+z1)/20)+512)
            return A
        s.H,s.TR,s.WL,s.GT=map(code,(s.H,s.TR,s.WL,s.GT)); BG=code(np.array(BG,'f4'))
        sl=Bld(); sl.box(-.5,.5,-60,.0,-.5,.5,GROUND,4); s.slab=sl.mesh(e,code(np.array([inst((w[0]+w[1])/2,.0,(w[2]+w[3])/2,0,w[1]-w[0]+8,1,w[3]-w[2]+8) for w in WARDS]+[inst((q[0]+q[1])/2,0,(q[2]+q[3])/2,0,q[1]-q[0]+8,1,q[3]-q[2]+8) for q in (WM,EM)]+[inst(0,0,(PALN+IMPS)/2,0,2*PW+16,1,IMPS-PALN+16)],'f4')))
        s.house=simple_house().mesh(e,s.H,chH); s.tree=tree(0).mesh(e,s.TR,chT)
        b=Bld(); b.box(-.5,.5,0,1,-.5,.5,EARTH,2); s.wall=b.mesh(e,s.WL)
        g=Bld(); g.box(-9.5,-4.2,0,5.4,-3,3,EARTH,2); g.box(4.2,9.5,0,5.4,-3,3,EARTH,2); g.box(-4.2,4.2,4.1,5.4,-3,3,WOOD,3,True); g.add(hall(12,4.5,2.6,3,2.2,1.4,.3,True,False,True,3),0,5.4,0); s.gate=g.mesh(e,s.GT)
        s.big=hall(16,9,4.2,5,3.6,1.9,.7,True,False,True,4).mesh(e,np.array(BG,'f4')); 
        d=Bld(); d.box(-6,6,0,7,-6,6,EARTH,2); d.add(hall(8,8,3.6,3,2.8,1.6,.4,True,False,True,3),0,7,0); s.tower=d.mesh(e,np.array([inst(x,0,z,0,1,1,1,.3) for x,z in s.drums],'f4'))
        gnd=Bld(); S=26000; gnd.quad((-S,0,S),(S,0,S),(S,0,-S),(-S,0,-S),GROUND,4); s.gnd=gnd.mesh(e); s.gnd.nosh=True
        f=Bld(); f.box(-.5,.5,0,.06,-.5,.5,(1,1,1),4); FI=[]
        r2=np.random.default_rng(5)
        for _ in range(5200):
            a=r2.random()*2*np.pi; rr=r2.uniform(1.0,2.6); x=np.cos(a)*HX*rr*1.05; z=np.sin(a)*HZ*rr*1.05
            if abs(x)<HX+90 and abs(z)<HZ+90: continue
            t=[(.72,.78,.42),(.55,.72,.34),(.86,.72,.42),(.62,.56,.36)][r2.integers(4)]; FI.append(inst(round(x/170)*170,0,round(z/120)*120,0,r2.uniform(120,166),8*r2.random(),r2.uniform(80,116),0,tuple(np.array(t)*.62)))
        s.fields=f.mesh(e,np.array(FI,'f4')); s.fields.nosh=True
        s.box=(0,0,10400,9400); s.occ=None; s.meshes=[s.gnd,s.fields,s.house,s.tree,s.wall,s.gate,s.big,s.tower]
        s.maps()
    def g2m(s,x,z,n): return (np.asarray(x)-s.box[0])/s.box[2]*n+n/2,(np.asarray(z)-s.box[1])/s.box[3]*n+n/2
    def maps(s,n=3072):
        occ=np.zeros((n,n),np.float32); lit=np.zeros((n,n),np.float32); k=n/s.box[2]; kz=n/s.box[3]
        for a in s.H:
            u,v=s.g2m(a[0],a[2],n); w,d=(a[4],a[6]) if abs(np.sin(a[3]))<.5 else (a[6],a[4])
            cv2.rectangle(occ,(int(u-w*k/2),int(v-d*kz/2)),(int(u+w*k/2),int(v+d*kz/2)),1.,-1)
            if (a[7]*17.31)%1<.62: cv2.circle(lit,(int(u),int(v+d*kz*.6)),1,1.,-1)
        for a in s.WL: u,v=s.g2m(a[0],a[2],n); cv2.rectangle(occ,(int(u-a[4]*k/2),int(v-a[6]*kz/2)),(int(u+a[4]*k/2),int(v+a[6]*kz/2)),1.,-1)
        ao=np.clip(cv2.GaussianBlur(occ,(0,0),1.6)*.8+cv2.GaussianBlur(occ,(0,0),4)*.55,0,1)
        lw=cv2.GaussianBlur(lit,(0,0),1.3)*3.2+cv2.GaussianBlur(lit,(0,0),4.5)*5.
        # festival: lamps strung along every street
        fe=np.zeros((n,n),np.float32); s.fest=[]; r=np.random.default_rng(2)
        def line(x0,z0,x1,z1,sp):
            L=np.hypot(x1-x0,z1-z0)
            for q in np.arange(0,L,sp): x=x0+(x1-x0)*q/L+r.uniform(-2,2); z=z0+(z1-z0)*q/L+r.uniform(-2,2); s.fest.append((x,z)); u,v=s.g2m(x,z,n); fe[int(np.clip(v,0,n-1)),int(np.clip(u,0,n-1))]+=1
        for sx in (-1,1):
            for q in (30,60): line(sx*q,IMPS+30,sx*q,HZ-30,14)
            for i in range(4): xx=sx*(CO[i][1]+CS[i+1]/2); z0=-HZ+60 if i>1 else IMPS+30; line(xx-12,z0,xx-12,HZ-40,20); line(xx+12,z0,xx+12,HZ-40,20)
        for i in range(12):
            zz=(ROWS[i][1]+ROWS[i+1][0])/2
            if i>=3: line(-HX+40,zz-9,HX-40,zz-9,22); line(-HX+40,zz+9,HX-40,zz+9,22)
            else:
                for sx in (-1,1): line(sx*(PW+60),zz,sx*(HX-40),zz,18)
        for w in WARDS: cx,cz=(w[0]+w[1])/2,(w[2]+w[3])/2; line(w[0],cz,w[1],cz,26); line(cx,w[2],cx,w[3],26)
        s.fest=np.array(s.fest); fl=cv2.GaussianBlur(fe,(0,0),1.6)*9+cv2.GaussianBlur(fe,(0,0),6)*22
        s.lm=s.e.tex(np.stack([lw,ao,fl],-1))
        # relay arrival time (seconds): first drum at the palace, each neighbour starts .5 s after hearing one
        D=np.array(s.drums); t=np.full(len(D),1e9); t[0]=0; done=set()
        for _ in range(len(D)):
            i=min((j for j in range(len(D)) if j not in done),key=lambda j:t[j]); done.add(i); d=np.hypot(*(D-D[i]).T); c=t[i]+d/343+.5; t=np.minimum(t,c)
        s.dt=t; m=512; g=np.stack(np.meshgrid(np.arange(m)+.5,np.arange(m)+.5),-1); X=(g[...,0]/m-.5)*s.box[2]; Z=(g[...,1]/m-.5)*s.box[3]
        arr=np.min(np.stack([t[i]+np.hypot(X-D[i,0],Z-D[i,1])/343 for i in range(len(D))]),0); one=np.hypot(X-D[0,0],Z-D[0,1])/343
        s.arr=arr; s.wm=s.e.tex(arr/60); s.wm1=s.e.tex(one/60)
