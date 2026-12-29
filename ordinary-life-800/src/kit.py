import skia, uharfbuzz as hb, json, re, math, sys, os, subprocess, numpy as np
from eng import W,H,R,ss,ease,eout,clamp,lerp
FPS=24
C=lambda h,a=1.: skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),int(255*clamp(a)))
INK,CREAM,AMBER,GREEN,BLUE,RED,GREY="#0F0D0C","#F3E8D3","#EDA244","#8FB06A","#6E9BCB","#D2492F","#9C9184"
FD=f"{R}/assets/fonts/"; _F={}
def face(n):
    if n not in _F: b=hb.Blob.from_file_path(FD+n+".ttf"); f=hb.Face(b); _F[n]=(skia.Typeface.MakeFromFile(FD+n+".ttf"),hb.Font(f),f.upem)
    return _F[n]
_S={}
def shape(s,n,size,track=0.):
    k=(s,n,round(size,2),track)
    if k in _S: return _S[k]
    tf,hf,up=face(n); b=hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hf,b,{"kern":True,"liga":track==0,"lnum":True}); x=0; g=[]; X=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions): g.append(i.codepoint); X.append(x+p.x_offset*size/up); x+=p.x_advance*size/up+track
    f=skia.Font(tf,size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); tb=skia.TextBlob.MakeFromPosTextH(np.array(g,np.uint16).tobytes(),X,0,f,skia.TextEncoding.kGlyphID) if g else None
    if len(_S)>4000: _S.clear()
    _S[k]=(tb,x-track); return _S[k]
def width(s,n,size,track=0.): return shape(s,n,size,track)[1]
SANS,BOLD,XB,COND,SER,SERI,SERB,KAI,KAIB="Archivo-500","Archivo-700","ArchivoX-800","ArchivoC-600","News-400","News-400i","News-600","Kai-400","Kai-700"
class Cv:
    def __init__(s,img):
        s.a=img; s.sf=skia.Surface(s.a,colorType=skia.kRGBA_8888_ColorType) ; s.c=s.sf.getCanvas()
    def text(s,t,x,y,size=40,font=SANS,col=CREAM,a=1.,al="l",track=0.,sh=.6):
        if a<=.003 or not t: return 0
        if font not in (KAI,KAIB) and any('\u3000'<=c<='\u9fff' for c in t): # mixed scripts: run-by-run fallback
            runs=[m.group(0) for m in re.finditer('[\u3000-\u9fff]+|[^\u3000-\u9fff]+',t)]; W_=[width(q,KAI if '\u3000'<=q[0]<='\u9fff' else font,size,track) for q in runs]; tot=sum(W_); x-=tot/2 if al=="c" else tot if al=="r" else 0
            for q,wd in zip(runs,W_): s.text(q,x,y,size,KAI if '\u3000'<=q[0]<='\u9fff' else font,col,a,"l",track,sh); x+=wd
            return tot
        tb,w=shape(t,font,size,track)
        if tb is None: return 0
        x0=x-(w/2 if al=="c" else w if al=="r" else 0)
        if sh>0: s.c.drawTextBlob(tb,x0,y+size*.03,skia.Paint(Color=C("#000000",a*sh),AntiAlias=True,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,max(1.5,size*.12))))
        s.c.drawTextBlob(tb,x0,y,skia.Paint(Color=C(col,a),AntiAlias=True)); return w
    def rect(s,x,y,w,h,col=CREAM,a=1.,r=0.,stroke=0.,blur=0.):
        if a<=.003 or w<=0 or h<=0: return
        p=skia.Paint(Color=C(col,a),AntiAlias=True)
        if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
        s.c.drawRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r,p)
    def circ(s,x,y,r,col=CREAM,a=1.,stroke=0.,blur=0.):
        if a<=.003 or r<=0: return
        p=skia.Paint(Color=C(col,a),AntiAlias=True)
        if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
        s.c.drawCircle(x,y,r,p)
    def line(s,pts,col=CREAM,a=1.,w=3.,dash=None,frac=1.,cap=True):
        if a<=.003 or len(pts)<2: return
        P=np.asarray(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; E=L[-1]*clamp(frac)
        if E<=0: return
        q=skia.Path(); q.moveTo(*P[0])
        for i in range(1,len(P)):
            if L[i]<=E: q.lineTo(*P[i])
            else: t=(E-L[i-1])/(L[i]-L[i-1]); q.lineTo(*(P[i-1]+(P[i]-P[i-1])*t)); break
        p=skia.Paint(Color=C(col,a),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap)
        if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash),0))
        s.c.drawPath(q,p)
    def poly(s,pts,col,a=1.):
        q=skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close(); s.c.drawPath(q,skia.Paint(Color=C(col,a),AntiAlias=True))
    def scrim(s,side="l",a=.75,size=.6,col="#000000"):
        if a<=0: return
        P={"l":((0,0),(W*size,0)),"r":((W,0),(W*(1-size),0)),"b":((0,H),(0,H*(1-size))),"t":((0,0),(0,H*size))}[side]
        s.c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*P[0]),skia.Point(*P[1])],[C(col,a),C(col,a*.6),C(col,0)],[0.,.45,1.])))
    def dim(s,a,col="#000000"): s.c.drawPaint(skia.Paint(Color=C(col,a))) if a>.003 else None
    def tag(s,t,a=1.,x=90,y=H-74): # source tag
        if a<=.003: return
        s.rect(x,y-20,4,26,AMBER,a); s.text(t,x+18,y,23,SANS,CREAM,a*.88,track=.3)
    def seal(s,t,x,y,sz=74,a=1.):
        if a<=.003: return
        s.rect(x,y,sz,sz,"#B5321F",a,r=6); n=len(t)
        for i,ch in enumerate(t): q=sz*(.72 if n==1 else .42); s.text(ch,x+sz/2 if n==1 else x+sz*(.74 if i<2 else .26),y+(sz*.76 if n==1 else sz*(.44 if i%2==0 else .87)),q,KAIB,"#F6E9D4",a,"c",sh=0)
    def vtext(s,t,x,y,size,a_of,col=CREAM,font=KAI,lead=1.12): # vertical column, a_of(i)->alpha
        for i,ch in enumerate(t):
            a=a_of(i)
            if a>0: s.text(ch,x,y+size*(.86+i*lead),size,font,col,a,"c",sh=.7)
