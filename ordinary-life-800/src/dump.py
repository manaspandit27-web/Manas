import numpy as np; from eng import *; import film3, city
E=Eng(); F=film3.make(E)
def find(fn,name,seen=set()):
    for n,c in zip(fn.__code__.co_freevars,fn.__closure__ or ()):
        if n==name: return c.cell_contents
    for c in fn.__closure__ or ():
        v=c.cell_contents
        if callable(v) and hasattr(v,"__code__") and id(v) not in seen:
            seen.add(id(v)); r=find(v,name)
            if r is not None: return r
TD=None
for s in F.S:
    TD=find(s[2],"TD") if TD is None else TD
c=city.City(E); np.savez("../audio/cues.npz",TD=TD,dt=c.dt,arrmax=c.arr.max(),drums=np.array(c.drums)); print(np.sort(TD)[:5],np.sort(c.dt))
