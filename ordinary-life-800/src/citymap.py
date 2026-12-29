import cv2,numpy as np,math
from eng import *
class CityMap:
    """Top-down city as a big mip-mapped plate that can be panned/zoomed cheaply; waves are composited from arrival-time maps."""
    S0=5760/21333.
    def __init__(s,E,c,P,ms=None,name="map",x0=-1000.):
        import os
        s.E,s.c,s.x0=E,c,x0; fn=f"{R}/assets/plate_{name}.npy"; w,h=1920/s.S0,1080/s.S0
        if not os.path.exists(fn):
            big=np.zeros((3240,5760,3),np.uint8); D=90000.; fov=2*math.degrees(math.atan(h/2/D))
            for j in range(3):
                for i in range(3):
                    x,z=x0+(i-1)*w,(j-1)*h; im=E.render(ms or c.meshes,(x,D,z+.01),(x,0,z),up=(0,0,-1),fov=fov,near=D-2000,far=D+500,lmap=c.lm,lbox=c.box,**{**P,'vig':0.,'grain':0.,'shKey':name}); big[j*1080:(j+1)*1080,i*1920:(i+1)*1920]=im[...,:3]
            np.save(fn+f".{os.getpid()}.npy",big); os.rename(fn+f".{os.getpid()}.npy",fn)
        s.py=[np.load(fn)]
        for _ in range(3): s.py.append(cv2.pyrDown(s.py[-1]))
        y,x=np.mgrid[0:H,0:W]; r=np.hypot((x/W-.5)*1.25,y/H-.5); v=1-.42*np.clip((r-.18)/.67,0,1)**2*(3-2*np.clip((r-.18)/.67,0,1)); s.vg=(v[...,None]*np.ones(3)).astype('f4')
        D=c.drums[0]; n=512; g=np.stack(np.meshgrid(np.arange(n)+.5,np.arange(n)+.5),-1); X=(g[...,0]/n-.5)*c.box[2]; Z=(g[...,1]/n-.5)*c.box[3]; s.arr={2:c.arr.astype('f4'),1:(np.hypot(X-D[0],Z-D[1])/343).astype('f4')}
        s.edge=np.clip(np.minimum(1-np.abs(g[...,0]/n-.5)*2,1-np.abs(g[...,1]/n-.5)*2)/.07,0,1).astype('f4')
    def P(s,x,z): return ((x-s.cx)*s.k+W/2,(z-s.cz)*s.k+H/2)
    def view(s,t,h,x,z,expo=1.,wave=0,waveT=-1,waveW=1.2,**_):
        s.cx,s.cz=x,z; s.k=H/(2*h*math.tan(math.radians(20))); r=s.S0/s.k; f=math.log2(max(r,1)); l=min(int(f),2); fr=min(max(f-l,0),1); out=None
        for lv,a in ((l,1-fr),(l+1,fr)):
            if a<=.01: continue
            q=s.py[lv]; sc=s.S0/2**lv; hh,ww=q.shape[:2]; m=np.array([[sc/s.k,0,(x-s.x0)*sc+ww/2-W/2*sc/s.k],[0,sc/s.k,z*sc+hh/2-H/2*sc/s.k]],'f4'); im=cv2.warpAffine(q,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); out=im.astype('f4')*a if out is None else out+im*a
        out=cv2.multiply(out,s.vg,scale=expo)
        if wave and waveT>0:
            A=s.arr[wave]; n=A.shape[0]; w2,h2=W//2,H//2; k2=s.k/2; b=s.c.box; m=np.array([[n/b[2]/k2,0,(x/b[2]+.5)*n-w2/2*n/b[2]/k2],[0,n/b[3]/k2,(z/b[3]+.5)*n-h2/2*n/b[3]/k2]],'f4'); fl=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP
            a=cv2.warpAffine(A,m,(w2,h2),flags=fl,borderValue=1e4); e=cv2.warpAffine(s.edge,m,(w2,h2),flags=fl,borderValue=0); d=waveT-a; g=np.where(d>0,np.exp(-np.maximum(d,0)/waveW)*np.clip(d/.12,0,1)*.5+np.exp(-d*d/.03)*1.1,0)*e; g=g.astype('f4')
            g=g+cv2.GaussianBlur(g,(0,0),9)*.6; g=cv2.resize(g,(W,H)); out+=g[...,None]*np.array([235,150,60],'f4')
        rg=np.random.default_rng(int(t*24)); N=cv2.resize(rg.normal(0,3.2,(H//2,W//2)).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR); out+=N[...,None]
        return np.dstack([np.clip(out,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]).copy()
