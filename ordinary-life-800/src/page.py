import json,sys; from kit import R
d=sys.argv[1] if len(sys.argv)>1 else "page"; s=open(f"{R}/page/index.tpl.html").read(); F=json.load(open(f"{R}/{d}/films.json"))
open(f"{R}/{d}/index.html","w").write(s.replace("/*MANIFEST*/[]",json.dumps(F,ensure_ascii=False,indent=1)))