class TL:
    def __init__(s,f):
        s.f=f; s.b={b["id"]:b for b in json.load(open(f"{R}/audio/{f}.w.json"))}; s.L=list(s.b.values()); s.end=s.L[-1]["end"]
    def t0(s,i): return s.b[i]["t0"]
    def t1(s,i): return s.b[i]["t1"]
    def e(s,i): return s.b[i]["end"]
    def w(s,i,word,n=0,end=False):
        z=[x for x in s.b[i]["words"] if re.sub(r"[^a-z0-9]","",x[0].lower()).startswith(word.lower())]
        if len(z)<=n: raise KeyError((s.f,i,word,n))
        return z[n][2 if end else 1]
    def quote(s,cv,i,t,x,y,size=58,maxw=1000,font=SERI,lead=1.28,col=CREAM,al="l",a=1.,hold=.45):
        """word-synchronised quote. fades with the beat end."""
        b=s.b[i]; words=b["words"]; sp=width(" ",font,size) or size*.25; lines=[[]]; w=0
        for q in words:
            z=width(q[0],font,size)
            if w+z>maxw and lines[-1]: lines.append([]); w=0
            lines[-1].append((q,w,z)); w+=z+sp
        out=1-ss(b["end"]-.05,b["end"]+hold,t); 
        for k,l in enumerate(lines):
            tot=l[-1][1]+l[-1][2]; x0=x-(tot/2 if al=="c" else 0)
            for q,wx,z in l: v=ss(q[1]-.12,q[1]+.28,t); cv.text(q[0],x0+wx,y+k*size*lead+(1-v)*10,size,font,col,v*out*a,sh=.75)
        return len(lines)
def title(cv,t,big,zh,sub,seal_="長安"):
    """t seconds into title, 0..4.2"""
    a=ss(.1,.9,t)*(1-ss(3.7,4.2,t)); cv.dim(.50*a); y=H/2
    for i,ch in enumerate(zh): cv.text(ch,430,y-40+i*250,250,KAIB,AMBER,ss(.15+i*.35,.95+i*.35,t)*a,"c",sh=.8)
    cv.line([(640,y-230),(640,y+250)],CREAM,a*.5,2,frac=ease((t-.4)/1.2))
    cv.text("AN ORDINARY LIFE  ·  CHINA, 800 AD",720,y-190,27,BOLD,AMBER,ss(.7,1.3,t)*a,track=4.5)
    for i,l in enumerate(big): v=ss(.75+i*.22,1.5+i*.22,t); cv.text(l,720,y-70+i*108+(1-v)*18,98,SERB,CREAM,v*a,track=-1)
    cv.text(sub,720,y-70+len(big)*108+4,34,SER,CREAM,ss(1.5,2.2,t)*a*.8); cv.seal(seal_,1690,y+150,88,ss(2.0,2.25,t)*a)
class Film:
    def __init__(s,f,E): s.tl=TL(f); s.E=E; s.S=[]  # shots: (start,end,fn,fadein)
    def shot(s,a,b,fn,x=0.): s.S.append((a,b,fn,x))
    def frame(s,t):
        k=max(i for i,q in enumerate(s.S) if q[0]<=t+1e-6); a,b,fn,x=s.S[k]; im=fn(t,(t-a)/max(b-a,1e-6))
        if x>0 and k>0 and t<a+x: # cross dissolve from previous shot
            p=s.S[k-1]; q=s.frame_of(p,t); u=ease((t-a)/x); im=(im.astype(np.float32)*u+q.astype(np.float32)*(1-u)).astype(np.uint8)
        return im
    def frame_of(s,p,t): return p[2](t,(t-p[0])/max(p[1]-p[0],1e-6))
def run(make):
    """film.py still t1,t2..  |  film.py seg a b out"""
    import time; from PIL import Image
    from eng import Eng
    m=sys.argv[1]; E=Eng(); F=make(E); 
    if m=="still":
        for i,t in enumerate(sys.argv[3].split(",")):
            z=time.time(); im=F.frame(float(t)); Image.fromarray(im[...,:3]).resize((960,540),3).save(f"{R}/out/{sys.argv[2]}_{i:02d}.jpg",quality=88); print(t,round(time.time()-z,2),flush=True)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","10","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-vf","scale=out_color_matrix=bt709:out_range=tv","-threads","1",out+".part.mp4"],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(F.frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(out+".part.mp4",out); print("SEG",out,flush=True)
def sources(cv,t,T0,lines): # end card
    a=ss(T0,T0+.8,t); cv.dim(a*.72)
    cv.text("SOURCES",150,250,26,BOLD,AMBER,a,track=5)
    for i,l in enumerate(lines): cv.text(l,150,310+i*46,29,SER,CREAM,ss(T0+.15+i*.06,T0+.7+i*.06,t)*.93)
