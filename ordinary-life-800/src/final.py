"""assemble one film: python final.py N  -> out/<name>.mp4 (chaptered, captioned) + page/fN.K.mp4 parts + thumbnail"""
import sys,os,subprocess as sp,json,glob,math
from kit import *
n=int(sys.argv[1]); NAME={1:"1-the-city-that-locked-its-streets",2:"2-the-man-who-prayed-for-cold",3:"3-almost-nobody-died-at-thirty"}[n]
TITLE={1:"The City That Locked Its Streets",2:"The Man Who Prayed for Cold",3:"Almost Nobody Died at Thirty"}[n]
mode=sys.argv[2] if len(sys.argv)>2 else "all"
T=TL(f"f{n}"); N=int(math.ceil(T.end*FPS)); K=(N+191)//192; seg=[f"{R}/seg/film{n}/{k:04d}.mp4" for k in range(K)]; miss=[s for s in seg if not os.path.exists(s)]; assert mode=="web" or not miss,miss
lst=f"{R}/seg/film{n}.txt"; open(lst,"w").write("".join(f"file '{s}'\n" for s in seg)); out=f"{R}/out/{NAME}.mp4"
COL="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv".split()
def run(*a): sp.run(["ffmpeg","-y","-loglevel","error",*map(str,a)],check=True)
if mode in("all","master"):
    run("-f","concat","-safe","0","-i",lst,"-i",f"{R}/audio/mix{n}.wav","-i",f"{R}/out/f{n}.srt","-map","0:v","-map","1:a","-map","2:s","-c:v","libx264","-preset","slow","-crf",20,"-maxrate","9M","-bufsize","18M","-tune","film","-profile:v","high","-level","4.1","-g",48,*COL,"-af","aresample=192000,alimiter=limit=0.82:attack=2:release=60:level=false,aresample=48000","-c:a","aac","-b:a","256k","-c:s","mov_text","-metadata:s:s:0","language=eng","-metadata:s:a:0","language=eng","-metadata",f"title={TITLE}","-metadata","comment=An Ordinary Life: China, 800 AD","-movflags","+faststart","-threads",sys.argv[3] if len(sys.argv)>3 else 4,out)
def boxes(b):
    i=0
    while i<len(b):
        z=int.from_bytes(b[i:i+4],"big"); z=int.from_bytes(b[i+8:i+16],"big") if z==1 else (z or len(b)-i); yield b[i+4:i+8].decode("latin1"),i,z; i+=z
if mode in("all","web"):
    # web copy: ~1.9 Mbps (one artifact version may hold 256 MiB in all), fragmented mp4 cut into ~16 s stand-alone parts (init segment + whole fragments), so the page can stream and seek
    import shutil; w=f"{R}/seg/web{n}.mp4"; src=out if os.path.exists(out) else sys.argv[4]; th=sys.argv[3] if len(sys.argv)>3 else 4; V=["-i",src,"-map","0:v","-vf","hqdn3d=1.5:1.5:4:4","-c:v","libx264","-preset","medium","-b:v","1750k","-maxrate","4500k","-bufsize","9M","-profile:v","high","-level","4.1","-g",96,"-keyint_min",96,"-sc_threshold",0,*COL,"-threads",th,"-passlogfile",w]
    run(*V,"-pass",1,"-an","-f","null","-"); run(*V,"-pass",2,"-map","0:a","-af","adelay=2976S:all=1","-c:a","aac","-b:a","128k","-movflags","empty_moov+default_base_moof+frag_keyframe",w)
    b=open(w,"rb").read(); B=list(boxes(b)); init=b"".join(b[i:i+z] for t,i,z in B if t in("ftyp","moov")); fr=[]
    for t,i,z in B:
        if t=="moof": fr.append([i,i+z])
        elif t=="mdat": fr[-1][1]=i+z
    for q in glob.glob(f"{R}/page/f{n}.*.mp4"): os.remove(q)
    size=[]; NP=4 # fragments (4 s each) per part
    for k in range(0,len(fr),NP):
        q=init+b"".join(b[i:j] for i,j in fr[k:k+NP]); open(f"{R}/page/f{n}.{k//NP}.mp4","wb").write(q); size.append(len(q))
    shutil.copy(f"{R}/out/f{n}.vtt",f"{R}/page/f{n}.vtt"); a=init[init.find(b"avcC")+5:][:3].hex(); J=f"{R}/page/films.json"; F=json.load(open(J)); d=float(sp.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",w]))
    F[n-1].update(d=round(d,3),n=len(size),step=NP*96/FPS,mime=f'video/mp4; codecs="avc1.{a}, mp4a.40.2"'); json.dump(F,open(J,"w"),ensure_ascii=False,indent=1); print(len(fr),F[n-1]["n"],"parts",sum(size)/1e6,"MB max",max(size)/1e6,F[n-1]["mime"],d)
