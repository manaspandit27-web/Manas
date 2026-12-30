from cart import *; from kit import *; import city as Y; from citymap import CityMap
CHI="賣炭翁，伐薪燒炭南山中。滿面塵灰煙火色，兩鬢蒼蒼十指黑。賣炭得錢何所營？身上衣裳口中食。可憐身上衣正單，心憂炭賤願天寒。夜來城外一尺雪，曉駕炭車輾冰轍。牛困人飢日已高，市南門外泥中歇。翩翩兩騎來是誰？黃衣使者白衫兒。手把文書口稱敕，迴車叱牛牽向北。一車炭，千餘斤，宮使驅將惜不得。半匹紅紗一丈綾，繫向牛頭充炭直。"
def make(E):
    F=Film("f2",E); T=F.tl; S=F.shot; b=lambda i:T.t0(i); w=T.w
    _={}; lazy=lambda k,f:_.setdefault(k,None) or _.__setitem__(k,f()) or _[k]
    city=lambda:lazy("c",lambda:Y.City(E)); street=lambda:lazy("s",lambda:Street(E)); hills=lambda:lazy("h",lambda:Hills(E)); kiln=lambda:lazy("k",lambda:Kiln(E)); stu=lambda:lazy("u",lambda:Studio(E)); cart=lambda:lazy("ct",lambda:Cart(E)); wcart=lambda:lazy("wc",lambda:Cart(E,"wood")); dk=lambda:lazy("dk",lambda:donkey().mesh(E))
    fig=lambda i,h,g=0.,th=.3,flip=False:lazy(("f",i,h,flip),lambda:Fig(E,f"{R}/assets/cut/{i}.png",h,gray=g,thick=th,flip=flip))
    old=lambda:fig("65100",1.68); farmer=lambda:fig("62923",1.66,1.); punch=lambda:fig("62928",1.68,1.); agent=lambda:fig("49550",1.74); r1=lambda f=False:fig("44805",2.35,0.,.22,f); r2=lambda f=False:fig("42124",2.42,0.,.22,f)
    SN={**SNOWY,'sunC':(1.05,.86,.70),'skyC':(.24,.29,.38),'gndC':(.15,.16,.19),'fogK':.0022,'fogC':(.40,.45,.53),'fogS':(.62,.58,.56),'skyT':(.27,.33,.44)}
    COLD={**SN,'sunC':(.42,.45,.55),'skyC':(.17,.215,.32),'gndC':(.10,.11,.14),'fogC':(.15,.185,.27),'fogS':(.24,.24,.30),'skyT':(.09,.12,.20),'night':.75}
    CUTK=dict(keyC=(.72,.74,.84),keyD=(-.4,.5,.6),ambC=(.18,.21,.29))
    def gate(t,eye,at_,figs=(),ms=(),fov=40,door=1.,P=SN,snow=1500,wind=(1.6,0,.4),foc=None,**k):
        st=street(); st.doors(door); e=np.array(eye,float); return E.render(st.ms(False)+list(ms),e,at_,fov=fov,near=.15,far=2500,figs=figs,sprites=flakes(tuple(e+np.array(at_))if 0 else tuple((e*.55+np.array(at_)*.45)),snow,t,R=15,sz=.022,wind=wind) if snow else None,shR=22,shC=(at_[0],0,6),foc=foc or float(np.linalg.norm(e-np.array(at_))),T=t,**{**dict(apt=6,maxc=7),**P,**k})
    STU=dict(near=.1,far=100,sunC=(.85,.66,.48),sunD=(-.5,.7,.6),skyC=(.05,.05,.07),gndC=(.02,.02,.02),fogC=(.018,.014,.013),fogS=(.03,.02,.018),skyT=(.01,.01,.012),fogK=.05)
    CST={**STU,'sunC':(2.6,2.0,1.45),'skyC':(.13,.14,.18),'shR':6,'shC':(0,1,0),'fogK':.03}
    def studio(t,eye,at_,figs=(),ms=(),fov=32,P=STU,**k): return E.render([stu().g]+list(ms),eye,at_,fov=fov,figs=figs,T=t,**{**dict(foc=float(np.linalg.norm(np.array(eye,float)-np.array(at_))),apt=7,maxc=7),**P,**k})
    # city plates
    WIN={**SNOWY,'fogK':0.,'bloom':.4,'shR':6500,'shC':(0,0,0),'skyC':(.20,.26,.36),'sunC':(.95,.80,.66),'gndC':(.16,.17,.2)}
    cam=dict(near=6,far=42000)
    def cty(t,eye,at_,P,**k): c=city(); return E.render(c.meshes,eye,at_,**{**cam,**dict(lmap=c.lm,lbox=c.box,T=t),**P,**k})
    def cm(k="map"): c=city(); return lazy("cm"+k,lambda:CityMap(E,c,WIN if k=="snow" else {**NIGHT,'fogK':0.,'lightK':.95,'skyC':(.055,.075,.15),'sunC':(.16,.21,.38),'bloom':.6,'shR':6500,'shC':(0,0,0)},name=k if k=="snow" else "map"))
    ACITY={**SNOWY,'sunD':(-.8,.17,.35),'fogK':.00007,'sunC':(1.15,.60,.36),'skyC':(.105,.145,.25),'gndC':(.06,.07,.10),'fogC':(.20,.23,.34),'fogS':(.62,.36,.27),'skyT':(.09,.13,.25),'night':.55,'lightK':.5,'winFrac':.75,'cloud':.6}
    # ---------------- open
    def s_c1(t,u):
        e=lerp((-4.8,1.7,16.5),(-3.2,1.55,13.2),ease(u)); return gate(t,e,(1.4,1.7,2.),[(old(),(-.9,0,8.),CUTK)],cart().at(2.2,0,7.2,0,0),expo=ss(0,1.2,t))
    def s_c1b(t,u): return gate(t,lerp((-2.6,1.35,11.4),(-2.2,1.45,10.7),u),(-.75,1.18,8),[(old(),(-.9,0,8.),CUTK)],cart().at(2.2,0,7.2,0,0),fov=30,apt=12,maxc=10)
    def s_c2(t,u):
        im=studio(t,(0,1.25,4.4-.3*u),(1.0,.95,0),[(old(),(1.75,0,0),dict(ry=.1,rimC=(.5,.42,.36),dark=.55))]); cv=Cv(im); L=[x for x in re.split("[，。？]",CHI) if x]; t0=b("c2"); a=1-ss(b("c4")-.5,b("c4"),t)
        T.quote(cv,"c3",t,150,480,62,880); q=ss(t0+.4,t0+1.2,t)*(1-ss(b("c3")-.4,b("c3"),t)); cv.text("賣炭翁",150,470,170,KAIB,AMBER,q); cv.text("The Old Charcoal Seller",156,560,52,SERI,CREAM,q); cv.text("Bai Juyi, c. 809",156,615,32,SER,CREAM,q*.8)
        z=lambda i:ss(b("c3")+.2+i*.22,b("c3")+.8+i*.22,t)*a; [cv.text(ch,175+(i%7)*78,250+(i//7)*0,66,KAI,AMBER,z(i),"c") if i<7 else cv.text(ch,175+(i%7)*78,335,66,KAI,AMBER,z(i),"c") for i,ch in enumerate("可憐身上衣正單心憂炭賤願天寒")]; cv.tag("Bai Juyi, “The Old Charcoal Seller”",z(6),x=154,y=900); return im
    def s_c4(t,u):
        k=t-b("c4"); p=w("c4","physics"),w("c4","economics"),w("c4","angry")
        if t<p[0]-.15: return s_c1b(t,.5+u)
        if t<p[1]-.25: return s_kiln(t,.72+.1*u,close=True)
        if t<p[2]-.55: return cty(t,lerp((-1800,520,2400),(-1600,500,2300),u),(-300,20,300),ACITY,fov=40,shR=2400,shC=(-800,0,900))
        q=(t-p[2]+.55)/3.; return studio(t,(-.6+.4*q,1.35,4.9-.5*q),(.15,.95,0),[(punch(),(1.25,0,.55),dict(ry=0,rimC=(.5,.42,.36)))],[dk()],P={**CST,'shR':3},fov=34)
    def s_title(t,u): im=gate(t,lerp((-6,2.4,24),(-5.4,2.3,22.4),u),(2,3.4,0),[(old(),(-.9,0,8.),{**CUTK,'dark':.8})],cart().at(2.2,0,7.2,0,0),P=COLD,winFrac=.8); cv=Cv(im); title(cv,t-b("title"),["The Man Who","Prayed for Cold"],"一冬","Charcoal, carts, and the price of a warm winter","雪"); return im
    # ---------------- who
    def s_a1(t,u):
        im=studio(t,(.0,1.22,4.6-.5*u),(-.75,.90,0),[(old(),(-1.05+.3,0,0),dict(ry=.12*math.sin(t*.25),rimC=(.55,.45,.38)))]); cv=Cv(im); a=ss(b("a1")+1,b("a1")+1.8,t); cv.tag("Tang pottery figure of a man in a work apron.  The Met",a,x=1130,y=980); return im
    def s_a2(t,u):
        z=[b("a2"),w("a2","face")-.1,w("a2","ten")-.15]; k=0 if t<z[1] else 1 if t<z[2] else 2; q=t-z[k]
        ex=[((.5,1.2,3.2),(.55,.92,0),30),((.12-.02*q,1.55,1.75),(.30,1.45,0),24),((.0+.02*q,1.05,1.7),(.30,1.03,0),23)][k]
        im=studio(t,ex[0],ex[1],[(old(),(-.1,0,0),dict(rimC=(.55,.45,.38),keyC=(1.15,.92,.70)))],fov=ex[2],apt=10,maxc=9); cv=Cv(im); cv.scrim("r",.75,.6); T.quote(cv,"a2",t,1090,400,54,700); return im
    def s_a3(t,u): im=cty(t,lerp((-900,820,5600),(-500,900,4900),u),(0,0,600),ACITY,fov=42,shR=6500); return im
    def ksc(z=-420): h=hills(); x=float(h.road(z))+26; return x,h.h(x,z),z
    def s_kiln(t,u,close=False):
        h=hills(); k=kiln(); x,y,z=ksc(); fire=1. if close else ss(w('a4','sets')-.1,w('a4','sets')+1.3,t); buried=1. if close else ss(w('a4','buries')-.4,w('a4','buries')+.8,t); k.k.set_inst(np.array([inst(x,y-(1-buried)*4.2,z,0,1,1,1,.4,(1,1,1),.03+.22*fire*(.9+.1*math.sin(t*9)))],'f4')); n=int(60*(1. if close else ss(w('a4','stacks')-2.2,w('a4','stacks')+.8,t))); L=[(a[0]+x,a[1]+y,a[2]+z,*a[3:]) for a in k.pile(-6,1,9,6)+k.pile(-6.2,-3.,8,5)]
        if buried<1: L+=[(a[0]+x,a[1]+y-buried*1.,a[2]+z,*a[3:]) for a in k.pile(0,0,10,8)[:n]]
        k.log.set_inst(np.array(L,'f4')); sm=[]
        for i in range(44):
            p=((t*.10+i/44)%1.); r=p*20; sm.append((x+.5*math.sin(i*2.4+t*.2)*(.2+p*2)+r*.28,y+2.5+r*.85,z-r*.25,.5+p*5.,.36+.3*fire*math.exp(-p*9),.35+.1*math.exp(-p*9),.37,.34*fire*(1-p)**1.3*min(1,p*8),3.,i*.11))
        fk=.9+.07*math.sin(t*11)+.05*math.sin(t*23)
        for i in range(7): sm.append((x-.36+.12*i,y+.42+.10*math.sin(i*2),z+2.62,.42+.16*math.sin(i*1.7+1),4.2*fire*fk,1.9*fire*fk,.45*fire*fk,1.,2.,i*.37))
        sm.append((x,y+.6,z+2.7,2.4,.42*fire*fk,.15*fire*fk,.03*fire*fk,1.,0.,0.)); yy=h.h(x-2.6,z+4.6); P=mixd({**HL,'snow':.5,'fogK':.0011},{**COLD,'snow':.5,'fogK':.0014,'night':1.,'fogC':(.05,.065,.11),'fogS':(.12,.10,.12),'skyT':(.02,.03,.065),'sunC':(.10,.13,.22),'skyC':(.045,.06,.11),'gndC':(.02,.025,.04),'stars':.6,'PL':()},.88*fire); P['PL']=[((x,y+1.,z+4.,8.),(1.9*fire*fk,.78*fire*fk,.20*fire*fk))]
        e,a=((x-5,y+1.5,z+9),(x+.2,y+1.9,z)) if close else (lerp((x-9,y+2.4,z+16),(x-6,y+2.2,z+13),ease(u)),(x-.6,y+3.0,z)); return E.render([k.k,k.log]+h.ms(),e,a,fov=42,near=.2,far=6000,figs=[(old(),(x-3.4,yy,z+4.2),dict(keyC=lerp((.8,.78,.8),(1.3,.62,.28),fire),keyD=(.6,.1,.1),ambC=lerp((.2,.22,.28),(.07,.09,.15),fire)))],sprites=np.array(sm,'f4'),foc=float(np.linalg.norm(np.array(e)-np.array(a))),apt=5,maxc=6,shR=40,shC=(x,y,z),shKey=None,T=t,**P)
    def s_a4(t,u):
        im=s_kiln(t,(t-b("a4"))/(b("a5")-b("a4"))); cv=Cv(im)
        for i,(word,n,lab) in enumerate((("stacks",0,"stack"),("buries",0,"bury"),("sets",0,"light"),("starves",0,"starve of air"))):
            a=ss(w("a4",word,n)-.1,w("a4",word,n)+.3,t); cv.text(f"{i+1}",130,240+i*92,56,XB,AMBER,a); cv.text(lab,190,240+i*92,46,BOLD,CREAM,a)
        return im
    def s_a5(t,u):
        tk=w("a5","kiln")
        if t<tk+.25:  # what comes out: a heap of charcoal, before the energy chart
            q=(t-b("a5"))/(tk+.25-b("a5")); im=studio(t,lerp((-.5,2.0,2.35),(-.1,1.95,2.1),q),(1.2,1.42,0),(),cart().at(0,0,0,0,0),P={**CST,'sunC':(1.9,1.5,1.15)},fov=32,apt=12,maxc=9,expo=1-ss(tk-.15,tk+.25,t)); cv=Cv(im); cv.scrim("l",.8,.62); z=ss(w("a5","charcoal")-.2,w("a5","charcoal")+.3,t)*(1-ss(tk-.3,tk+.1,t)); cv.text("炭",150,560,210,KAIB,AMBER,z); cv.text("charcoal",156,650,62,SERI,CREAM,z); return im
        im=studio(t,(0,1.6,6.5),(0,1,0),(),(),expo=.5); cv=Cv(im); cv.dim(.25); t0=b("a5"); a=ss(w("a5","five")-.3,w("a5","five")+.2,t); c=ss(w("a5","one")-.1,w("a5","one")+.6,t); s=ss(w("a5","sixty")-.2,w("a5","sixty")+1.4,t); k=ease((t-w("a5","one")+.2)/1.3)
        for i in range(5): # logs
            q=ss(w("a5","five")-.3+i*.12,w("a5","five")+.1+i*.12,t); y=360+i*92; cv.rect(180,y,330,70,"#7A4E2E",q,r=35); cv.circ(475,y+35,33,"#C79C6B",q); cv.circ(475,y+35,20,"#A87A4C",q,stroke=3); cv.circ(475,y+35,9,"#A87A4C",q,stroke=2)
        cv.text("5 kg of wood",345,880,42,BOLD,CREAM,a,"c"); cv.text("75 MJ",345,925,30,SER,CREAM,a*.8,"c")
        X0,X1=560,1360; ytop=360; H0=438
        def band(ya0,ya1,yb0,yb1,col,al,fr):
            xs=np.linspace(0,1,48); p1=[];p2=[]
            for v in xs:
                if v>fr: break
                e=ease(v); p1.append((X0+(X1-X0)*v,ya0+(yb0-ya0)*e)); p2.append((X0+(X1-X0)*v,ya1+(yb1-ya1)*e))
            if len(p1)>1: cv.poly(p1+p2[::-1],col,al)
        band(ytop+H0*.6,ytop+H0,720,720+H0*.4,AMBER,.92,k); band(ytop,ytop+H0*.6-4,190,190+H0*.6,"#8a8078",.55,k)
        for i in range(26):
            p=(t*.16+i/26)%1; r=np.random.default_rng(i); 
            if k>.98: cv.circ(X1+20+p*420,300-p*170+r.uniform(-90,90),16+60*p,"#a39a92",.16*(1-p),blur=14)
        cv.rect(1400,720,150,175,"#1b1918",c,r=14); cv.rect(1412,732,60,60,"#2c2927",c,r=8); cv.text("1 kg of charcoal",1574,800,38,BOLD,CREAM,c); cv.text("30 MJ, 40% of the energy",1574,843,25,SER,CREAM,c*.85)
        cv.text("60%",1400,390,120,XB,CREAM,s); cv.text("up in smoke",1408,440,40,SERI,CREAM,s); return im
    # ---------------- road
    def roadcart(t,z,ms=True):
        h=hills(); x=float(h.road(z)); d=float(h.road(z+1)-h.road(z-1))/2; y=h.h(x,z)+.02; ry=math.atan2(1,d)-math.pi  # heading +z
        ry=math.atan2(1.,-d) if 0 else math.pi/2+math.atan(d); return x,y,ry
    HL={**SNOWY,'fogK':.0009,'snow':.30,'fogC':(.36,.40,.48),'skyC':(.17,.22,.31),'sunC':(1.35,.98,.68),'sunD':(-.7,.27,.4),'fogS':(.75,.55,.42),'skyT':(.18,.25,.38)}
    def s_b1(t,u):
        h=hills(); z=-60+t*0+(t-b("b1"))*1.2; x,y,ry=roadcart(t,z); e=(x-8+3*u,h.h(x-8,z+19)+2.6+2.4*u,z+19); im=E.render(cart().at(x,y,z,ry,(t-b("b1"))*1.2)+h.ms(),e,(x+3,y+5.5,z-22),fov=42,near=.3,far=6000,figs=[(old(),(x+1.7,y,z-.4),CUTK)],shR=46,shC=(x,y,z),T=t,**HL); cv=Cv(im); cv.scrim("b",.75,.36)
        a=ss(w("b1","twenty"),w("b1","twenty")+.5,t); q=ss(w("b1","three"),w("b1","three")+.4,t); y0=930; cv.line([(180,y0),(1740,y0)],CREAM,a*.8,5,frac=ease((t-w("b1","twenty"))/1.4)); cv.circ(180,y0,11,GREEN,a); cv.circ(1740,y0,11,AMBER,a); cv.text("Southern mountains",180,y0-34,32,BOLD,CREAM,a); cv.text("Chang’an",1740,y0-34,32,BOLD,CREAM,a,"r"); cv.text("25 km",1740,y0+60,46,BOLD,CREAM,a,"r")
        k=clamp((t-w("b1","three"))/5); px=180+1560*k; cv.circ(px,y0,17,CREAM,q); cv.circ(px,y0,10,AMBER,q); cv.text(f"{k*25/3:.0f} h",px,y0-30 if k<.99 else y0-80,36,XB,AMBER,q*(1 if k>.12 else k/.12),"c"); return im
    def s_b2(t,u):
        A=wcart().at(-2.7,0,-.4,.38,0); B=cart().at(2.9,0,-.4,.38,0); im=studio(t,(-.2+.3*u,2.1,9.6),(0,1.95,0),(),A+B,fov=36,P={**CST,'shR':8}); cv=Cv(im); q1=eout((t-w("b2","fifteen"))/.9); q2=eout((t-w("b2","thirty"))/.9)
        for x,q,v,l,c in ((520,q1,15,"dry firewood","#B98654"),(1400,q2,30,"charcoal",AMBER)):
            if q>0: cv.rect(x-250,300,500*v/30*q,34,c,1,r=4); cv.rect(x-250,300,500,34,CREAM,.35,r=4,stroke=2); cv.text(f"{int(round(v*q))}",x-250,270,130,XB,CREAM,ss(0,.2,q),track=-2); cv.text("MJ per kg",x-42,270,38,SER,CREAM,ss(0,.2,q)); cv.text(l,x+250,374,32,BOLD,CREAM,ss(0,.2,q)*.9,"r")
        z=ss(w("b2","twice"),w("b2","twice")+.3,t); cv.text("×2",960,350,120,XB,AMBER,z,"c"); return im
    def s_b3(t,u):
        z=40+(t-b("b3"))*1.2; h=hills(); x,y,ry=roadcart(t,z); return E.render(cart().at(x,y,z,ry,(t-b("b3"))*1.2)+h.ms(),(x-6.5,y+1.7,z+7),(x+.6,y+1.25,z-1.5),fov=36,near=.2,far=6000,figs=[(old(),(x-1.8,y,z+.3),CUTK)],shR=24,shC=(x,y,z),T=t,foc=9.5,apt=9,maxc=8,**HL)
    def s_b4(t,u):
        im=studio(t,lerp((-.6,2.1,7.0),(1.6,2.3,6.2),ease(u)),(1.9,1.15,0),(),cart().at(0,0,0,.15,0),P=CST,fov=36); cv=Cv(im); cv.scrim("r",.7,.5); a=ss(w("b4","thousand")-.2,w("b4","thousand")+.3,t); c=ss(w("b4","six")-.1,w("b4","six")+.3,t); n=660*eout((t-w("b4","six"))/1.3)
        cv.text("千餘斤",1790,330,120,KAIB,AMBER,a,"r"); cv.text("“more than a thousand jin”",1790,390,36,SERI,CREAM,a,"r"); cv.text(f"{n:.0f} kg",1790,560,150,XB,CREAM,c,"r",track=-3); return im
    def s_b5(t,u):
        k=kiln(); P=k.pile(0,0,12,9); n=int(52*ease((t-b("b5")-.2)/3.0)); P=[p for p in k.pile(0,0,10,7)][:52]; k.log.set_inst(np.array(P[:max(n,1)],'f4')); im=studio(t,lerp((-3.4,1.7,7.4),(-2.6,1.6,6.8),u),(.9,1.15,0),[(old(),(-2.0,0,.7),dict(rimC=(.5,.42,.36)))],[k.log],P=CST,fov=38); cv=Cv(im); cv.scrim("r",.75,.55)
        a=ss(w("b5","three")-.2,w("b5","three")+.2,t)*(1-ss(w("b5","energy")-.4,w("b5","energy"),t)); cv.text("3.3 tonnes",1790,330,130,XB,CREAM,a,"r",track=-2); cv.text("of wood, for one cart of charcoal",1790,390,38,SER,CREAM,a,"r")
        m0=w("b5","six"); a=ss(w("b5","energy"),w("b5","energy")+.5,t); cv.text("ONE CART  =  A US HOME FOR",1790,250,30,BOLD,AMBER,a,"r",track=3)
        for i,mn in enumerate("JFMAMJJASOND"): on=ss(m0-.9+i*.15,m0-.7+i*.15,t) if i<6 else 0; x=1262+(i%6)*92; y=300+(i//6)*98; cv.rect(x,y,80,86,AMBER if on else CREAM,a*(.16+.8*on) if i<6 else a*.10,r=6); cv.text(mn,x+40,y+57,38,BOLD,INK if on>.5 else CREAM,a,"c",sh=0)
        cv.text("about 5,400 kWh of heat",1790,550,32,SER,CREAM,a*ss(m0,m0+.5,t),"r"); return im
    def s_b6(t,u):
        j=.012*math.sin(t*38)*(.5+.5*math.sin(t*2.2)); return gate(t,lerp((-3.4,1.5,12.2),(-2.7,1.45,11.2),u),(.1,1.25,7.6),[(old(),(-.95+j,0,8.1),{**CUTK,'keyC':(.40,.46,.62),'ambC':(.11,.14,.22)})],cart().at(2.0,0,7.3,0,0),fov=36,P=COLD,snow=1900,wind=(5.5,0,.8),apt=9,maxc=8)
    # ---------------- trap
    def s_d1(t,u):
        im=studio(t,lerp((-.2,2.05,2.3),(.2,1.95,2.0),u),(1.25,1.42,0),(),cart().at(0,0,0,0,0),P={**CST,'sunC':(1.7,1.35,1.05)},fov=32,apt=12,maxc=9); cv=Cv(im); cv.scrim("l",.8,.62); T.quote(cv,"d2",t,150,470,62,820); z=lambda i:ss(b("d2")+.2+i*.2,b("d2")+.7+i*.2,t)*(1-ss(b("d3")-.4,b("d3"),t)); [cv.text(ch,175+(i%7)*78,260+(i//7)*85,66,KAI,AMBER,z(i),"c") for i,ch in enumerate("賣炭得錢何所營身上衣裳口中食")]; return im
    def s_d3(t,u):
        im=studio(t,(0,1.6,6.5),(0,1,0),(),(),expo=.45); cv=Cv(im); X0,X1,Y0,Y1=300,1500,850,230; t3=b("d3"); a=ss(t3,t3+.5,t); fr=ease((t-w("d3","draw")+.1)/1.3); cv.text("the trap",960,560,110,SERI,CREAM,ss(w("d3","trap")-.35,w("d3","trap")+.1,t)*(1-ss(w("d3","draw")-.3,w("d3","draw")+.1,t)),"c"); cv.line([(X0,Y0),(X1+40,Y0)],CREAM,a,4,frac=fr); 
        g=ss(w("d3","temperature")-.1,w("d3","temperature")+.4,t); 
        for i,c in enumerate((10,5,0,-5,-10)): cv.text(f"{c}°C".replace("-","−"),X0+60+i*265,Y0+50,32,SANS,CREAM,g*.9,"c"); cv.rect(X0+58+i*265,Y0-6,4,12,CREAM,g*.8)
        cv.text("warm winter",X0,Y0+108,34,BOLD,"#E8B27A",g); cv.text("brutal winter",X1+40,Y0+108,34,BOLD,BLUE,g,"r")
        f1=lambda v:Y0-60-470*v**1.5; f2=lambda v:Y0-90-430*(.10*v+.90*v**2.1)**1.0
        suf=lambda v:Y0-70-500*(.12+.80*v**1.35); prc=lambda v:Y0-70-500*(.02+.90*(1/(1+math.exp(-(v-.52)*7))-.026))
        xs=np.linspace(0,1,80); k1=ease((t-w("d4","suffers")+.9)/1.6); k2=ease((t-w("d4","price")+.9)/1.8); px=lambda v:X0+60+1060*v
        cv.line([(px(v),suf(v)) for v in xs],RED,ss(0,.05,k1),9,frac=k1); cv.line([(px(v),prc(v)) for v in xs],AMBER,ss(0,.05,k2),9,frac=k2); cv.text("how cold he is",px(1)+30,suf(1)-14,38,BOLD,RED,ss(.8,1,k1)); cv.text("the price of charcoal",px(1)+30,prc(1)+44,38,BOLD,AMBER,ss(.8,1,k2))
        t5=b("d5"); 
        if t>t5-.2:
            v=lerp([.5],[.06],ease((t-t5+.2)/1.1))[0]; m=ease((t-w("d5","brutal")+.5)/1.5); v=v+(.94-v)*m; h=ss(w("d5","pulling")-.4,w("d5","pulling"),t); v=v-.44*ease((t-w("d5","pulling")+.6)/1.)*(1-ease((t-w("d5","picks")+.2)/1.)); q=ss(t5-.2,t5+.2,t); x=px(v); cv.line([(x,Y0),(x,Y1-10)],CREAM,q*.6,3,(4,12)); cv.circ(x,suf(v),15,RED,q); cv.circ(x,suf(v),15,CREAM,q,stroke=3); cv.circ(x,prc(v),15,AMBER,q); cv.circ(x,prc(v),15,CREAM,q,stroke=3)
            z=ss(w("d5","starves")-.1,w("d5","starves")+.3,t)*(1-m); cv.text("comfortable, and he starves",x+34,Y1+20,42,SERI,CREAM,z); z=ss(w("d5","eats")-.1,w("d5","eats")+.3,t)*(1-ss(w("d5","pulling")-.6,w("d5","pulling")-.2,t)); cv.text("it hurts, and he eats",x-34,Y1+20,42,SERI,CREAM,z,"r")
            z=ss(w("d5","picks"),w("d5","picks")+.4,t); cv.text("心憂炭賤願天寒",px(.94)-34,Y1+20,58,KAI,AMBER,z,"r")
        return im
    # ---------------- snow
    def s_e1(t,u): return gate(t,(-3+u,1.2,16),(0,6.5+.5*u,0),(),(),P={**COLD,'night':1.,'fogC':(.07,.09,.15),'fogS':(.10,.11,.17),'skyT':(.03,.045,.09),'skyC':(.09,.12,.20),'sunC':(.16,.20,.32),'winFrac':.8},door=0.,snow=2600,wind=(.5,0,.2),fov=46)
    DAWNH={**SNOWY,'fogK':.0011,'sunD':(.75,.2,.35),'sunC':(2.0,1.15,.70),'skyC':(.20,.26,.40),'fogC':(.40,.38,.45),'fogS':(.95,.62,.45),'skyT':(.20,.27,.44)}
    def qv(cv,i,t,zh,x=1770,y=130,sz=66,cols=7,out=None):
        L=[zh[k:k+cols] for k in range(0,len(zh),cols)]; o=1-ss(T.e(i)-.3,T.e(i),t); n=0
        for c,l in enumerate(L): m=n; cv.vtext(l,x-c*sz*1.35,y,sz,lambda j,m=m:ss(b(i)+.1+(j+m)*.18,b(i)+.6+(j+m)*.18,t)*o,col=CREAM if c%2==0 else AMBER); n+=len(l)
    def s_e2(t,u):
        z=70+(t-b("e2"))*1.25; h=hills(); x,y,ry=roadcart(t,z); e=(x-7.5+2*u,y+1.35,z+10.5); im=E.render(cart().at(x,y,z,ry,(t-b("e2"))*1.25)+h.ms(),e,(x+2.2,y+1.9,z-4),fov=40,near=.2,far=6000,figs=[(old(),(x-1.7,y,z+.5),{**CUTK,'keyC':(1.0,.72,.55),'keyD':(.7,.2,.4)})],sprites=flakes((x-2,y+3,z+6),700,t,R=14,sz=.02),shR=28,shC=(x,y,z),T=t,foc=11,apt=7,maxc=7,**DAWNH); cv=Cv(im); cv.scrim("r",.66,.42); cv.scrim("b",.8,.42); T.quote(cv,"e2",t,140,890,54,1250); qv(cv,"e2",t,"夜來城外一尺雪曉駕炭車輾冰轍"); return im
    def s_e3(t,u):
        im=gate(t,lerp((-5.6,1.35,15.4),(-4.6,1.3,14.),u),(.8,1.05,5.),[(old(),(-1.0,0,8.),CUTK)],cart().at(1.9,0,7.3,0,0),fov=40,door=.0+.9,snow=350); cv=Cv(im); cv.scrim("r",.7,.42); cv.scrim("b",.88,.42); T.quote(cv,"e3",t,140,890,54,1250); qv(cv,"e3",t,"牛困人飢日已高市南門外泥中歇"); return im
    mk=Y.EM; mc=((mk[0]+mk[1])/2,(mk[2]+mk[3])/2)
    def s_e4(t,u): return cty(t,lerp((mc[0]-300,60,mk[3]+260),(mc[0]-900,700,mk[3]+1500),ease(u)),(mc[0],10,mc[1]+200*(1-u)),ACITY,fov=44,shR=1700,shC=(mc[0],0,mc[1]))
    def s_e5(t,u):
        k=eout((t-b("e5")+.35)/2.0); return gate(t,(-6.2,1.5,13.4),(-1.2,1.5,6.),[(old(),(-1.0,0,8.),CUTK),(r1(True),(-14+8.6*k,.10*abs(math.sin(t*9))*(1-k),6.6),CUTK),(r2(True),(-17.5+9.4*k,.10*abs(math.sin(t*9+1))*(1-k),4.8),CUTK)],cart().at(1.9,0,7.3,0,0),fov=42,snow=300)
    def s_e6(t,u):
        tn=w("e6","turn"); k=ease((t-tn)/3.6); d=max(0,t-tn-1.2)*1.0; x=1.9-2.6*k; z=7.3-0*k-d; ry=-math.pi/2*k
        if t<tn-.1: im=gate(t,lerp((-6.4,1.35,15.2),(-5.7,1.35,14.2),clamp((t-b("e6"))/5)),(-3.0,1.15,5.8),[(old(),(-1.0,0,8.),CUTK),(r1(True),(-5.4,0,6.6),CUTK),(r2(True),(-8.1,0,5.2),CUTK)],cart().at(1.9,0,7.3,0,0),fov=38,snow=300)
        else: im=gate(t,(-6.2,2.1,16.5),(-.2,1.9,3.),[(old(),(1.9,0,9.4-.7*d*.6),CUTK),(r1(),(1.6+.3*k,0,5.2-d),CUTK),(r2(),(-3.4,0,4.6-d),CUTK)],cart().at(x,0,z,ry,d+k*1.5),fov=42,snow=300)
        cv=Cv(im); cv.scrim("r",.7,.42); cv.scrim("b",.88,.42); T.quote(cv,"e6",t,140,860,52,1250); qv(cv,"e6",t,"翩翩兩騎來是誰黃衣使者白衫兒手把文書口稱敕迴車叱牛牽向北",sz=56); return im
    ag=np.random.default_rng(4).random((300,4))
    def s_e7(t,u):
        c=cm(); im=c.view(t,lerp([8200],[7300],ease(u))[0],600,-1500,expo=.95); cv=Cv(im); P=c.P; k=ease((t-w("e7","north"))/1.5); g=(mc[0],mk[3]); cv.scrim("l",.8,.45); pl=(0,Y.PALN+500); path=[(mc[0],mk[3]),(mc[0],mk[2]-30),(mc[0],Y.IMPS+30),(60,Y.IMPS+30),pl]; cv.line([P(*p) for p in path],AMBER,ss(0,.05,k),8,frac=k)
        x,y=P(*pl); a=ss(.8,1,k); cv.circ(x,y,14,AMBER,a); cv.text("Palace",x+28,y+12,40,BOLD,CREAM,a); 
        for q in (Y.EM,Y.WM): (x0,y0),(x1,y1)=P(q[0],q[2]),P(q[1],q[3]); cv.rect(x0,y0,x1-x0,y1-y0,CREAM,.8,stroke=3); cv.text("East Market" if q is Y.EM else "West Market",(x0+x1)/2,y1+40,30,BOLD,CREAM,1,"c")
        h=w("e7","hundreds"); n=300*clamp((t-h+.2)/2.)
        for i in range(300):
            q=Y.EM if ag[i,2]<.5 else Y.WM; z=ss(i,i+20,n+1e-3) if n>i else 0; f=lambda s:.5+.46*math.sin(s); xx=q[0]+(q[1]-q[0])*f(ag[i,0]*60+t*.12*(ag[i,3]-.5)); zz=q[2]+(q[3]-q[2])*f(ag[i,1]*60+t*.12*(ag[i,2]-.5)); px,py=P(xx,zz); cv.circ(px,py,5.5,RED,z)
        a=ss(w("e7","palace",1)-.1,w("e7","palace",1)+.4,t); cv.text("宮市",120,330,150,KAIB,AMBER,a); cv.text("the Palace Market",124,400,46,SERI,CREAM,a); a=ss(h,h+.5,t); cv.text("Hundreds of agents,",124,540,40,BOLD,CREAM,a); cv.text("no papers shown",124,590,40,BOLD,CREAM,a); cv.tag("Veritable Records of Shunzong, ch. 2",a,x=126,y=1000); return im
    def coin(cv,x,y,r,a,col="#C99A4A"): cv.circ(x,y,r,col,a); q=r*.36; cv.rect(x-q,y-q,2*q,2*q,"#14100d",a) if r>4 else None
    def s_e8(t,u):
        im=studio(t,(0,1.6,6.5),(0,1,0),(),(),expo=.45); cv=Cv(im); a=ss(w("e8","hundred")-.6,w("e8","hundred"),t); c=ss(w("e8","take")-.1,w("e8","take")+.3,t)
        for i in range(100): coin(cv,250+(i%10)*34,440+(i//10)*34,14,a*ss(i*.004,i*.004+.2,t-w("e8","hundred")+.6))
        cv.text("they gave",236,350,36,SERI,CREAM,a); cv.text("100",236,400,0.1,XB,CREAM,0); cv.text("goods worth 100",236,850,40,BOLD,CREAM,a); n=int(4000*ease((t-w("e8","take"))/2.4))
        if n>0:
            pts=[(740+(i%80)*13.2,382+(i//80)*8.9) for i in range(n)]; pp=skia.Paint(Color=C("#C99A4A",.95),AntiAlias=True,StrokeWidth=7,Style=skia.Paint.kStroke_Style); pp.setStrokeCap(skia.Paint.kRound_Cap); cv.c.drawPoints(skia.Canvas.PointMode.kPoints_PointMode,[skia.Point(*p) for p in pts],pp)
        cv.text("they took",736,350,36,SERI,CREAM,c); cv.text("goods worth several thousand",736,880,40,BOLD,CREAM,c); cv.tag("Veritable Records of Shunzong, ch. 2",ss(b("e8")+1,b("e8")+1.6,t),x=240,y=980); return im
    def s_e9(t,u):
        im=gate(t,lerp((-4.6,1.55,11.2),(-3.7,1.55,10.2),ease(u)),(-1.6,1.35,7.2),[],cart().at(.2,0,7.3,.1,0,silk=True),fov=34,snow=700,apt=10,maxc=9); cv=Cv(im); cv.scrim("r",.75,.5); cv.scrim("b",.6,.32); T.quote(cv,"e9",t,140,890,54,1250); qv(cv,"e9",t,"一車炭千餘斤　半匹紅紗一丈綾繫向牛頭充炭直"); return im
    # ---------------- farmer
    DP={**CST,'shR':4,'sunC':(2.1,1.65,1.2)}; FK=dict(rimC=(.5,.42,.36),keyC=(1.0,.82,.62))
    def s_f1(t,u):
        im=studio(t,(0,1.6,6.5),(0,1,0),(),(),expo=.5); cv=Cv(im); t1=w("f1","chronicle")-.4; a=ss(b("f1"),b("f1")+.5,t)*(1-ss(t1-.3,t1+.1,t)); cv.text("only a poem?",W/2,560,120,SERI,CREAM,a,"c"); q=lambda i:ss(t1+.1+i*.12,t1+.7+i*.12,t); cv.rect(700,130,520,820,"#D9C39A",ss(t1,t1+.6,t),r=4); cv.rect(724,154,472,772,"#7d5a34",ss(t1,t1+.6,t)*.8,stroke=3); cv.vtext("順宗實錄",960,210,150,q,col="#1c1410",font=KAIB); cv.text("Veritable Records of Shunzong",1270,860,38,SERI,CREAM,q(5)); cv.text("compiled by Han Yu",1270,905,30,SER,CREAM,q(6)*.8); return im
    def s_f2(t,u):
        q=ease((t-w("f2","agent")+.6)/1.4); im=studio(t,lerp((-2.4,1.5,6.2),(-1.2,1.5,5.6),u),(-.1,.98,0),[(farmer(),(1.45,0,.5),FK),(agent(),(-4.2+2.3*q,0,.6),FK)],[dk()],P=DP,fov=36); cv=Cv(im); cv.scrim("t",.7,.4)
        for i,(wd,n,l1,l2) in enumerate((("takes",0,"takes","the wood"),("silk",0,"pays","a few feet of silk"),("gate",0,"demands","a gate fee"),("donkey",1,"demands","the donkey"))): a=ss(w("f2",wd,n)-.1,w("f2",wd,n)+.3,t); x=300+i*440; cv.text(l1,x,150,32,SERI,AMBER,a,"c"); cv.text(l2,x,200,42,BOLD,CREAM,a,"c")
        return im
    def s_f3(t,u):
        im=studio(t,lerp((.4,1.45,4.4),(.9,1.45,3.9),u),(.6,1.0,.2),[(farmer(),(1.45-.1*u,0,.5),FK),(agent(),(-1.0,0,.75),FK)],[dk()],P=DP,fov=34); return im
    def s_f4(t,u): im=studio(t,(1.05,1.36,3.3-.7*ease(u)),(2.15-.35,1.06,.5),[(farmer(),(1.25,0,.5),{**FK,'keyC':(1.2,.95,.72)})],P=DP,fov=30,apt=11,maxc=9); cv=Cv(im); cv.scrim("r",.78,.65); T.quote(cv,"f4",t,980,300,54,800); cv.tag("Veritable Records of Shunzong, ch. 2",ss(b("f4")+.8,b("f4")+1.4,t)*(1-ss(b("f5")-.5,b("f5"),t)),x=984,y=880); return im
    def s_f5(t,u):
        z=w("f5","punched"); im=studio(t,(-.1,1.3,3.5),(.15,1.05,.4),[(punch(),(.75+.0*u,0,.5),{**FK,'keyC':(1.3,1.,.75)}),(agent(),(-.75,0,.6),FK)],P=DP,fov=34)
        if t>z+.10: im[...,:3]=0
        if z-.04<t<=z+.10: im[...,:3]=np.minimum(255,im[...,:3].astype(int)*3+60)
        return im
    BOLT=[(.42,.05,.04),(.50,.33,.10),(.10,.20,.30),(.30,.08,.16),(.14,.24,.12)]
    def bolts():
        q=Bld(); 
        return q
    def s_f6(t,u):
        z=w("f6","ten")-.3; k=t-z
        if k<0: im=studio(t,lerp((.6,1.4,4.8),(.3,1.4,4.4),u),(0,1.0,0),[(punch(),(.55,0,.2),FK),(agent(),(-.95+(-1.6*ease((t-w("f6","fired"))/.8)),0,.4),{**FK,'fade':1-ss(.3,1.,t-w("f6","fired"))})],P=DP,fov=34); cv=Cv(im); a=ss(w("f6","fired")+.0,w("f6","fired")+.2,t); cv.text("dismissed",560,860,70,SERB,RED,a,"c"); return im
        def mkb():
            q=Bld()
            for i in range(10):
                row=0 if i<4 else 1 if i<7 else 2 if i<9 else 3; j=i-(0,4,7,9)[row]; x0=(j-(3-row)/2)*.34; y=.16+row*.28; tube(q,(x0,y,-.5),(x0,y,.5),.16,BOLT[i%5],9,22); tube(q,(x0,y,.5),(x0,y,.53),.05,(.45,.3,.16),3,10)
            return q
        B=lazy("bolt",mkb); M=lazy("boltm",lambda:B.mesh(E)); per=len(B.v)//10; n=min(10,int(k/.13)+1); V=np.hstack([np.array(B.v),np.array(B.n),np.array(B.c)]).astype('f4'); V[n*per:,1]-=50
        if n<=10: f=clamp((k-(n-1)*.13)/.13); V[(n-1)*per:n*per,1]+=.6*(1-f)**2
        M.vb.write(V.tobytes()); im=studio(t,(1.1,1.35,4.0-.3*u),(.45,.62,0),[(farmer(),(1.45,0,-.2),FK)],[M],P=DP,fov=34); cv=Cv(im); cv.text("10 bolts of silk",150,205,84,SERB,CREAM,ss(0,.4,k)); return im
    def s_f7(t,u): return s_e7x(t,u)
    def s_e7x(t,u):
        c=cm(); im=c.view(t,7300+900*u,600,-1500,expo=.95); cv=Cv(im)
        for i in range(300): q=Y.EM if ag[i,2]<.5 else Y.WM; f=lambda s:.5+.46*math.sin(s); px,py=c.P(q[0]+(q[1]-q[0])*f(ag[i,0]*60+t*.12*(ag[i,3]-.5)),q[2]+(q[3]-q[2])*f(ag[i,1]*60+t*.12*(ag[i,2]-.5))); cv.circ(px,py,5.5,RED,1)
        cv.scrim("l",.7,.4); a=ss(w("f7","nothing")-.1,w("f7","nothing")+.4,t); cv.text("Reforms:",120,540,44,SERI,CREAM,a); cv.text("0",116,730,200,XB,AMBER,a); return im
    # ---------------- pull back
    cr=np.random.default_rng(8).random((2200,4))
    def s_g1(t,u):
        N=clamp((t-w("g2","two")+.4)/1.6) if t>b("g2") else 0; n=int(8+2067*N**2) if t>b("g2") else 1+int(6*u); c=cm(); im=c.view(t,lerp([9000],[14500],ease((t-b("g1"))/(b("g3")-b("g1"))))[0],-1700,700,expo=.95); cv=Cv(im); gx=[-Y.CO[2][0]+0,0,Y.CO[2][0]]; cv.scrim("l",.75,.42)
        for i in range(n):
            r=cr[i]; p=(r[0]+t*.028*(.7+.6*r[1]))%1.; xg=(-1062+-34*0,0,1062)[int(r[2]*3)]; sx=xg+(r[3]-.5)*3400; z=8200-p*(8200+3800*r[1]); x=xg+(sx-xg)*clamp((z-4300)/3600)**1.2+(r[3]-.5)*90; X,Z=c.P(x,z); cv.circ(X,Z,3.6 if n>50 else 7,AMBER,.95*min(1,p*12,(1-p)*12))
        a=ss(w("g1","half")-.2,w("g1","half")+.3,t)*(1-ss(b("g2")-.4,b("g2"),t)); cv.text("½ tonne",120,440,110,XB,CREAM,a,track=-2); cv.text("of wood per person, per year",124,495,36,SER,CREAM,a)
        a=ss(b("g2")+.4,b("g2")+.8,t); cv.text("500,000 tonnes",120,400,60,XB,CREAM,ss(w("g2","five")-.1,w("g2","five")+.3,t),track=-2); cv.text("a year",124,446,36,SER,CREAM,ss(w("g2","five")-.1,w("g2","five")+.3,t)); q=ss(w("g2","two")-.3,w("g2","two"),t); cv.text(f"{int(min(n,2075)/25)*25:,}",120,640,150,XB,AMBER,q,track=-3); cv.text("carts a day",124,700,44,SER,CREAM,q); return im
    def forest():
        import cv2; r=np.random.default_rng(2); n=420; A=np.zeros((n,n,3),np.float32)+np.array([20,30,16],'f4')
        for _ in range(5200): x,y=r.integers(0,n,2); q=int(r.integers(3,7)); g=r.uniform(.55,1.25); [(cv2.circle(A,(int(x+dx*n),int(y+dy*n)),q,(40*g,62*g,30*g),-1,cv2.LINE_AA),cv2.circle(A,(int(x+dx*n-q*.3),int(y+dy*n-q*.3)),max(1,q//2),(66*g,92*g,46*g),-1,cv2.LINE_AA)) for dx in (-1,0,1) for dy in (-1,0,1) if -9<x+dx*n<n+9 and -9<y+dy*n<n+9]
        return skia.Image.fromarray(np.dstack([np.clip(A,0,255).astype(np.uint8),np.full((n,n),255,np.uint8)]).copy(),colorType=skia.kRGBA_8888_ColorType)
    def plate():
        import cv2; c=cm(); q=c.py[1]; sc=c.S0/2; hh,ww=q.shape[:2]; x0=int((-Y.HX-60-c.x0)*sc+ww/2); x1=int((Y.HX+60-c.x0)*sc+ww/2); y0=int((-Y.HZ-60)*sc+hh/2); y1=int((Y.HZ+60)*sc+hh/2); A=cv2.resize(q[y0:y1,x0:x1],(840,748),interpolation=cv2.INTER_AREA); return skia.Image.fromarray(np.dstack([A,np.full(A.shape[:2],255,np.uint8)]).copy(),colorType=skia.kRGBA_8888_ColorType)
    def s_g3(t,u):
        im=np.zeros((H,W,4),np.uint8); im[...]=(14,13,13,255); cv=Cv(im); FQ=lazy("for",forest); PQ=lazy("plate",plate); z=lerp([2.4],[1.],ease((t-b("g3")-.2)/2.4))[0]; tw,th=258,230; g=8; X=820; Yy=(H-4*th-3*g)/2; so=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear); cv.c.save(); px,py=X+tw*1.5+g*1.,Yy+th*1.5+g; cv.c.translate(px,py); cv.c.scale(z,z); cv.c.translate(-px-(z-1)/1.4*100,-py)
        o=sorted([(i,j) for i in range(4) for j in range(4) if (i,j)!=(1,1)],key=lambda p:math.hypot(p[0]-1,p[1]-1)+.01*p[0]); t0=w("g3","forest")-.3; cv.c.drawImageRect(PQ,skia.Rect.MakeXYWH(X+tw+g,Yy+th+g,tw,th),so); cnt=0
        for k,(i,j) in enumerate(o):
            a=ss(t0+k*.11,t0+k*.11+.3,t); cnt+=a>.5
            if a>0: cv.c.drawImageRect(FQ,skia.Rect.MakeXYWH(X+i*(tw+g),Yy+j*(th+g),tw,th),so,skia.Paint(Alphaf=a))
        cv.c.restore(); q=ss(t0,t0+.3,t); cv.scrim("l",.9,.5,"#0e0d0d"); cv.text(f"{cnt}×",120,560,260,XB,GREEN,q,track=-6); cv.text("the area of the city,",130,640,44,SER,CREAM,q); cv.text("growing back forever",130,694,44,SER,CREAM,ss(w("g3","fifteen"),w("g3","fifteen")+.5,t)); cv.text("assumes 4 tonnes per hectare per year",130,980,26,SANS,CREAM,q*.6); return im
    em=np.random.default_rng(6).random((900,5))
    def s_g4(t,u):
        f=ss(w("g4","fire")-.8,w("g4","fire")+.4,t); d=ss(w("g4","out")-.3,w("g4","out")+1.6,t)*(1-ss(w("g4","feed")-1.0,w("g4","feed")+.4,t)); e=lerp((900,900,6200),(300,1250,6900),ease(u)); q=np.zeros((900,10),'f4'); p=(em[:,3]+t*.05*(.5+em[:,4]))%1; q[:,0]=(em[:,0]-.5)*9500+300*np.sin(t*.3+em[:,1]*20); q[:,2]=(em[:,1]-.5)*8400; q[:,1]=30+p*900; q[:,3]=7+6*em[:,2]; g=f*(1-d)*np.minimum(1,p*9)*(1-p)**1.2*2.6; q[:,4]=2.2*g; q[:,5]=.9*g; q[:,6]=.2*g; q[:,7]=1
        fl=1+.10*math.sin(t*7)*f+.06*math.sin(t*17)*f; return cty(t,e,(0,40,0),{**NIGHT,'snow':1.,'skyC':(.020,.026,.05),'sunC':(.05,.07,.12),'fogK':.00003},fov=44,lightK=(.55+1.5*f)*(1-.93*d)*fl,winFrac=(.55+.3*f)*(1-.9*d),sprites=q,bloom=.5+.6*f*(1-d),shR=0)
    # ---------------- end
    def s_h1(t,u):
        im=gate(t,lerp((-5,1.9,17),(-4,1.8,15.6),u),(0,2.6,0),(),(),P=mixd(SN,COLD,.5),snow=900,wind=(.7,0,.2),door=.0); cv=Cv(im); cv.scrim("b",.8,.42); y=880; a=ss(b("h1")+.2,b("h1")+.9,t); X=lambda v:300+(v-798)*110; cv.line([(X(798),y),(X(811.),y)],CREAM,a*.7,4,frac=ease((t-b("h1"))/1.2))
        p=ss(w("h1","eight"),w("h1","eight")+.4,t); q=ss(w("h1","four"),w("h1","four")+.4,t); cv.circ(X(800),y,8,CREAM,a); cv.text("800",X(800),y+50,30,SANS,CREAM,a*.8,"c"); cv.circ(X(805),y,14,RED,p); cv.text("805",X(805),y+56,38,BOLD,CREAM,p,"c"); cv.text("Palace Market banned",X(805),y-34,34,BOLD,CREAM,p,"c"); cv.circ(X(809),y,14,AMBER,q); cv.text("809",X(809),y+56,38,BOLD,CREAM,q,"c"); cv.text("the poem",X(809),y-34,34,BOLD,CREAM,q,"c"); return im
    def s_h2(t,u): return gate(t,lerp((-3.0,1.75,9.3),(-2.75,1.7,8.9),u),(-1.1,1.40,7.2),[],cart().at(0,0,7.2,.25,0,silk=True),fov=27,snow=1300,wind=(.8,0,.2),apt=12,maxc=10,P=mixd(SN,COLD,.35))
    L=[x+"" for x in re.split("[，。？]",CHI) if x]
    def s_h3(t,u):
        t1=T.t1("h3"); t0=b("h3"); im=studio(t,lerp((-.2,1.15,4.4),(-.1,1.0,3.8),ease((t-t0)/14)),(.95,1.05,0),[(old(),(1.75,0,0),dict(rimC=(.5,.48,.5),keyC=(.95,.82,.72)))],P={**STU},apt=6); cv=Cv(im); o=1-ss(t1-.3,t1+.6,t); k=0
        for c,l in enumerate(L):
            cv.vtext(l,1130-c*52,130,40,lambda j,m=k:ss(t0+.2+(j+m)*.075,t0+.9+(j+m)*.075,t)*o*.92,col=AMBER if l in ("可憐身上衣正單","心憂炭賤願天寒") else CREAM,lead=1.16); k+=len(l)
        fl=np.random.default_rng(3).random((260,4)); z=w("h3","hoped"); a=ss(z-.6,z+1.,t)
        for i,p in enumerate(fl): cv.circ(((p[0]+t*.012*(1+p[1])+.01*math.sin(t+p[2]*30))%1)*W,((p[1]+t*(.05+.05*p[2]))%1)*H,1.5+3.2*p[3],"#ffffff",a*(.35+.5*p[2]),blur=1.2)
        sources(cv,t,t1+.7,["Bai Juyi, “The Old Charcoal Seller” (賣炭翁), c. 809  ·  translations ours","Veritable Records of Shunzong (順宗實錄), ch. 2: the Palace Market and the farmer","Charcoal yield, energy density and per-person fuel use are modern round estimates.","Figurines: The Metropolitan Museum of Art, Open Access.","Scenes are reconstructions. Voices are synthetic."]); f=1-ss(T.end-.7,T.end-.05,t); cv.dim(1-f); return im
    X=.45
    S(0,w("c1","clothes")-.5,s_c1); S(w("c1","clothes")-.5,b("c2"),s_c1b); S(b("c2"),b("c4")-.05,s_c2,.4); S(b("c4")-.05,b("title"),s_c4); S(b("title"),b("a1"),s_title,.4)
    S(b("a1"),b("a2"),s_a1,X); S(b("a2"),b("a3")-.1,s_a2); S(b("a3")-.1,b("a4"),s_a3,X); S(b("a4"),b("a5"),s_a4,X); S(b("a5"),b("b1")-.05,s_a5,X); S(b("b1")-.05,b("b2"),s_b1,X); S(b("b2"),b("b3"),s_b2,X); S(b("b3"),b("b4"),s_b3,X); S(b("b4"),b("b5"),s_b4); S(b("b5"),b("b6"),s_b5,X); S(b("b6"),b("d1"),s_b6,X)
    S(b("d1"),b("d3")-.05,s_d1); S(b("d3")-.05,b("e1")-.1,s_d3,X); S(b("e1")-.1,b("e2")-.05,s_e1,.6); S(b("e2")-.05,b("e3")-.05,s_e2,X); S(b("e3")-.05,b("e4"),s_e3,X); S(b("e4"),b("e5"),s_e4,X); S(b("e5"),b("e6"),s_e5); S(b("e6"),b("e7"),s_e6); S(b("e7"),b("e8"),s_e7,X); S(b("e8"),b("e9"),s_e8); S(b("e9"),b("f1"),s_e9,X)
    S(b("f1"),b("f2"),s_f1,X); S(b("f2"),b("f3"),s_f2,X); S(b("f3"),b("f4"),s_f3); S(b("f4"),b("f5"),s_f4); S(b("f5"),b("f6"),s_f5); S(b("f6"),b("f7"),s_f6); S(b("f7"),b("g1"),s_f7,X); S(b("g1"),b("g3")-.05,s_g1,X); S(b("g3")-.05,b("g4"),s_g3,X); S(b("g4"),b("h1"),s_g4,.6); S(b("h1"),b("h2"),s_h1,.7); S(b("h2"),b("h3"),s_h2,.6); S(b("h3"),T.end+1,s_h3,.7)
    return F
if __name__=="__main__": run(make)
