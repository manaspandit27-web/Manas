import sys,importlib
from eng import *; m=importlib.import_module(sys.argv[1]); F=m.make(Eng())
for a,b,fn,x in F.S: print(round(a,2),round(b,2),getattr(fn,"__name__","?"),"chunks",int(a*24)//192,int((b+1)*24)//192, fn.__code__.co_names[:4] if fn.__name__=="<lambda>" else "")
