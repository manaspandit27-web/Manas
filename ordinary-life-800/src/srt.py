import re,sys; from kit import TL,R
def ts(x,c=","): x=max(0,x); return f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d}{c}{int(round((x%1)*1000))%1000:03d}"
def rest(W_,i): # words left in this sentence
    o=[]
    for q in W_[i+1:]:
        o.append(q)
        if re.search(r"[.?!]$",q[0]): break
    return o
def cues(n):
    T=TL(f"f{n}"); out=[]
    for x in T.L:
        W_=x.get("words",[]); cur=[]
        def flush():
            if cur: out.append([cur[0][1],cur[-1][2]+.25,("“" if 0 else "")+" ".join(q[0] for q in cur),x["v"]]); cur.clear()
        for i,q in enumerate(W_):
            cur.append(q); L=len(" ".join(z[0] for z in cur)); 
            if re.search(r"[.?!]$",q[0]) and L>=24 or (L>=62 and not (L+len(' '.join(z[0] for z in rest(W_,i)))<=84)) or (re.search(r"[,.]$",q[0]) and L>=42 and len(rest(W_,i))>2): flush()
        flush()
    for a,b in zip(out,out[1:]): a[1]=min(a[1],b[0]-.02) if b[0]-a[1]<.0 else a[1]
    return out
def wrap(s):
    if len(s)<=42: return s
    w=s.split(); best=min(range(1,len(w)),key=lambda i:abs(len(" ".join(w[:i]))-len(" ".join(w[i:])))); return " ".join(w[:best])+"\n"+" ".join(w[best:])
for n in (1,2,3):
    c=cues(n); open(f"{R}/out/f{n}.srt","w").write("\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{wrap(('<i>'+t+'</i>') if v=='Q' else t)}\n" for i,(a,b,t,v) in enumerate(c))); open(f"{R}/out/f{n}.vtt","w").write("WEBVTT\n\n"+"\n".join(f"{ts(a,'.')} --> {ts(b,'.')}{' line:6%' if v=='Q' else ''}\n{wrap(('<i>'+t+'</i>') if v=='Q' else t)}\n" for a,b,t,v in c)); bad=[x for x in c if x[1]<=x[0] or x[1]-x[0]<.35]; print(n,len(c),"bad",bad,"maxlen",max(len(x[2]) for x in c))
