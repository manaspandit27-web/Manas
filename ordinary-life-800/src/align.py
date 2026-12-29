import json,sys,re,os,warnings; warnings.filterwarnings("ignore")
from faster_whisper import WhisperModel
import difflib,soundfile as sf
from scipy.signal import resample_poly
R=os.environ.get("LIFE800",os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
m=WhisperModel("base.en",device="cpu",compute_type="int8",cpu_threads=2)
n=lambda w:re.sub(r"[^a-z0-9]","",w.lower())
f=sys.argv[1]; T=json.load(open(f"{R}/audio/{f}.json")); bad=[]
for b in T:
    if not b["text"]: continue
    a,_sr=sf.read(b["wav"]); a=resample_poly(a,2,3).astype("float32")
    seg,_=m.transcribe(a,word_timestamps=True,beam_size=3,initial_prompt="Tang China, Chang'an, Bai Juyi, Han Yu.")
    H=[(n(w.word),w.start,w.end) for s in seg for w in s.words]
    C=b["cap"].split(); c=[n(w) for w in C]; h=[x[0] for x in H]; d=b["t1"]-b["t0"]
    tm=[None]*len(c)
    sm=difflib.SequenceMatcher(None,c,h,autojunk=False)
    for i,j,k in sm.get_matching_blocks():
        for q in range(k): tm[i+q]=(H[j+q][1],H[j+q][2])
    # interpolate gaps
    L=sum(len(x)+1 for x in c); 
    for i in range(len(c)):
        if tm[i] is None:
            p=next((tm[k][1] for k in range(i-1,-1,-1) if tm[k]),0); 
            jn=next((k for k in range(i+1,len(c)) if tm[k]),None); e=tm[jn][0] if jn is not None else d; cnt=(jn or len(c))-i
            tm[i]=(p,p+max(.05,(e-p)/cnt))
    b["words"]=[[C[i],round(b["t0"]+tm[i][0],3),round(b["t0"]+tm[i][1],3)] for i in range(len(C))]
    r=sm.ratio()
    if r<.9: bad.append((b["id"],round(r,2)," ".join(h)[:170]))
json.dump(T,open(f"{R}/audio/{f}.w.json","w"),ensure_ascii=False); print(f,"done; low-match:"); [print("  ",x) for x in bad]
