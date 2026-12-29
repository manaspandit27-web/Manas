"""render worker: python render.py film [chunk]  -- several may run at once; chunks are claimed with mkdir."""
import sys,os,subprocess,importlib,glob,time
from kit import *; from eng import Eng
f=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 192; num=f[-1]; d=f"{R}/seg/{f}"; os.makedirs(d,exist_ok=True); tl=TL("f"+num); N=int(math.ceil(tl.end*FPS)); F=None
for k in range(0,(N+n-1)//n):
    o=f"{d}/{k:04d}.mp4"
    try: os.mkdir(o+".lock")
    except FileExistsError: continue
    if os.path.exists(o): continue
    if F is None: F=importlib.import_module(f).make(Eng())
    z=time.time(); a,b=k*n,min(N,(k+1)*n)
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","11","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-threads","1",o+".part.mp4"],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(F.frame(i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(o+".part.mp4",o); print(f,k,b-a,round(time.time()-z),flush=True)
