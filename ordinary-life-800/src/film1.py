from sets import *; from kit import *; import city as Y; from cues import hits1; from citymap import CityMap
def make(E):
    F=Film("f1",E); T=F.tl; c=Y.City(E); st=Street(E); dr=Drum(E); su=Studio(E); fg=lambda i,h,g=0.,th=.3:Fig(E,f"{R}/assets/cut/{i}.png",h,gray=g,thick=th)
    man,lady,foreign,tray,wom2,hood,att,cloak=fg("49550",1.74),fg("54078",1.62),fg("49552",1.72,1.),fg("62925",1.7,1.),fg("62980",1.6),fg("48471",1.62,1.),fg("65100",1.68),fg("62923",1.66,1.)
    HT=hits1(T); hx=np.array([h[0] for h in HT])
    def dd(t): a=hx[hx<=t]; b=hx[hx>t]; return (t-a[-1] if len(a) else 9.),(b[0]-t if len(b) else 9.)
    cam=dict(near=6,far=42000)
    def cty(t,eye,at,P,ms=None,**k):
        k={**cam,**dict(lmap=c.lm,lbox=c.box,T=t),**P,**k}; return E.render(ms or c.meshes,eye,at,**k)
    top=lambda h,x=0,z=0:dict(eye=(x,h,z+.01),at=(x,0,z),up=(0,0,-1))
    MAP={**NIGHT,'fogK':0.,'lightK':.95,'skyC':(.055,.075,.15),'sunC':(.16,.21,.38),'vig':.4,'bloom':.6,'shR':6500,'shC':(0,0,0),'shKey':'map'}
    GOLD={**DUSK,'sunD':(-.75,.34,.45),'sunC':(2.5,1.55,.85),'fogK':.000009,'fogC':(.36,.30,.30),'cloud':.5,'night':.05,'lightK':.03}
    CM=CityMap(E,c,MAP); P2=CM.P
    def tmap(t,h=13500,x=0,z=150,**k): return CM.view(t,h,x,z,**k)
    ww=[w for w in Y.WARDS]; M0=((Y.WM[0]+Y.WM[1])/2,(Y.WM[2]+Y.WM[3])/2)
    hw=min((w for w in ww if w[0]>0),key=lambda w:abs(abs((w[0]+w[1])/2-M0[0])+abs((w[2]+w[3])/2-M0[1])-4000)); HM=((hw[0]+hw[1])/2,(hw[2]+hw[3])/2)
    sz=Y.ROWS[5][1]+25; PTH=np.array([M0,(M0[0],sz),(HM[0],sz),HM]); PL_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PTH,axis=0),axis=1))]; print("path m",PL_[-1])
    at=lambda d:np.array([np.interp(d,PL_,PTH[:,k]) for k in (0,1)])
    def pin(cv,p,l1,l2,a,col=AMBER,al="l"):
        x,y=P2(*p); cv.circ(x,y,26*(2-a),col,a*.35); cv.circ(x,y,9,col,a); dx=26 if al=="l" else -92; cv.text(l1,x+dx,y-2,34,BOLD,CREAM,a,al); cv.text(l2,x+dx,y+32,25,SANS,CREAM,a*.8,al)
    # --- drum close-up
    DL=dict(fov=34,near=.1,far=200,shR=7,shC=(0,2,0),sunD=(.75,.55,.6),sunC=(2.3,1.45,.85),skyC=(.035,.045,.08),gndC=(.02,.015,.012),fogC=(.006,.007,.012),fogS=(.02,.012,.01),skyT=(.004,.005,.01),fogK=.02,apt=14,maxc=9)
    def drum(t,u,eye=(3.3,2.7,5.6),at_=(-.1,2.45,.6),push=.5,**k):
        a,b=dd(t); q=.035*math.exp(-a*9)*math.sin(a*60); e=np.array(eye)*(1-.08*push*u)+[0,q,0]
        r=np.random.default_rng(3); n=70; L=1.262; ang=r.random(n)*6.28; rr=r.uniform(.2,1.2,n); sp=[]
        if a<1.6:
            for i in range(n): v=r.uniform(.3,1.3); sp.append((rr[i]*math.cos(ang[i]),2.55+rr[i]*math.sin(ang[i])-.5*a*a+.25*a*v,L+a*v*.8,.012+.01*r.random(),.9,.68,.42,.7*math.exp(-a*2.2),1.,0.))
        return E.render(dr.pose(a,b),e,at_,sprites=np.array(sp,'f4') if sp else None,T=t,foc=float(np.linalg.norm(e-np.array([0,2.5,1.2]))),**{**DL,**k})
    def s_c1(t,u):
        im=drum(t,u,expo=ss(0,1.2,t)); return im
    def s_c1b(t,u):
        x=lerp((-3300,330,3300),(-2500,250,2500),u); return cty(t,x,(-300,0,300),GOLD,fov=42,shR=2600,shC=(-900,0,1100),shKey="gold1",tilt=.8,foc=.50,maxc=7)
    def s_c2(t,u):
        im=drum(t,u,eye=(-1.6,2.2,5.4),at_=(.75,2.5,.7)); cv=Cv(im); n=800-int(np.sum(hx<=t)-1); cv.scrim("r",.7,.55); a=ss(T.w("c2","eight"),T.w("c2","eight")+.4,t); d=dd(t)[0]
        cv.text(f"{n}",1330,600,300+10*math.exp(-d*8),XB,CREAM,a,"c",track=-6); cv.text("BEATS LEFT",1330,672,34,BOLD,AMBER,a,"c",track=9); return im
    def street(t,eye,at_,door,P,figs=(),fov=42,**k):
        st.doors(door); k={**dict(near=.2,far=2600,shR=38,shC=(3,0,0),T=t,foc=float(np.linalg.norm(np.array(eye)-np.array(at_))),apt=5,maxc=6),**P,**k}; return E.render(st.ms(),eye,at_,fov=fov,figs=figs,**k)
    def s_c2b(t,u):
        o=1-ease(u*1.05)*.96; x=lambda i,s:(i+s*t,0)
        return street(t,(-3.5+u*1.2,1.9,20-u*3),(0,3.3,0),o,DUSK,[(man,(-2.2,0,5.6-u*2.2),{}),(wom2,(1.6,0,7.4-u*2.6),{}),(hood,(.2,0,10-u*3.),{}),(tray,(9.5-u*2,0,8.),{})])
    def s_c3(t,u):
        im=street(t,(9-u*2.,2.2,24),(6.5,2.9,0),.0,{**NIGHT,'fogK':.0006,'skyC':(.05,.07,.13),'winFrac':.8,'PL':[((0,2.8,3.2,7.),(1.4,.7,.25))]},[(cloak,(1.2,0,7.5),dict(keyC=(.35,.42,.65),ambC=(.05,.06,.1)))],fov=36)
        cv=Cv(im); cv.scrim("r",.86,.62); a=ss(.2,.9,t-T.t0("c3")); q=lambda i:ss(T.t0("c3")+.3+i*.12,T.t0("c3")+.8+i*.12,t); cv.vtext("諸犯夜者",1650,190,92,q); cv.vtext("笞二十",1520,190,92,lambda i:q(i+5),col=AMBER)
        b=ss(T.w("c3","twenty")-.1,T.w("c3","twenty")+.3,t); cv.text("20 strokes",930,440,92,SERB,CREAM,b); cv.text("for breaking curfew",934,500,38,SERI,CREAM,b*.85); cv.tag("Tang Code, article 406",ss(.6,1.2,t-T.t0("c3")),x=936,y=600); return im
    def s_c4(t,u):
        im=tmap(t,9000-900*u,-600,150); cv=Cv(im); a=ss(T.w("c4","west"),T.w("c4","west")+.4,t); b=ss(T.w("c4","home"),T.w("c4","home")+.4,t); f=ease((t-T.w("c4","home"))/1.5)
        cv.line([P2(*p) for p in PTH],AMBER,1,7,(2,16),f); pin(cv,M0,"West Market","you are here",a,al="r"); pin(cv,HM,"Home","4 km on foot",b); return im
    def s_title(t,u):
        im=cty(t,lerp((-900,900,6800),(-500,700,5900),u),(0,-200,0),{**NIGHT,'fogK':.00004},fov=44,shR=6500,shKey='map',wmap=c.wm,waveOn=.8,waveT=(t-T.t0("title"))*5.5); cv=Cv(im); title(cv,t-T.t0("title"),["The City That","Locked Its Streets"],"一日","A day in the life of a million people with one clock"); return im
    # --- the city
    def s_a1(t,u):
        im=cty(t,lerp((-1500,1500,9800),(300,5200,9000),ease(u)),(0,0,lerp([0],[350],u)[0]),{**mixd(GOLD,NIGHT,.6),'lightK':1.25,'winFrac':.8,'sunC':(.40,.27,.27),'skyC':(.055,.07,.14),'fogK':.000012,'stars':.0,'fogC':(.13,.10,.14),'skyT':(.05,.06,.14)},fov=42,shR=6500,shC=(0,0,0),shKey="gold"); cv=Cv(im); a1=ss(T.w("a1","ten")-.3,T.w("a1","ten")+.3,t); a2=ss(T.w("a1","nine",0)+.6,T.w("a1","nine",0)+1.1,t); a2=ss(T.w("a1","almost"),T.w("a1","almost")+.5,t)
        g=lambda x,z:E.proj((x,0,z))[:2]; A,B_=g(-Y.HX,Y.HZ+330),g(Y.HX,Y.HZ+330); cv.line([A,B_],AMBER,a1,4,frac=ease((t-T.w("a1","ten")+.3)/1.)); cv.text("9.7 km",(A[0]+B_[0])/2,A[1]+48,42,BOLD,CREAM,a1,"c")
        A,B_=g(Y.HX+330,Y.HZ),g(Y.HX+330,-Y.HZ); cv.line([A,B_],AMBER,a2,4,frac=ease((t-T.w("a1","almost"))/1.)); cv.text("8.7 km",min((A[0]+B_[0])/2+24,W-190),(A[1]+B_[1])/2-14,42,BOLD,CREAM,a2)
        n=ease((t-T.w("a1","around"))/1.6); cv.text(f"{int(1e6*n):,}",W/2,170,120,XB,CREAM,ss(0,.1,n),"c",track=-2); cv.text("PEOPLE, ROUGHLY",W/2,220,28,BOLD,AMBER,ss(.6,1,n),"c",track=8); return im
    DAWN={**DUSK,'sunD':(.85,.13,.25),'sunC':(1.8,.95,.5),'skyC':(.17,.20,.32),'fogC':(.33,.29,.33),'night':.5,'lightK':.35,'fogK':.000028}
    def s_a2(t,u): return cty(t,lerp((-2600,120,2300),(-2300,210,2100),u),(400,60,-900),DAWN,fov=46,shR=2600,shC=(-900,0,900),shKey="dawn",tilt=.7,foc=.52,maxc=7)
    rg=np.random.default_rng(12); STN=[(w,rg.random(),rg.random()<.5) for w in ww]
    def s_a3(t,u):
        im=tmap(t,13400-900*u,-2600,150); cv=Cv(im); t0,t1=T.t0("a3"),T.t1("a3"); f=1-ss(T.e("a3")-.4,T.e("a3")+.1,t)
        for w,r,b in STN:
            a=ss(0,.25,t-t0-1.1-r*4.2)*f
            if a>0:
                x,y=P2((w[0]+w[1])/2,(w[2]+w[3])/2); s=20*(1.35-.35*a); cv.circ(x+2,y+4,s,"#000000",a*.5,blur=4); cv.circ(x,y,s,"#16130f" if b else "#F1E9DB",a); cv.circ(x-s*.3,y-s*.35,s*.28,"#ffffff",a*(.18 if b else .6),blur=4)
        cv.scrim("l",.85,.55); T.quote(cv,"a3",t,120,560,54,600); q=lambda i:ss(t0+.2+i*.1,t0+.7+i*.1,t)*f; [cv.text(ch,150+(i%7)*68,290+(i//7)*84,60,KAI,CREAM if i<7 else AMBER,q(i),'c') for i,ch in enumerate('百千家似圍棋局十二街如種菜畦')]; cv.tag("Bai Juyi, “Climbing Guanyin Terrace”",ss(.8,1.4,t-t0)*f,x=124,y=900); return im
    allb=[(w[0],w[1],w[2],w[3]) for w in ww]+[Y.WM,Y.EM]; allb.sort(key=lambda r:(r[2]//200,r[0]))
    def s_a4(t,u):
        im=tmap(t,11600,0,150); cv=Cv(im); w0=T.w("a4","ward")-1.2; n=clamp((t-w0)/3.6)*len(allb)
        for i,r in enumerate(allb):
            a=clamp(n-i)
            if a>0: (x0,y0),(x1,y1)=P2(r[0],r[2]),P2(r[1],r[3]); cv.rect(x0+1,y0+1,x1-x0-2,y1-y0-2,AMBER if r not in (Y.WM,Y.EM) else GREEN,.30+.6*math.exp(-(n-i)*.25),r=2); cv.rect(x0+1,y0+1,x1-x0-2,y1-y0-2,CREAM,.5*a,r=2,stroke=1.5)
        cv.scrim("l",.6,.3); a=ss(w0,w0+.3,t); cv.text(f"{int(round(n))}",56,562,132,XB,CREAM,a,track=-4); cv.text("WALLED WARDS",60,606,26,BOLD,AMBER,a,track=4); cv.text("including two markets",60,642,25,SER,CREAM,a*.8); return im
    zw=min(ww,key=lambda w:abs(w[0]+1200)+abs(w[2]-900)); zc=((zw[0]+zw[1])/2,(zw[2]+zw[3])/2); hb=(zc[0],zc[1],(zw[1]-zw[0])/2+4,(zw[3]-zw[2])/2+4)
    def s_a5(t,u):
        e=ease(u*1.1); im=cty(t,lerp((zc[0]-300,4200,zc[1]+3600),(zc[0]-420,380,zc[1]+640),e),(zc[0],0,zc[1]+60),GOLD,fov=38,shR=1100,shC=(zc[0],0,zc[1]),shKey="z",hiOn=ss(.15,.45,u)*.85,hiBox=hb); cv=Cv(im); a=ss(T.w("a5","own"),T.w("a5","own")+.5,t); f=ease((t-T.w("a5","own"))/2.2)
        q=[E.proj((x,3.6,z))[:2] for x,z in ((zw[0],zw[3]),(zw[1],zw[3]),(zw[1],zw[2]),(zw[0],zw[2]),(zw[0],zw[3]))]; cv.line(q,AMBER,a,5,frac=f)
        g=ss(T.w("a5","gate")-.2,T.w("a5","gate")+.2,t)
        for x,z in ((zc[0],zw[3]),(zc[0],zw[2]),(zw[0],zc[1]),(zw[1],zc[1])): p=E.proj((x,14,z)); cv.circ(p[0],p[1],16+10*(1-g),AMBER,g,stroke=4); cv.text("gate",p[0],p[1]-30,28,BOLD,CREAM,g,"c")
        return im
    def s_a6(t,u):
        im=cty(t,lerp((zc[0]-420,380,zc[1]+640),(zc[0]+150,300,zc[1]+560),u),(zc[0]+130*u,0,zc[1]+60-40*u),GOLD,fov=38,shR=1100,shC=(zc[0],0,zc[1]),shKey="z",hiOn=.85,hiBox=hb); cv=Cv(im); cv.scrim("t",.75,.45); a=ss(T.w("a6","million"),T.w("a6","million")+.3,t); b=ss(T.w("a6","hundred"),T.w("a6","hundred")+.3,t); d=ss(T.w("a6","nine"),T.w("a6","nine")+.35,t)
        cv.text("1,000,000",440,190,88,XB,CREAM,a,"c",track=-1); cv.text("÷ 110",970,190,88,XB,CREAM,b,"c",track=-1); cv.text("≈ 9,000",1460,190,88,XB,AMBER,d,"c",track=-1); cv.text("people in the city",440,236,28,SER,CREAM,a*.8,"c"); cv.text("wards",1000,236,28,SER,CREAM,b*.8,"c"); cv.text("people behind each wall",1460,236,28,SER,CREAM,d*.8,"c"); return im
    gates=[(x,z) for w in ww for x,z in (((w[0]+w[1])/2,w[3]),((w[0]+w[1])/2,w[2]),(w[0],(w[2]+w[3])/2),(w[1],(w[2]+w[3])/2))]
    def s_a7(t,u):
        P=mixd(DUSK,NIGHT,ease(u*1.2)); im=cty(t,lerp((-900,1500,4900),(-700,1300,4300),u),(0,0,900),P,fov=44,shR=0); cv=Cv(im); a=ss(T.w("a7","lock"),T.w("a7","lock")+.12,t); g=math.exp(-max(0,t-T.w("a7","lock"))*1.5)
        for x,z in gates:
            p=E.proj((x,6,z))
            if p[2]>0 and -20<p[0]<W+20 and -20<p[1]<H+20: r=clamp(9000/p[2],1.2,7); cv.circ(p[0],p[1],r*(1+1.6*g),RED,a*(.6+.4*g)); cv.circ(p[0],p[1],r*3.5,RED,a*g*.35,blur=6)
        return im
    # --- sound
    STU=dict(near=.1,far=100,sunC=(.75,.58,.42),skyC=(.05,.05,.07),gndC=(.02,.02,.02),fogC=(.018,.014,.013),fogS=(.03,.02,.018),skyT=(.01,.01,.012),fogK=.05)
    crowd=[(hood,-3.6,-1.2),(man,-2.35,.2),(lady,-1.15,-.5),(att,.1,.5),(wom2,1.3,-.4),(tray,2.5,.3),(foreign,3.75,-.8)]
    def s_b1(t,u):
        im=E.render([su.g],(-1.1+2.2*u,1.5,7.6),(-.1+.3*u,.92,0),fov=33,figs=[(g,(x,0,z),dict(ry=.10*math.sin(i*2+t*.5),rimC=(.5,.4,.32))) for i,(g,x,z) in enumerate(crowd)],T=t,foc=7.4,apt=9,maxc=7,**STU); cv=Cv(im); a=ss(T.t0("b1")+1,T.t0("b1")+2,t); cv.tag("Tang tomb figurines, 7th–8th c.  The Met, New York",a*(1-ss(T.t1("b1")-1,T.t1("b1"),t))); return im
    def s_b2(t,u): return drum(t,u,eye=(2.4,1.0,5.2),at_=(-.1,2.6,.4),push=1.)
    D0=c.drums[0]; far=(Y.HX-150,Y.HZ-150)
    def s_b3(t,u):
        s=T.t0("b3"); w1=T.w("b3","takes")-1.2; dur=T.w("b3","get",0)-w1+1.; k=clamp((t-w1)/dur); d=math.hypot(far[0]-D0[0],far[1]-D0[1]); im=tmap(t,13200,-1500,150,wave=1,waveT=k*d/343 if k>0 else -1,waveW=1.8,expo=.8); cv=Cv(im); p,q=P2(*D0),P2(*far); a=ss(s+.2,s+.6,t)
        cv.circ(*p,12,AMBER,a); cv.text("palace drum",p[0],p[1]-26,28,BOLD,CREAM,a,"c"); b=ss(T.w("b3","far"),T.w("b3","far")+.4,t); cv.circ(*q,10,CREAM,b,stroke=3); cv.line([p,q],CREAM,b*.7,3,(4,12)); cv.text(f"{d/1000:.1f} km",(p[0]+q[0])/2+30,(p[1]+q[1])/2-14,34,BOLD,CREAM,b)
        cv.scrim("l",.7,.4); z=ss(w1,w1+.3,t); cv.text(f"{k*d/343:0.0f}",430,600,240,XB,CREAM,z,"r",track=-6); cv.text("seconds",455,600,44,SER,CREAM,z); cv.text("at 343 metres per second",104,660,28,SER,CREAM,z*.8); return im
    def s_b4(t,u):
        im=tmap(t,13200,0,150,expo=.5); cv=Cv(im); cv.dim(.45); s=T.t0("b4"); x0,x1,y0,y1=260,1660,860,230; a=ss(s,s+.5,t); X=lambda m:x0+(x1-x0)*math.log2(m)/13.2; Yy=lambda d:y0-(y0-y1)*d/130
        cv.line([(x0,y0),(x1+40,y0)],CREAM,a*.6,2); cv.text("LOUDNESS OF ONE DRUM",x0-34,y1-104,28,BOLD,AMBER,a,track=5); cv.text("each step: twice as far away, 6 decibels quieter",x0-34,y1-66,28,SER,CREAM,a*.8)
        n=14; w0=T.w("b4","start"); wm=T.w("b4","forty")
        for i in range(n):
            m=2**i if i<13 else 8600; k=ss(w0+(wm-w0)*i/(n-1)-.2,w0+(wm-w0)*i/(n-1)+.25,t); d=120-20*math.log10(m); xx=X(m); hh=(y0-Yy(d))*k; last=i==n-1; cv.rect(xx-34,y0-hh,68,hh,AMBER if i==0 else (BLUE if last else CREAM),.95 if i==0 or last else .28,r=3)
            if i in (0,4,7,10,13): cv.text(f"{m:,} m" if m<1000 else f"{m/1000:.1f} km",xx,y0+40,25,SANS,CREAM,k*.85,"c")
        v=ss(T.w("b4","concert")-.2,T.w("b4","concert")+.3,t); cv.text("120 dB",x0-34,Yy(120)-20,46,BOLD,AMBER,v); cv.text("a rock concert",x0+138,Yy(120)-20,28,SER,CREAM,v*.85); v=ss(wm-.2,wm+.3,t); cv.text("40 dB",x1+34,Yy(41)-112,46,BOLD,BLUE,v,"r"); cv.text("a refrigerator",x1+34,Yy(41)-76,28,SER,CREAM,v*.85,"r"); return im
    def s_b5(t,u):
        im=tmap(t,13200,0,150,expo=.5); cv=Cv(im); cv.dim(.45); s=T.t0("b5"); a=ss(s+.2,s+.8,t); b=ss(T.w("b5","twice"),T.w("b5","twice")+.7,t); f=ss(T.w("b5","four"),T.w("b5","four")+.3,t)
        cv.circ(620,560,130*a,AMBER,a,stroke=5); cv.circ(620,560,130*a,AMBER,a*.14); cv.circ(1230,560,130+130*b,AMBER,b,stroke=5); cv.circ(1230,560,130+130*b,AMBER,b*.14)
        for q,(x,n) in enumerate(((620,1),(1230,4))):
            for i in range(n):
                aa=a if q==0 else f; ox=(i%2-.5)*66 if n==4 else 0; oy=(i//2-.5)*66 if n==4 else 0; cv.circ(x+ox,560+oy,24,CREAM,aa); cv.circ(x+ox,560+oy,24,"#6b1f12",aa,stroke=6)
        cv.text("1 drum",620,880,38,BOLD,CREAM,a,"c"); cv.text("4 drums, for twice the reach",1230,880,38,BOLD,CREAM,f,"c"); return im
    def s_b6(t,u):
        im=drum(t,u,eye=(-2.2,3.0,5.0),at_=(1.2,2.45,.6),expo=.7); cv=Cv(im); cv.scrim("r",.88,.72); q=lambda i:ss(T.t0("b7")-.3+i*.17,T.t0("b7")+.2+i*.17,t); o=1-ss(T.e("b7")-.3,T.e("b7"),t); cv.vtext("鼓自內發",1790,170,84,lambda i:q(i)*o); cv.vtext("諸街鼓承振",1670,170,84,lambda i:q(i+6)*o,col=AMBER); T.quote(cv,"b7",t,1150,430,58,470); cv.tag("New History of the Tang, chapter 49",ss(T.t0("b7"),T.t0("b7")+.6,t)*o,x=1154,y=800); return im
    DT=c.dt; DR=c.drums
    def relay(cv,wt,a=1.,r=9,off=None):
        for i,(d,tt) in enumerate(zip(DR,DT)):
            x,y=P2(*d); k=wt-tt; on=ss(0,.15,k); g=math.exp(-max(k,0)*1.2) if k>0 else 0
            if off is not None: on*=off(i); g=0
            cv.circ(x,y,r,CREAM,a*.5,stroke=2); cv.circ(x,y,r*(1+1.2*g),AMBER,a*on); cv.circ(x,y,r*4,AMBER,a*g*.5,blur=12)
    def s_b8(t,u):
        s=T.t0("b8"); k=clamp((t-T.w("b8","one"))/(T.t1("b8")-T.w("b8","one"))); wt=k*9.; e=ease(u); im=tmap(t,lerp([6200],[9400],e)[0],lerp([-100],[0],e)[0],lerp([-1200],[-200],e)[0],wave=2,waveT=wt if k>0 else -1,waveW=1.2,expo=.8); cv=Cv(im); relay(cv,wt if k>0 else -1,ss(s,s+.5,t),13)
        a=ss(s+.4,s+.8,t)*(1-ss(s+5,s+6,t)); p=P2(*D0); cv.text("palace gate",p[0]+34,p[1]+10,30,BOLD,CREAM,a); return im
    def s_b9(t,u):
        w0=T.t0("b9")+.3; k=clamp((t-w0)/(T.w("b9","seconds",0,True)-w0)); wt=k*c.arr.max(); im=tmap(t,13200,-1500,150,wave=2,waveT=wt,waveW=2.4,expo=.8); cv=Cv(im); relay(cv,wt); cv.scrim("l",.7,.4); cv.text(f"{wt:0.0f}",430,480,240,XB,CREAM,1,"r",track=-6); cv.text("seconds",455,480,44,SER,CREAM); cv.text("by drum",104,540,30,BOLD,AMBER)
        g=ss(T.w("b9","galloping"),T.w("b9","galloping")+.4,t); cv.text("13",430,800,190,XB,CREAM,g*.75,"r",track=-4); cv.text("minutes",455,800,44,SER,CREAM,g*.75); cv.text("by horse",104,860,30,BOLD,BLUE,g); return im
    def s_b10(t,u): return cty(t,lerp((-500,800,6400),(300,1500,7400),u),(0,0,0),{**NIGHT,'fogK':.00003},fov=42,shR=6500,shKey='map',wmap=c.wm,waveOn=1.,waveT=8+u*30,waveW=30.)
    # --- 800 beats
    def dots(cv,x,y,n,left,cols=40,sp=21,r=7,a=1.):
        for i in range(n): on=i<left; cv.circ(x+(i%cols)*sp,y+(i//cols)*sp,r if on else r*.6,AMBER if on else CREAM,a*(1. if on else .16))
    def s_d1(t,u):
        im=drum(t,u,eye=(3.6,2.2,4.6),at_=(-.6,2.5,.5)); return im
    def s_d2(t,u):
        im=tmap(t,13200,0,150,expo=.4); cv=Cv(im); cv.dim(.5); a=ss(T.t0("d2"),T.t0("d2")+.3,t); b=ss(T.w("d2","eight"),T.w("d2","eight")+.5,t); cv.circ(300,540,14,AMBER,a); cv.text("1 beat",300,620,44,BOLD,CREAM,a,"c"); cv.text("tells you the time",300,662,30,SERI,CREAM,a*.85,"c")
        n=int(800*ease((t-T.w("d2","eight"))/1.2)); 
        for i in range(n): cv.circ(700+(i%40)*25,330+(i//40)*25,8,AMBER,.95)
        cv.text("800 beats",700,270,44,BOLD,CREAM,b); cv.text("give you a head start",960,270,34,SERI,CREAM,ss(T.w("d2","head"),T.w("d2","head")+.3,t)*.9); return im
    def walk(t,u,mode):
        im=tmap(t,8600-250*u,-2300,-100,expo=.8); cv=Cv(im); cv.line([P2(*p) for p in PTH],CREAM,.55,6,(2,15)); pin(cv,M0,"West Market","",1,al="r"); pin(cv,HM,"Home","4 km",1); s=T.t0(mode); lim=None; cv.scrim("l",.72,.36); cv.scrim("b",.5,.25)
        if mode=="d3": d=0; iv="1 beat per second"; a=ss(T.w("d3","one"),T.w("d3","one")+.4,t); n=800; clk=0; lab=a
        elif mode=="d4": w=T.t0("d4"); k=ease((t-w-.3)/(T.w("d4","metres")-w)); d=1200*k; clk=800*k; n=800*(1-k); iv="1 beat per second"; a=lab=1
        elif mode=="d5": w=T.w("d5","slow"); k=ease((t-w)/(T.w("d5","kilometres")-w)); z=ss(T.w("d5","get",1)-.2,T.w("d5","seconds"),t); d=2400*k+1600*z; clk=1600*k+1067*z; n=800*(1-k) if z<=0 else 0; iv="1 beat every 2 seconds" if z<.05 else "1 beat every 3.3 seconds"; a=lab=1
        if d>0: q=np.linspace(0,d,60); cv.line([P2(*at(v)) for v in q],AMBER,1,9)
        x,y=P2(*at(d)); cv.circ(x,y,40,AMBER,.35,blur=14); cv.circ(x,y,15,CREAM); cv.circ(x,y,9,AMBER); 
        if d>60: cv.text(f"{d/1000:.1f} km",x,y+62,40,BOLD,CREAM,1,"c")
        cv.text(f"{int(clk//60)}:{int(clk%60):02d}",96,470,150,XB,CREAM,a,track=-3); cv.text(iv,100,524,31,SER,CREAM,lab); 
        for i in range(800): on=i<n; cv.circ(104+(i%40)*11.5,580+(i//40)*11.5,3.8 if on else 2.2,AMBER if on else CREAM,a*(1. if on else .2))
        cv.text("walking 1.5 m/s",100,850,27,SER,CREAM,a*.7); return im
    def s_d6(t,u):
        o=max(0.,.55-.62*ease(u*1.35)); return street(t,(-2.2,1.65,13.5-1.2*u),(.2,2.2,0),o,mixd(DUSK,NIGHT,.45+.35*u),[(man,(.3,0,6.4-.5*u),dict(keyC=(.9,.65,.5)))],fov=40,shKey=None)
    # --- dawn
    def s_e1(t,u):
        im=cty(t,lerp((-2500,240,2300),(-1900,330,2100),u),(300,60,-700),mixd(NIGHT,DAWN,ease(u)),fov=46,shR=2600,shC=(-900,0,900)); cv=Cv(im); cv.scrim("l",.6,.55); w=T.w("e1","three"); n=int(3000*clamp((t-w)/2.6)); a=ss(w-.1,w+.2,t)*(1-ss(T.t1("e1")-.6,T.t1("e1"),t))
        cv.text(f"{n:,}",140,300,190,XB,CREAM,a,track=-5); cv.text("BEATS AT DAWN",146,376,30,BOLD,AMBER,a,track=6)
        for i in range(0,n,1): cv.circ(150+(i%100)*8.2,424+(i//100)*8.2,2.6,AMBER,a*.9)
        return im
    def s_e2(t,u):
        k=ease((t-T.t0("e2"))/(T.t1("e2")-T.t0("e2")+.3)); P=mixd(NIGHT,{**DAY,'sunD':(.7,.2,.5),'sunC':(1.7,1.2,.85)},.25+.65*k); im=street(t,(-9+2*u,2.6,19),(2.2,2.9,0),1.,P,[(lady,(-1.8,0,6.5),{}),(wom2,(.2,0,7.4),{}),(foreign,(8.6,0,6.0),{})],sat=k*1.15,shKey=None); cv=Cv(im); cv.scrim("r",.75,.5); q=lambda i:ss(T.t0("e2")+.2+i*.3,T.t0("e2")+.7+i*.3,t); cv.vtext("辨色而止",1690,180,104,q); T.quote(cv,"e2",t,1180,470,54,420); cv.tag("New History of the Tang, ch. 49",q(2),x=1184,y=760); return im
    PD={**NIGHT,'fogK':.0035,'skyC':(.065,.09,.155),'sunC':(.14,.18,.30),'fogC':(.035,.05,.09),'winFrac':.12,'PL':[((15.3,2.1,4.9,5.5),(3.2,1.7,.6)),((20.6,2.0,3.2,5.),(3.6,1.2,.3))]}
    def fires(t): f=.9+.1*math.sin(t*11)+.05*math.sin(t*23); return np.array([(15.2,1.62,4.7,.15,6*f,4.4*f,2.2*f,1,2,.3),(15.2,1.75,4.7,1.2,.42*f,.20*f,.06,1,0,0),(20.6,1.75,3.,1.1,.75*f,.24*f,.05,1,0,0)]+[(20.6+.25*math.sin(i*2.1+t),1.7+((t*.35+i*.13)%1.3)*1.3,3.0,.16+.4*((t*.35+i*.13)%1.3),.20,.17,.16,.20*(1-((t*.35+i*.13)%1.3)/1.3),3,i*.17) for i in range(9)],'f4')
    def s_e3(t,u): z=16-7.6*ease(u*1.05); return street(t,(-8.5+2*u,1.7,17-1.5*u),(2.5,2.4,2),0.,PD,[(man,(9.-7.6*ease(u*1.05),0,9.5-3*u),dict(keyC=(.42,.42,.55),ambC=(.06,.075,.12),keyD=(.8,.2,.3)))],sprites=fires(t),fov=42)
    def shop(t,eye,look_,**k): return street(t,eye,look_,0.,PD,[(foreign,(17.75,.25,3.3),dict(keyC=(1.9,1.0,.42),keyD=(.7,.0,.5),ambC=(.05,.06,.09),ry=.1*math.sin(t*.8))),(man,(13.7,0,6.7),dict(keyC=(1.5,.8,.34),keyD=(.6,.1,-.1),ambC=(.05,.065,.11),ry=.08*math.sin(t*.6+1)))],sprites=fires(t),**k)
    def s_e4(t,u): return shop(t,lerp((8.2,1.9,14.5),(11.2,1.7,12.2),ease(u)),(16.9,1.55,3.),fov=38,apt=8,maxc=8)
    def s_e5(t,u):
        im=shop(t,lerp((20.5,1.6,10.5),(19.2,1.55,9.4),u),(16.4,1.45,3.5),fov=36,apt=9,maxc=9); cv=Cv(im); cv.tag("Shen Jiji, “The Tale of Miss Ren”, 781",ss(T.t0("e5")+.3,T.t0("e5")+.9,t)); return im
    # --- fine print
    def bars(cv,a):
        for i in range(13): x=75+i*148; cv.rect(x-13,-10,26,H+20,"#0a0908",a); cv.rect(x-11,-10,5,H+20,"#5a3a24",a*.55)
    def s_g1(t,u):
        im=cty(t,lerp((-1700,230,2500),(-1400,230,2350),u),(-300,20,300),NIGHT,fov=44,shR=2200,shC=(-700,0,1000),shKey="n1"); cv=Cv(im); a=ss(T.w("g1","prison")-.2,T.w("g1","prison")+.25,t)*(1-ss(T.w("g1","not")-.1,T.w("g1","not")+.5,t)); bars(cv,a); return im
    def s_g2(t,u):
        im=street(t,(-1.5+u,1.8,15),(0,2.6,0),.0,{**NIGHT,'winFrac':.9,'fogK':.0008,'skyC':(.05,.07,.13),'PL':[((0,2.8,3.,7.),(1.2,.6,.2))]},fov=40); cv=Cv(im); cv.dim(.35); cv.scrim("l",.7,.7); q=lambda i:ss(T.t0("g2")-.2+i*.13,T.t0("g2")+.3+i*.13,t); o=1-ss(T.e("g2")-.3,T.e("g2"),t); cv.vtext("若坊內行者",300,180,96,lambda i:q(i)*o); cv.vtext("不拘此律",170,180,96,lambda i:q(i+6)*o,col=AMBER); T.quote(cv,"g2",t,470,440,62,820); cv.tag("Tang Code with Commentary, article 406",q(3)*o,x=474,y=720); return im
    def s_g3(t,u):
        k=ss(T.w("g3","locked",1)-.2,T.w("g3","locked",1)+.8,t); im=tmap(t,9800-500*u,0,500,expo=1.15); cv=Cv(im); 
        if k>0:
            lay=skia.Surface(W,H); cc=lay.getCanvas(); cc.clear(C(RED,.42*k)); pb=skia.Paint(BlendMode=skia.BlendMode.kClear)
            for r in allb: (x0,y0),(x1,y1)=P2(r[0],r[2]),P2(r[1],r[3]); cc.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),pb)
            (x0,y0),(x1,y1)=P2(-Y.PW,Y.PALN),P2(Y.PW,Y.IMPS); cc.drawRect(skia.Rect.MakeLTRB(x0,y0,x1,y1),pb); cc.drawRect(skia.Rect.MakeLTRB(*P2(Y.CO[4][0]-10,Y.ROWS[11][0]-20),W,H),pb); (x0,y0),(x1,y1)=P2(-Y.HX,-Y.HZ),P2(Y.HX,Y.HZ); cv.c.save(); cv.c.clipRect(skia.Rect.MakeLTRB(x0,y0,x1,y1)); cv.c.drawImage(lay.makeImageSnapshot(),0,0); cv.c.restore()
        cv.text("streets: closed",W/2,H-60,40,BOLD,CREAM,k,"c",sh=1.); return im
    ln=[(lady,-1.6,-34),(man,1.2,-37),(tray,3.6,-24),(hood,-3.8,-27),(att,-1.2,-52),(wom2,2.0,-60)]
    LN={**NIGHT,'winFrac':.95,'fogK':.0045,'fogC':(.03,.034,.06),'skyC':(.055,.07,.12),'warmC':(1.,.55,.22)}
    def s_g4(t,u):
        z=-9-7*u; pl=[((-5,2.6,-24,7.),(1.6,.8,.3)),((5,2.6,-36,8.),(1.6,.8,.3)),((-5,2.6,-52,9.),(1.5,.75,.28)),((5,2.6,-68,10.),(1.4,.7,.26))]; sp=[]
        for i,(p,_) in enumerate(pl): sp+=[(p[0],2.9,p[2],.30,5.,1.5,.35,1,0,0),(p[0],2.9,p[2],2.2,.35,.13,.03,1,0,0),(p[0],2.9,p[2],.17,1.8,.75,.25,1,1,0)]
        st.doors(1.); im=E.render(st.ms(),(.4,1.8,z),(-.2,1.9,z-30),fov=46,near=.2,far=900,figs=[(g,(x+.25*math.sin(t*.3+i),0,zz),dict(keyC=(1.3,.75,.36),keyD=(.5*(-1)**i,.3,.3),ambC=(.05,.06,.1))) for i,(g,x,zz) in enumerate(ln)],sprites=np.array(sp,'f4'),T=t,foc=22,apt=6,maxc=7,spFog=.004,**{**LN,'PL':pl}); return im
    def s_g5(t,u):
        w1,w2=T.w("g5","takes"),T.w("g5","drums"); k=ease((t-w1)/3.2)*(1-ease((t-w2)/2.2)); d=ease((t-w2)/2.6); P=mixd({**NIGHT,'stars':0.,'lightK':.75,'fogK':.00001},{**DAWN,'cloud':0.,'fogK':.00002},d); ms=[c.slab]+[m for m in c.meshes if m not in (c.gnd,c.fields,c.tower)]
        dark=(.006,.008,.016); return cty(t,lerp((-2600,4700,8300),(-1700,5600,8800),u),(0,-200,350),P,ms=ms+([c.gnd] if k<.002 else []),fov=42,expl=.42*k,**({'fogC':tuple(lerp(dark,P['fogC'],d)),'skyT':tuple(lerp(dark,P['skyT'],d))}))
    # --- lantern festival
    MOON=(.25,.42,-1.)
    def s_h1(t,u):
        im=E.render([],(0,2,0),(1.2*1,2+1.95-.3*u,-4.6),fov=26,T=t,**{**NIGHT,'moon':1.,'moonD':MOON,'expo':ss(0,.8,t-T.t0("h1"))}); return im
    LANT=c.fest; lr=np.random.default_rng(9); lz=lr.random((len(LANT),3))
    def lan(eye,R0,rad,t,size=1.,hmax=9.):
        d=np.hypot(LANT[:,0]-eye[0],LANT[:,1]-eye[2]); r=np.hypot(LANT[:,0],LANT[:,1]+2700); m=(d<R0)&(r<rad); q=LANT[m]; z=lz[m]; n=len(q)
        if n>9000: m2=lr.permutation(n)[:9000]; q,z=q[m2],z[m2]; n=9000
        o=np.zeros((n,10),'f4'); o[:,0]=q[:,0]; o[:,2]=q[:,1]; o[:,1]=3.2+z[:,0]*hmax*.5; o[:,3]=size*(1.1+z[:,1]); f=.9+.1*np.sin(t*4+z[:,2]*50); o[:,4]=2.4*f; o[:,5]=(.85+.5*z[:,1])*f; o[:,6]=.22*f; o[:,7]=1; return o
    FEST={**NIGHT,'moon':1.,'moonD':MOON,'lightK':1.05,'winFrac':.95,'fogK':.00003,'bloom':.95}
    def s_h2(t,u):
        w=T.w("h2","left"); rad=max(0.,(t-T.w("h2","lantern"))*1150); e=lerp((-900,700,5200),(-500,900,5600),u); return cty(t,e,(0,-260,0),FEST,fov=46,shR=0,festR=max(rad,.01),sprites=lan(e,9000,rad,t,4.2),far=42000)
    rf=np.random.default_rng(31).random((420,4))
    def avenue(t,u,t0,mode):
        z=3600-(t-T.t0("h3"))*52; e=np.array([6*math.sin(t*.2),13+7*ss(T.t0("h4"),T.e("h4"),t),z]); sp=lan(e,1500,1e9,t,.55); q=rf; zz=z-20-((q[:,0]*520+(t*9))%520); s2=np.zeros((420,10),'f4'); s2[:,0]=(q[:,1]-.5)*120; s2[:,1]=4+q[:,2]*46+3*np.sin(t*.4+q[:,3]*20); s2[:,2]=zz; s2[:,3]=.42+.3*q[:,3]; s2[:,4]=4.2; s2[:,5]=1.9; s2[:,6]=.5; s2[:,7]=1; s3=s2.copy(); s3[:,3]*=4.; s3[:,4:7]*=.09; im=cty(t,e,(0,20,z-300),FEST,fov=52,near=1.,festR=1e6,sprites=np.vstack([sp,s2,s3]),far=20000)
        cv=Cv(im); cv.scrim("b",.72,.5); i=mode; o=1-ss(T.e(i)-.3,T.e(i),t); ql=lambda k:ss(T.t0(i)+.1+k*.16,T.t0(i)+.6+k*.16,t)*o; Z={"h3":("火樹銀花合","星橋鐵鎖開"),"h4":("金吾不禁夜","玉漏莫相催")}[i]; cv.vtext(Z[0],1770,150,84,ql); cv.vtext(Z[1],1650,150,84,lambda k:ql(k+6),col=AMBER); T.quote(cv,i,t,140,850,58,1240); cv.tag("Su Weidao, “The Fifteenth Night”, c. 705",ql(2),x=144,y=1010); return im
    def s_h5(t,u): e=lerp((1500,420,4300),(900,1500,6300),ease(u)); return cty(t,e,(150,-60,-300),FEST,fov=46,festR=1e6,sprites=lan(e,9500,1e9,t,4.2),shR=0)
    def s_i1(t,u):
        im=tmap(t,11600+400*u,0,150,expo=1.); cv=Cv(im); r=np.random.default_rng(4); a=ss(T.w("i1","doors"),T.w("i1","doors")+.3,t); s0=T.w("i1","doors")
        for w in ww:
            for _ in range(5):
                sd=r.integers(4); f=r.uniform(.12,.88); dly=r.uniform(0,3.4); p=((w[0]+(w[1]-w[0])*f,w[2+sd]) if sd<2 else (w[sd-2],w[2]+(w[3]-w[2])*f)); k=ss(s0+dly,s0+dly+.3,t); x,y=P2(*p); cv.circ(x,y,4.5+5*(1-k),GREEN,k)
        o=T.w("i1","one"); n=len(DR); relay(cv,99,1.,12,off=lambda i:1-ss(o+.1+(n-1-i)*.085,o+.45+(n-1-i)*.085,t)); return im
    def s_i2(t,u):
        w=T.w("i2","drum",0)-.9
        if t<w: k=clamp((t-T.t0("i2"))/(w-T.t0("i2"))); return cty(t,lerp((-3000,420,3000),(-2300,300,2500),k),(-200,20,0),DAWN,fov=44,shR=2600,shC=(-900,0,900),shKey="dawn",tilt=.7,foc=.52,maxc=7)
        im=drum(t,clamp((t-w)/8),eye=(.4,2.6,8.2),at_=(0,2.4,0)); cv=Cv(im); t1=T.t1("i2")
        sources(cv,t,t1+.9,["Tang Code with Commentary (唐律疏議), article 406  ·  New History of the Tang (新唐書), ch. 49","Compendium of the Six Ministries (唐六典)  ·  City plan after modern archaeological survey","Shen Jiji, Tale of Miss Ren (任氏傳), 781  ·  Bai Juyi  ·  Su Weidao","Figurines: The Metropolitan Museum of Art, Open Access","Drum tempo is unrecorded; the relay timing is our simulation (343 m/s, 0.5 s reaction).","Figures and city are reconstructions. Voices are synthetic."]); 
        f=1-ss(T.end-.7,T.end-.05,t); cv.dim(1-f) if f<1 else None; return im
    S=F.shot; b=lambda i:T.t0(i)
    S(0,T.w("c1","live")-.35,s_c1); S(T.w("c1","live")-.35,T.w("c1","somewhere")+.2,s_c1b,.5); S(T.w("c1","somewhere")+.2,T.w("c2","when")-.1,lambda t,u:s_c2(t,u) ); S(T.w("c2","when")-.1,b("c3")-.1,s_c2b); S(b("c3")-.1,b("c4")-.15,s_c3); S(b("c4")-.15,b("title"),s_c4,.4); S(b("title"),b("a1"),s_title)
    S(b("a1"),b("a2")-.1,s_a1,.6); S(b("a2")-.1,b("a3")-.2,s_a2,.5); S(b("a3")-.2,b("a4")-.1,s_a3,.5); S(b("a4")-.1,b("a5"),s_a4); S(b("a5"),b("a6"),s_a5,.5); S(b("a6"),b("a7"),s_a6); S(b("a7"),b("b1"),s_a7,.5)
    S(b("b1"),b("b2")-.1,s_b1,.4); S(b("b2")-.1,b("b3")-.1,s_b2); S(b("b3")-.1,b("b4")-.1,s_b3); S(b("b4")-.1,b("b5")-.1,s_b4,.4); S(b("b5")-.1,b("b6")-.1,s_b5); S(b("b6")-.1,b("b8")-.1,s_b6); S(b("b8")-.1,b("b9")-.1,s_b8,.4); S(b("b9")-.1,b("b10")-.1,s_b9); S(b("b10")-.1,b("d1"),s_b10,.5)
    S(b("d1"),b("d2")-.1,s_d1); S(b("d2")-.1,b("d3")-.1,s_d2); S(b("d3")-.1,b("d4")-.1,lambda t,u:walk(t,u/3,"d3"),.4); S(b("d4")-.1,b("d5")-.1,lambda t,u:walk(t,.33+u/3,"d4")); S(b("d5")-.1,b("d6")-.1,lambda t,u:walk(t,.66+u/3,"d5")); S(b("d6")-.1,b("e1"),s_d6)
    S(b("e1"),b("e2")-.2,s_e1,.6); S(b("e2")-.2,b("e3")-.1,s_e2,.4); S(b("e3")-.1,b("e4")-.1,s_e3,.4); S(b("e4")-.1,b("e5")-.1,s_e4); S(b("e5")-.1,b("g1"),s_e5)
    S(b("g1"),b("g2")-.25,s_g1,.5); S(b("g2")-.25,b("g3")-.1,s_g2,.3); S(b("g3")-.1,b("g4")-.1,s_g3); S(b("g4")-.1,b("g5")-.1,s_g4); S(b("g5")-.1,b("h1")-.3,s_g5,.4)
    S(b("h1")-.3,b("h2"),s_h1); S(b("h2"),b("h3")-.1,s_h2,.6); S(b("h3")-.1,b("h4")-.05,lambda t,u:avenue(t,u,0,"h3"),.5); S(b("h4")-.05,b("h5"),lambda t,u:avenue(t,u,0,"h4")); S(b("h5"),b("i1")-.2,s_h5,.6); S(b("i1")-.2,b("i2")-.1,s_i1,.6); S(b("i2")-.1,T.end+1,s_i2,.5)
    return F
if __name__=="__main__": run(make)
