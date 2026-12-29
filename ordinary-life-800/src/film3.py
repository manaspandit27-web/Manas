from cart import *; from kit import *; import city as Y
AGE=[0,1,5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95,101]
def surv(x,a1=.400,b1=1.074,a2=.008,a3=2.01e-4,b3=.083): x=np.asarray(x,float); return np.exp(-a1/b1*(1-np.exp(-b1*x))-a2*x-a3/b3*(np.exp(b3*x)-1))
QQ=np.linspace(0,101,40000); SS=surv(QQ); DEATH=np.array([QQ[np.searchsorted(-SS,-(1-(i+.5)/100))] for i in range(100)])  # age at death of 100 people, ascending
def make(E):
    F=Film("f3",E); T=F.tl; S=F.shot; b=lambda i:T.t0(i); w=T.w; _={}
    def lazy(k,f):
        if k not in _: _[k]=f()
        return _[k]
    LP=lazy("lp",lambda:Lamps(E)); stu=lambda:lazy("u",lambda:Studio(E)); street=lambda:lazy("s",lambda:Street(E)); hills=lambda:lazy("h",lambda:Hills(E))
    fig=lambda i,h,g=0.,th=.3,flip=False,im=None:lazy(("f",i,h,flip),lambda:Fig(E,f"{R}/assets/cut/{i}.png",h,gray=g,thick=th,flip=flip))
    rg=np.random.default_rng(21); PERM=rg.permutation(100)  # which lamp position gets which death age
    GR=np.array([((i%10-4.5)*2.0,(i//10-4.5)*2.0) for i in range(100)]); D=np.empty(100); D[PERM]=DEATH
    STAG=rg.random(100)
    LK=dict(near=.2,far=300,lightK=1.,sunC=(.045,.055,.09),sunD=(.3,.8,-.4),skyC=(.020,.024,.042),gndC=(.01,.01,.012),fogC=(.004,.004,.008),fogS=(.004,.004,.008),skyT=(.002,.002,.004),fogK=.010,bloom=.8,shR=16,shC=(0,0,0))
    def lamps(t,P,on,eye,at_,smoke=None,fov=40,**k):
        m,sp,lm=LP.scene(P,on,t,smoke); return E.render(m,eye,at_,fov=fov,sprites=sp if len(sp) else None,lmap=lm,lbox=LP.box,T=t,**{**LK,**dict(foc=float(np.linalg.norm(np.array(eye,float)-np.array(at_))),apt=10,maxc=8),**k})
    # clock: age as a function of time
    K=[(w("a4","year")-.35,0.),(w("a5","gone",0),1.),(w("a6","five")-.3,1.),(w("a7","third")+.2,5.),(w("a8","ten")-.35,5.),(w("a8","ten")+.25,10.),(w("a8","fifteen")+.25,15.),(w("a8","twenty")+.3,20.),(w("a10","thirty")-.4,29.),(w("a10","thirty")+.2,30.),(w("a10","forty")+.2,40.),(w("a10","fifty")+.2,50.),(w("a10","sixty")+.2,60.),(w("a10","seventy")+.2,70.),(w("a10","eighty")+.3,80.),(T.t1("a10")+.7,97.)]
    KT=[k[0] for k in K]; KA=[k[1] for k in K]; age=lambda t:float(np.interp(t,KT,KA))
    TD=np.interp(D,KA+[] if all(np.diff(KA)>0) else np.array(KA)+np.arange(len(KA))*1e-6,KT)  # moment each lamp goes out
    TD=TD+0*STAG
    def state(t):
        on=np.array([1-ss(TD[i]-.05,TD[i]+.35,t) for i in range(100)]); sm=t-TD-.15; return on,sm
    n_on=lambda t:int(np.sum(TD>t))
    # ------------ cold open
    crowd=[("48471",1.62,1.,-3.4,-1.2),("49550",1.74,0.,-2.2,.1),("54078",1.62,0.,-1.05,-.5),("65100",1.68,0.,.1,.5),("62980",1.6,0.,1.25,-.4),("62925",1.7,1.,2.4,.3),("56152",1.6,0.,3.7,-.6)]
    STU=dict(near=.1,far=100,sunC=(.75,.58,.42),skyC=(.05,.05,.07),gndC=(.02,.02,.02),fogC=(.018,.014,.013),fogS=(.03,.02,.018),skyT=(.01,.01,.012),fogK=.05)
    def studio(t,eye,at_,figs=(),ms=(),fov=32,**k): return E.render([stu().g]+list(ms),eye,at_,fov=fov,figs=figs,T=t,**{**STU,**dict(foc=float(np.linalg.norm(np.array(eye,float)-np.array(at_))),apt=8,maxc=7),**k})
    def s_c1(t,u):
        im=studio(t,(-1.2+1.8*u,1.5,7.5),(-.1,.95,0),[(fig(i,h,g),(x,0,z),dict(rimC=(.5,.4,.32))) for i,h,g,x,z in crowd],fov=33,expo=ss(0,1,t)); cv=Cv(im); a=ss(w("c1","thirty")-.1,w("c1","thirty")+.25,t); cv.dim(.45*a); cv.text("30",W/2,640,380,XB,CREAM,a,"c",track=-10); cv.text("AVERAGE LIFE, YEARS",W/2,720,34,BOLD,AMBER,ss(w("c1","thirty")+.2,w("c1","thirty")+.6,t),"c",track=8); return im
    def s_c2(t,u):
        fd=lambda x0:1.; figs=[]; ks=[(w("c2","twenty")),(w("c2","twenty",1)),(w("c2","thirty")),(w("c2","elder")-.3)]
        k=clamp((t-w("c2","goodbyes"))/2.5)
        for j,(i,h,g,x,z) in enumerate(crowd): figs.append((fig(i,h,g),(x,0,z-1.5*k*(j!=3)),dict(rimC=(.5,.4,.32),fade=1.,dark=1-.93*ss(0,1,clamp(k*2.2-j*.16))*(j!=3))))
        im=studio(t,lerp((.6,1.5,7.0),(.2,1.35,4.6),ease(u)),(.05,.98,0),figs,fov=33); cv=Cv(im); L=[(w("c2","twenty"),"28"),(w("c2","twenty",1),"29"),(w("c2","thirty"),"35")]; cv.scrim("r",.9*ss(L[0][0]-.4,L[0][0],t),.5)
        for i,(q,n) in enumerate(L): a=ss(q,q+.15,t)*(1-(ss(L[i+1][0]-.1,L[i+1][0],t) if i<2 else 0)); cv.text(n,1600,620,260,XB,CREAM,a,"c",track=-6)
        cv.text("village elder?",1600,700,50,SERI,AMBER,ss(w("c2","village"),w("c2","village")+.4,t),"c"); return im
    def s_c3(t,u):
        im=lamps(t,GR,np.where(D>30,1.,0.)*ss(w("c3","safest")-1.6,w("c3","safest"),t)+.0,lerp((3,3.0,15),(1,3.3,13),u),(0,.6,0)); cv=Cv(im); x=w("c3","completely"); a=1-ss(w("c3","thirty")-.5,w("c3","thirty"),t); cv.text("30 = old",W/2,600,170,SERB,CREAM,a*ss(b("c3"),b("c3")+.3,t),"c"); cv.line([(W/2-420,560),(W/2+420,530)],RED,a,16,frac=ease((t-x)/.35)); return im
    def s_c4(t,u):
        k=clamp((t-w("c4","hundred")+.5)/1.8); on=np.array([ss(i/100,i/100+.12,k*1.12) for i in STAG]); return lamps(t,GR,on,lerp((-2.,5.5,18.5),(0,6.2,17.),u),(0,.4,0))
    def s_title(t,u): im=lamps(t,GR,np.ones(100),lerp((5.5,2.2,14.5),(4.0,2.0,13.),u),(.0,.7,0),apt=16,maxc=13); cv=Cv(im); title(cv,t-b("title"),["Almost Nobody","Died at Thirty"],"一生","How to misread the most famous number in history","人生"); return im
    # ------------ 100 lamps
    HI=(0,14.5,18.5); 
    def hud(cv,t,a=1.):
        ag=age(t); cv.scrim("l",.62*a,.34); cv.text("AGE",110,300,28,BOLD,AMBER,a,track=6); cv.text(f"{int(ag+1e-3)}",102,450,170,XB,CREAM,a,track=-5); cv.text("STILL ALIVE",110,600,28,BOLD,AMBER,a,track=6); cv.text(f"{n_on(t)}",102,750,170,XB,CREAM,a,track=-5); cv.text("of 100",110,800,32,SER,CREAM,a*.8)
    CX=(-3.6,0)
    def cam(t):
        k=ease((t-b("a3")-1)/4.); k2=ease((t-w("a9","make"))/5.); k3=ease((t-w("a10","thirty")+1.)/3.); e=lerp((-1,6.2,17.2),(-3.0,14.,18.4),k); e=lerp(e,(-2.2,8.5,18.8),k2); e=lerp(e,(-3.2,14.6,18.2),k3); a=lerp((0,.4,0),(-3.0,-.4,.8),k); return e,a
    def s_a(t,u):
        on,sm=state(t); e,a=cam(t); im=lamps(t,GR,on,e,a,sm); cv=Cv(im); q=b("a4")
        if t<b("a2")-.0: z=ss(w("a1","hundred")-.1,w("a1","hundred")+.3,t)*(1-ss(b("a2")-.5,b("a2")-.1,t)); cv.scrim("b",.6*z,.3); cv.text("100 lamps, 100 children",W/2,H-90,52,SERI,CREAM,z,"c")
        z=ss(w("a2","sweden")-.3,w("a2","sweden")+.2,t)*(1-ss(b("a3")-.2,b("a3")+.3,t)); cv.scrim("b",.85*z,.42); cv.text("Sweden, 1751–59",150,870,76,SERB,CREAM,z); cv.text("life expectancy about 35 years",154,925,38,SER,CREAM,ss(w("a2","life")-.1,w("a2","life")+.4,t)*z); cv.tag("Siler model fit: Gurven & Kaplan, 2007",z,x=154,y=990)
        z=ss(b("a3")+.3,b("a3")+.8,t)*(1-ss(w("a3","use")-.2,w("a3","use")+.3,t)); cv.scrim("b",.7*z,.34); cv.text("not China, but the same shape",W/2,H-110,56,SERI,CREAM,z,"c")
        if t>q-1.2: hud(cv,t,ss(q-1.2,q-.4,t))
        return im
    # ------------ histogram
    BIN=np.minimum(D//5,19).astype(int); HP=np.zeros((100,2)); cnt={}
    for i in np.argsort(D): j=cnt.get(BIN[i],0); cnt[BIN[i]]=j+1; HP[i]=((BIN[i]-9.5)*1.32,8.6-j*.82)
    CNT=[cnt.get(k,0) for k in range(20)]; print("bins",CNT)
    def hist(t,P,on,k=1.,**kw): return lamps(t,P,on,lerp((-3.2,14.6,18.2),(0,46,5.8),k),lerp((-3.0,-.4,.8),(0,0,-3.2),k),fov=40,**{**dict(apt=5,maxc=5,fogK=.010*(1-k)+.0015*k),**kw})
    def axis(cv,a,lab=True):
        p=[E.proj(((x/5-9.5-.5)*1.32,0,9.7)) for x in range(0,101,10)]; cv.line([(p[0][0],p[0][1]-14),(p[-1][0],p[-1][1]-14)],CREAM,a*.7,3)
        for x,q in zip(range(0,101,10),p): cv.text(str(x),q[0],q[1]+34,32,SANS,CREAM,a*.9,"c")
        cv.text("AGE AT DEATH",W/2,p[0][1]+80,26,BOLD,AMBER,a,"c",track=6)
    def s_b(t,u):
        t0=b("b1"); k=np.array([ease((t-t0-.5-STAG[i]*1.6)/2.2) for i in range(100)]); P=GR*(1-k[:,None])+HP*k[:,None]; kc=ease((t-t0)/3.6); on=np.array([ss(0,1,clamp((t-t0-.2-STAG[i]*1.2)/.7)) for i in range(100)]); f=np.ones(100)
        hl=ss(w("b2","tower")-.2,w("b2","tower")+.2,t)*(1-ss(w("b2","long")-.3,w("b2","long")+.1,t)); hr=ss(w("b2","long")-.3,w("b2","long")+.1,t)*(1-ss(b("b3"),b("b3")+.6,t)); young=BIN<=1; f=1-.86*hl*(~young)-.86*hr*(BIN<8)
        im=hist(t,P,on*f,kc); cv=Cv(im); axis(cv,ss(t0+2.6,t0+3.4,t)); pj=lambda ag,z:E.proj(((ag/5-10)*1.32,0,z))
        z=ss(w("b2","peak")-.2,w("b2","peak")+.3,t)*(1-ss(b("b3"),b("b3")+.4,t)); q=pj(70,1.5); cv.text("peak near 70",q[0],q[1]-10,40,BOLD,CREAM,z,"c")
        w1=w("b4","there"); a=ss(w1-.1,w1+.2,t)
        if a>0:
            q0=pj(35,9.7); q1=pj(35,-3.5); cv.line([(q0[0],q0[1]-14),(q1[0],q1[1])],AMBER,a,6,frac=ease((t-w1)/.5)); z=ss(w1+.2,w1+.6,t); cv.text("average: 35",q1[0],q1[1]-26,54,XB,AMBER,z,"c")
        z=ss(w("b4","half")-.2,w("b4","half")+.3,t)*(1-ss(b("b5")-.1,b("b5")+.4,t)); q=pj(35,-3.5); cv.text("deaths at exactly 30: about ½ of one person in 100",q[0],q[1]+34,34,SERI,CREAM,z,"c")
        z=ss(w("b5","mountain",0)-.1,w("b5","mountain",0)+.3,t); z2=ss(w("b5","mountain",1)-.1,w("b5","mountain",1)+.3,t); z3=ss(w("b5","valley")-.1,w("b5","valley")+.3,t); q=pj(5,-19); q=pj(11,-14); cv.text("mountain",q[0],q[1],46,SERI,CREAM,z); q=pj(70,2); cv.text("mountain",q[0],q[1]-20,46,SERI,CREAM,z2,"c"); q=pj(35,5.2); cv.text("valley",q[0]+16,q[1],46,SERI,AMBER,z3); return im
    # ------------ die
    def die_v(): # icosphere-ish 100 facets: golden-spiral points, facets drawn by hull
        from scipy.spatial import ConvexHull
        i=np.arange(100)+.5; ph=np.arccos(1-2*i/100); th=np.pi*(1+5**.5)*i; return np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],-1)
    def die_mesh():
        """100 flat facets: the polytope whose face normals are 100 evenly spread directions."""
        from scipy.spatial import HalfspaceIntersection,ConvexHull
        N=die_v(); hs=HalfspaceIntersection(np.hstack([N,-np.ones((100,1))]),np.zeros(3)); V=hs.intersections; B=Bld()
        for k in range(100):
            f=[v for v in V if abs(v@N[k]-1)<1e-6]; f=np.unique(np.round(f,7),axis=0); c=f.mean(0); u=f[0]-c; u/=np.linalg.norm(u); vv=np.cross(N[k],u); o=np.argsort([math.atan2((p-c)@vv,(p-c)@u) for p in f]); f=f[o]; col=(.55,.05,.03) if k==37 else (.50,.42,.31)
            for i in range(len(f)): p,q=f[i],f[(i+1)%len(f)]; B.tri(tuple(c),tuple(p),tuple(q),col,9)
            for i in range(len(f)): # dark seams
                p,q=f[i]*1.001,f[(i+1)%len(f)]*1.001; pi=p+(c-p)*.07; qi=q+(c-q)*.07; B.quad(tuple(pi*1.001),tuple(p*1.001),tuple(q*1.001),tuple(qi*1.001),(.10,.07,.05),9)
        return B
    DN=die_v()
    def die(t,ax,ang,pos,s):
        B=lazy("db",die_mesh); M=lazy("dm",lambda:B.mesh(E)); V=lazy("dv",lambda:(np.array(B.v,'f4'),np.array(B.n,'f4'),np.array(B.c,'f4'))); a=np.array(ax,float); a/=np.linalg.norm(a); Kx=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); Q=np.eye(3)+math.sin(ang)*Kx+(1-math.cos(ang))*(Kx@Kx); M.vb.write(np.hstack([V[0]@Q.T*s+np.array(pos),V[1]@Q.T,V[2]]).astype('f4').tobytes()); return M
    CST=dict(sunC=(2.3,1.75,1.25),sunD=(-.5,.75,.6),skyC=(.11,.12,.16),shR=5,shC=(0,1,0),fogK=.03)
    def s_d1(t,u):
        im=hist(t,HP,np.ones(100)*np.where(BIN<=1,1-.93*ss(w("d1","babies")-.8,w("d1","babies")+.3,t),1.),1.); cv=Cv(im); axis(cv,1); z=ss(w("d1","ancient")-.1,w("d1","ancient")+.3,t); cv.scrim("t",.6*z,.35); q="“Ancient people lived just as long as us.”"; cv.text(q,W/2+60,200,60,SERI,CREAM,z,"c"); wd=width(q,SERI,60); cv.line([(W/2+60-wd/2,184),(W/2+60+wd/2,184)],RED,ss(0,.1,t-w("d1","wrong")+.1),9,frac=ease((t-w("d1","wrong")+.1)/.4)); return im
    def roll(t,t0,n=3): # bouncing roll settling after t0
        q=max(0,t-t0); d=1.7; k=clamp(q/d); return k,abs(math.sin(k*math.pi*2.6))*(1-k)**1.5*1.5,(1-(1-k)**2.2)*11.
    def s_d2(t,u):
        im0=w("d2","one")
        if t<w("d2","die")-.6:
            im=hist(t,HP,np.where(BIN==6,1.,.16),1.); cv=Cv(im); axis(cv,1); q=E.proj(((32.5/5-10)*1.32,0,5.4)); a=ss(im0-.1,im0+.3,t); cv.text("about 1%",q[0],q[1]-46,72,XB,CREAM,a,"c"); cv.text("chance of dying in the year you are 30",q[0],q[1]-4,32,SER,CREAM,a,"c"); return im
        t0=w("d2","roll")-1.; k,h,a=roll(t,t0); pre=clamp((t-w("d2","die")+.6)/2.); ang=2.2+pre*.6+a; im=studio(t,lerp((.5,2.3,5.6),(.2,2.1,4.7),u),(0,.95,0),(),[die(t,(.35,.3,1),ang,(-1.1+2.2*0,1.02+h,0),1.)],fov=36,**CST); cv=Cv(im); cv.scrim("r",.6,.45); z=ss(w("d2","hundred"),w("d2","hundred")+.3,t); cv.text("100",1320,470,200,XB,CREAM,z,track=-5); cv.text("sides. One of them kills you.",1328,530,38,SER,CREAM,z); cv.text("Roll again every birthday.",1328,600,38,SERI,AMBER,ss(w("d2","birthday"),w("d2","birthday")+.4,t)); return im
    def s_d3(t,u):
        k,h,a=roll(t,b("d3")-.2); im=studio(t,(.2-.3*u,2.0,4.6),(0,.95,0),(),[die(t,(1,.2,.5),5.+a,(-1.1,1.02+h,0),1.)],fov=36,**CST); cv=Cv(im); cv.scrim("r",.8,.55)
        for i,(wd,l) in enumerate((("infected","an infected tooth"),("bad","a bad harvest"),("difficult","a difficult birth"))): z=ss(w("d3",wd)-.1,w("d3",wd)+.3,t)*(1-ss(w("d3","rich")-.4,w("d3","rich"),t)); cv.text(l,1180,430+i*92,62,SERI,CREAM,z)
        z=ss(w("d3","thousand")-.2,w("d3","thousand")+.2,t); cv.text("1,000",1100,500,210,XB,GREEN,z,track=-6); cv.text("sides, roughly, in a rich country today",1108,585,36,SER,CREAM,z); return im
    SIB=np.array([(-3.4,0),(-2.1,.35),(-.75,-.1),(.6,.3),(1.95,-.15),(3.3,.25)])
    def s_d4(t,u):
        m0=w("d4","mother")
        if t<m0-.3:
            d=[(-2.4,.9),(-.9,-.7),(.6,.5),(2.1,-.5)]; q=[w("d4","rolling"),w("d4","husband"),w("d4","sister"),w("d4","best")]; ms=[]; B=lazy("db",die_mesh)
            def big(): # four dice in one mesh
                import copy; o=Bld(); 
                for _i in range(4): o.v+=B.v; o.n+=B.n; o.c+=B.c
                return o.mesh(E)
            M=lazy("d4m",big); V=lazy("d4v",lambda:(np.array(B.v),np.array(B.n),np.array(B.c))); buf=[]
            for i in range(4):
                k,h,a=roll(t,q[i]-.5); c,s_=math.cos(a*.9+i),math.sin(a*.9+i); Q=np.array([[c,-s_,0],[s_,c,0],[0,0,1]])@np.array([[1,0,0],[0,math.cos(i+a*.5),-math.sin(i+a*.5)],[0,math.sin(i+a*.5),math.cos(i+a*.5)]]); vis=t>q[i]-.55; buf.append(np.hstack([V[0]@Q.T*.62+np.array([d[i][0],.64+h if vis else -60,d[i][1]]),V[1]@Q.T,V[2]]))
            M.vb.write(np.vstack(buf).astype('f4').tobytes()); im=studio(t,(-.3+.5*u,2.7,7.2),(0,.6,0),(),[M],fov=36,**{**CST,'shR':6}); cv=Cv(im)
            for i,(l,wd) in enumerate((("you",0),("your husband",1),("your sister",2),("your best friend",3))): x=E.proj((d[i][0],0.,d[i][1]+.75)); cv.text(l,x[0],x[1]+34,34,SERI,CREAM,ss(q[i]-.1,q[i]+.3,t),"c")
            return im
        return six(t,u,False)
    def six(t,u,after):
        z=w("d4","six",1)-1.; f5=ss(w("d4","five")-.3,w("d4","five")+.2,t); on=np.array([ss(w("d4","six")-.5+i*.13,w("d4","six")-.1+i*.13,t) for i in range(6)]); sm=np.full(6,-1.); 
        if after: td=b("d5")+.9; on[3]*=1-ss(td,td+.4,t); sm[3]=t-td-.1
        P=np.vstack([SIB*1.0,np.tile([[0,-200.]],(94,1))]); im=lamps(t,P,np.r_[on,np.zeros(94)],lerp((-1.2,2.4,9.4),(.6,2.1,8.2),ease((t-w("d4","mother"))/12)),(0,.95 if not after else .9,0),np.r_[sm,np.full(94,-1.)],apt=12,maxc=9); cv=Cv(im); cv.scrim("t",.7,.45)
        if not after: cv.text("5%",W/2,270,210,XB,CREAM,f5,"c",track=-5); cv.text("chance that all six reach fifteen",W/2,335,42,SER,CREAM,f5,"c")
        else: z=ss(b("d5")+.3,b("d5")+.8,t); cv.text("19 in 20",W/2,250,150,XB,CREAM,z,"c",track=-4); cv.text("families lose at least one",W/2,315,42,SER,CREAM,z,"c")
        return im
    # ------------ Han Yu
    han=lambda:fig("49198",1.86,1.); NT={**NIGHT}
    DKR=dict(sunC=(.10,.12,.20),skyC=(.022,.027,.05),gndC=(.01,.01,.012),fogC=(.008,.008,.014),fogS=(.02,.016,.018),skyT=(.004,.005,.012),fogK=.03)
    def letter(t,eye,at_,figs,a=1.,ms=(),fov=32,cand=(-.75,.55),**k): # one figure by one lamp
        P=np.vstack([[cand],np.tile([[0,-200.]],(99,1))]); m,sp,lm=LP.scene(P,np.r_[a,np.zeros(99)],t); y=0.
        return E.render(m,eye,at_,fov=fov,figs=figs,sprites=sp if len(sp) else None,lmap=lm,lbox=LP.box,T=t,**{**LK,**DKR,**dict(foc=float(np.linalg.norm(np.array(eye,float)-np.array(at_))),apt=11,maxc=9),**k})
    FL=lambda t:.92+.06*math.sin(t*9)+.04*math.sin(t*21)
    HK=lambda t,kk=1.:dict(keyC=tuple(np.array((1.25,.68,.30))*FL(t)*kk),keyD=(-.75,-.12,.5),ambC=(.05,.055,.09),rimC=(.12,.15,.26))
    def s_e1(t,u):
        im=letter(t,lerp((-.3,1.35,5.0),(.1,1.3,4.5),u),(.75,.95,0),[(han(),(0,0,0),HK(t))]); cv=Cv(im); cv.scrim("r",.5,.5); a=ss(w("e1","eight")-.1,w("e1","eight")+.4,t); q=ss(w("e1","han" if any(x[0].lower().startswith("han") for x in T.b["e1"]["words"]) else "named")+.0,w("e1","named")+.7,t); cv.text("803",1180,430,170,XB,CREAM,a,track=-4); cv.text("韓愈",1184,590,110,KAIB,AMBER,q); cv.text("Han Yu",1420,580,62,SERI,CREAM,q); cv.tag("Figure of a civil official, Tang.  The Met",ss(b("e1")+3,b("e1")+3.6,t),x=1184,y=980); return im
    def paper(cv,x,y,wd,ht,a,tilt=0.,col="#D8C6A0"):
        cv.c.save(); cv.c.translate(x+wd/2,y+ht/2); cv.c.rotate(tilt); cv.c.translate(-x-wd/2,-y-ht/2); cv.rect(x+6,y+14,wd,ht,"#000000",a*.5,blur=16); cv.rect(x,y,wd,ht,col,a,r=2)
        for i in range(1,8): cv.line([(x+wd*i/8,y+14),(x+wd*i/8,y+ht-14)],"#8d5a3a",a*.28,1.5)
    def s_e2(t,u):
        im=letter(t,lerp((.4,1.3,4.6),(.2,1.3,4.2),u),(.95,.95,0),[(han(),(0,0,0),HK(t))]); cv=Cv(im); cv.scrim("r",.55,.55); a=ss(w("e2","written")-.4,w("e2","written")+.3,t); k=clamp((t-w("e2","written")+.2)/4.5); paper(cv,1090,200,640,660,a*.96,-1.5); txt="吾年未四十而視茫茫而髮蒼蒼而齒牙動搖"; 
        for i,ch in enumerate(txt): c,r=divmod(i,6); cv.text(ch,1690-40-c*160+0,310+r*102,78,KAI,"#1b120c",a*ss(i/20,i/20+.08,k),"c",sh=0)
        cv.c.restore(); return im
    def s_e3(t,u): im=letter(t,lerp((-.45,1.62,2.7),(-.35,1.62,2.35),u),(.30,1.52,0),[(han(),(0,0,0),HK(t,1.1))],fov=28); cv=Cv(im); cv.scrim("r",.75,.58); T.quote(cv,"e3",t,1080,450,62,720); cv.tag("Han Yu, “Elegy for Twelfth Nephew”, 803",ss(b("e3")+.6,b("e3")+1.2,t),x=1084,y=880); return im
    def s_e4(t,u):
        k=w("e4","nephew",1); a=1-ss(k+.1,k+.9,t); im=letter(t,lerp((-.2,1.0,5.6),(-.6,1.0,5.0),u),(.1,.85,0),[(han(),(1.05,0,-.3),{**HK(t,.35+.65*a),'keyC':tuple(np.array((1.0,.55,.25))*(.18+.82*a)*FL(t))})],a,cand=(-.75,.4)); 
        return im
    def s_e5(t,u): im=letter(t,lerp((-.9,1.05,4.6),(-.7,1.1,4.2),u),(.6,.95,0),[(han(),(.0,0,0),{**HK(t,.0),'keyC':(.16,.19,.30),'keyD':(.6,.4,.4),'rimC':(.25,.30,.46)})],0.); cv=Cv(im); cv.scrim("r",.65,.6); T.quote(cv,"e5",t,1010,400,60,780); cv.tag("Han Yu, “Elegy for Twelfth Nephew”, 803",1,x=1014,y=880); return im
    def s_e6(t,u):
        im=letter(t,(0,1.2,5.2),(0,1.2,0),[],0.); cv=Cv(im); t1=w("e6","second")-1.2; t2=w("e6","letter")-.4; a=ss(t1,t1+.6,t); c=ss(t2,t2+.6,t)
        paper(cv,300,190+30*(1-a),560,600,a,-1.2); cv.text("the messenger",580,280,36,SERI,"#5a3a22",a,"c",sh=0); cv.text("六月二日",580,480,118,KAIB,"#1b120c",ss(w("e6","second"),w("e6","second")+.4,t),"c",sh=0); cv.text("died: 6th month, day 2",580,590,40,BOLD,"#1b120c",ss(w("e6","second"),w("e6","second")+.4,t),"c",sh=0); cv.c.restore()
        paper(cv,1060,190+30*(1-c),560,600,c,1.4); cv.text("the nephew’s own letter",1340,280,36,SERI,"#5a3a22",c,"c",sh=0); z=ss(w("e6","seventeenth")-.1,w("e6","seventeenth")+.3,t); cv.text("六月十七日",1340,480,96,KAIB,"#8f1d12",z,"c",sh=0); cv.text("written: 6th month, day 17",1340,590,40,BOLD,"#8f1d12",z,"c",sh=0); cv.c.restore()
        z=ss(w("e6","seventeenth")+.8,w("e6","seventeenth")+1.3,t); cv.text("15 days after he “died”",W/2,920,60,SERB,AMBER,z,"c"); return im
    def s_e7(t,u):
        h=hills(); z=170-6*u*1.6; x=float(h.road(z)); y=h.h(x,z); P={**DUSK,'fogK':.0011,'sunC':(1.5,.75,.40),'skyC':(.09,.115,.20),'fogC':(.20,.17,.23),'gndC':(.04,.04,.05)}; g=fig("44805",2.35,0.,.22,False); return E.render(h.ms(),(x+13,y+1.6,z+7),(x-1,y+7.5,z-26),fov=44,near=.2,far=6000,figs=[(g,(x+5.5-5*u,y+.05*abs(math.sin(t*8)),z-2),dict(keyC=(.85,.50,.32),ambC=(.09,.11,.18)))],T=t,foc=14,apt=6,maxc=6,shR=60,shC=(x,y,z),**P)
    def s_e8(t,u): im=letter(t,lerp((-.6,1.1,6.),(-.6,1.15,6.8),u),(.8,.95,0),[(han(),(.0,0,0),{**HK(t,.0),'keyC':(.13,.155,.25),'keyD':(.6,.4,.4),'rimC':(.22,.27,.42)})],0.); cv=Cv(im); T.quote(cv,"e8",t,1000,430,64,760); q=lambda i:ss(b("e8")+.2+i*.15,b("e8")+.7+i*.15,t)*(1-ss(T.e("e8")-.4,T.e("e8"),t)); [cv.text(ch,1030+(i%6)*78,710+(i//6)*86,64,KAI,AMBER,q(i),"c") for i,ch in enumerate("汝病吾不知時汝歿吾不知日")]; return im
    # ------------ today
    N2=np.sort(rg.normal(76,11.5,100)); N2=np.clip(N2,20,99); N2[:7]=[0.1,.2,.4,2.5,33,48,55]; B2=np.minimum(N2//5,19).astype(int); H2=np.zeros((100,2)); cc={}; order=np.argsort(D)
    for r_,i in enumerate(order): j=cc.get(B2[r_],0); cc[B2[r_]]=j+1; H2[i]=((B2[r_]-9.5)*1.32,8.6-j*.82*.0-j*.82)
    def s_f(t,u):
        t0=w("f2","today")-.2; k=np.array([ease((t-t0-STAG[i]*1.2)/2.6) for i in range(100)]); P=HP*(1-k[:,None])+H2*k[:,None]; y=np.where(BIN<=0,1.,1-.8*ss(b("f1")+.6,b("f1")+1.4,t)*(1-ss(t0-.2,t0+.6,t))); im=hist(t,P,y,1.); cv=Cv(im); axis(cv,1); a=ss(w("f2","one")-.2,w("f2","one")+.2,t); c=ss(w("f2","one",1)-.1,w("f2","one",1)+.3,t); X=1010 if 0 else 700
        o=1-ss(b("f3")+.0,b("f3")+.5,t); cv.scrim("t",.55,.4); cv.text("1 in 3",620,220,120,XB,CREAM,a*o,"l",track=-3); cv.text("died before five, then",626,272,32,SER,CREAM,a*o); cv.text("1 in 27",1240,220,120,XB,GREEN,c*o,"l",track=-3); cv.text("worldwide today",1246,272,32,SER,CREAM,c*o)
        z=ss(w("f3","half")-.2,w("f3","half")+.3,t)*(1-ss(w("f3","didn")-.4,w("f3","didn"),t)); cv.text("about half the years we gained",620,210,60,SERB,CREAM,z); cv.text("were gained in childhood",620,280,60,SERB,GREEN,z); z=ss(w("f3","grow",1)-.4,w("f3","grow",1)+.1,t); cv.text("We learned how to grow up.",W/2+80,230,72,SERI,CREAM,z,"c"); cv.tag("UN IGME child mortality estimates. Modern curve is illustrative.",ss(t0+1.5,t0+2.,t),x=90,y=70); return im
    # ------------ gleaner
    def wheat():
        r=np.random.default_rng(5); B=Bld()
        for i in range(9):
            x,z,h,l=r.uniform(-.16,.16),r.uniform(-.16,.16),r.uniform(.80,1.05),r.uniform(-.14,.14); c=(.42,.29,.11); tube(B,(x,0,z),(x+l*.4,h*.8,z+l*.2),.007,c,7,4); tube(B,(x+l*.4,h*.8,z+l*.2),(x+l,h,z+l*.5),.021,(.52,.35,.12),7,5)
        L=[]
        for i in range(9000):
            x,z=r.uniform(-34,34),r.uniform(-60,14); 
            if abs(x-.35*math.sin(z*.3))<2.0+.02*abs(z) : continue
            q=r.uniform(.85,1.12); L.append(inst(x,0,z,r.random()*6,q*1.35,q,q*1.35,r.random(),(r.uniform(.8,1.2),)*3))
        return B.mesh(E,np.array(L,'f4'))
    def stub():
        r=np.random.default_rng(6); B=Bld(); 
        for i in range(5): x,z=r.uniform(-.12,.12),r.uniform(-.12,.12); tube(B,(x,0,z),(x+r.uniform(-.03,.03),r.uniform(.05,.12),z),.007,(.45,.33,.15),7,4)
        L=[inst(r.uniform(-3,3),0,r.uniform(-40,12),r.random()*6,1,1,1,r.random(),(r.uniform(.8,1.2),)*3) for _ in range(2600)]; return B.mesh(E,np.array(L,'f4'))
    def gnd(): q=Bld(); q.quad((-900,0,900),(900,0,900),(900,0,-900),(-900,0,-900),(.30,.215,.12),4); m=q.mesh(E); m.nosh=True; return m
    SUM=dict(sunD=(-.65,.24,-.35),sunC=(2.7,1.65,.80),skyC=(.18,.20,.27),gndC=(.10,.075,.04),fogC=(.50,.38,.27),fogS=(1.25,.75,.35),skyT=(.16,.25,.44),fogK=.0042,cloud=.6,shR=17,shC=(0,0,2))
    def field(t,eye,at_,figs,P=SUM,fov=38,**k):
        r=np.random.default_rng(9).random((70,4)); sp=np.zeros((70,10),'f4'); sp[:,0]=(r[:,0]-.5)*14+.6*np.sin(t*.3+r[:,3]*20); sp[:,1]=.5+r[:,1]*2.4+.2*np.sin(t*.5+r[:,2]*30); sp[:,2]=6-r[:,2]*14; sp[:,3]=.018; sp[:,4:7]=np.array([1.6,1.1,.5])*.5; sp[:,7]=1; return E.render([lazy("wh",wheat),lazy("st",stub),lazy("g",gnd)],eye,at_,fov=fov,near=.1,far=900,figs=figs,sprites=sp,T=t,foc=float(np.linalg.norm(np.array(eye,float)-np.array(at_))),apt=9,maxc=9,**{**P,**k})
    wom=lambda:fig("56152",1.58); WK=dict(keyC=(1.1,.78,.50),keyD=(-.7,.3,.45),ambC=(.20,.17,.15),rimC=(1.2,.75,.35))
    def s_g1(t,u): return field(t,lerp((1.7,1.5,10.5),(.9,1.4,8.6),ease(u)),(.05,1.05,0),[(wom(),(0,0,2.5),WK),(fig("62923",1.66,1.),(-.9,0,-7.5),WK),(fig("65100",1.68),(.9,0,-10.),WK)])
    def s_g2(t,u): im=field(t,lerp((-.35,1.3,5.6),(-.15,1.3,5.1),u),(.85,1.02,2.5),[(wom(),(0,0,2.5),WK)],fov=36); cv=Cv(im); cv.scrim("r",.85,.62); T.quote(cv,"g2",t,1030,330,56,760); cv.tag("Bai Juyi, “Watching the Wheat Harvest”, 807",ss(b("g2")+.8,b("g2")+1.4,t),x=1034,y=900); return im
    def s_g3(t,u):
        P=np.vstack([[(0,0)],np.tile([[0,-200.]],(99,1))]); im=lamps(t,P,np.r_[1.,np.zeros(99)],lerp((.5,1.7,5.6),(.1,1.6,4.9),u),(.95,.9,0),apt=12,maxc=9,fov=34); cv=Cv(im); a=ss(w("g3","birthday")-.2,w("g3","birthday")+.3,t); X0,X1,y=930,1780,560; cv.line([(X0,y),(X1,y)],CREAM,a*.6,4,frac=ease((t-w("g3","birthday"))/1.))
        for x,l,wd,p in ((0,"age 1","birthday",""),(.42,"15","fifteen","78%"),(1.,"60","sixty","1 in 2")):
            z=ss(w("g3",wd)-.1,w("g3",wd)+.3,t); xx=X0+(X1-X0)*x; cv.circ(xx,y,13,AMBER,z); cv.text(l,xx,y+60,38,BOLD,CREAM,z,"c"); cv.text(p,xx if x<1 else X1+40,y-44,84,XB,CREAM,z,"c" if x<1 else "r",track=-2)
        cv.text("Swedish data again, as a stand-in",X0,y+150,28,SER,CREAM,a*.6); return im
    def s_g4(t,u):
        t0=b("g4"); t1=T.t1("g4"); q=ease((t-t0)/(t1-t0+3)); rg2=np.random.default_rng(44); P=GR*1.0; tt=w("g4","dying") if 0 else w("g4","people",0); on=np.where(D>60,1.,0.)*.0+np.array([1. if d>55 else 0. for d in D]); on=on*ss(t0-.1,t0+1.2,t); c=ss(t1+.2,t1+3.,t); on=np.maximum(on,np.array([ss(STAG[i]*2.4,STAG[i]*2.4+.8,t-t1-.1) for i in range(100)])*.95)
        im=lamps(t,P,on,lerp((-1.5,2.2,14.2),(0,8.5,21.),q),(0,.5,0),apt=12,maxc=9); cv=Cv(im); sources(cv,t,t1+1.9,["Gurven & Kaplan, “Longevity Among Hunter-Gatherers”, Population and Development Review, 2007","   (Siler mortality model, Sweden 1751–59; used here as a stand-in for Tang China)","UN Inter-agency Group for Child Mortality Estimation  ·  Han Yu, “Elegy for Twelfth Nephew” (祭十二郎文), 803","Bai Juyi, “Watching the Wheat Harvest” (觀刈麥), 807  ·  translations ours","Figurines: The Metropolitan Museum of Art, Open Access.  Voices are synthetic."]); f=1-ss(T.end-.7,T.end-.05,t); cv.dim(1-f); return im
    X=.45
    S(0,b("c2"),s_c1); S(b("c2"),b("c3"),s_c2,.3); S(b("c3"),b("c4"),s_c3); S(b("c4"),b("title"),s_c4,X); S(b("title"),b("a1"),s_title,.4); S(b("a1"),b("b1"),s_a,.6); S(b("b1"),b("d1"),s_b); S(b("d1"),b("d2"),s_d1); S(b("d2"),b("d3"),s_d2); S(b("d3"),b("d4"),s_d3); S(b("d4"),b("d5"),s_d4); S(b("d5"),b("e1"),lambda t,u:six(t,u,True))
    S(b("e1"),b("e2"),s_e1,.7); S(b("e2"),b("e3"),s_e2,X); S(b("e3"),b("e4"),s_e3,X); S(b("e4"),b("e5"),s_e4,X); S(b("e5"),b("e6"),s_e5); S(b("e6"),b("e7"),s_e6,X); S(b("e7"),b("e8"),s_e7,.6); S(b("e8"),b("f1"),s_e8,.6); S(b("f1"),b("g1"),s_f,.6); S(b("g1"),b("g2"),s_g1,.7); S(b("g2"),b("g3"),s_g2,X); S(b("g3"),b("g4"),s_g3,.7); S(b("g4"),T.end+1,s_g4,.6)
    return F
if __name__=="__main__": run(make)
