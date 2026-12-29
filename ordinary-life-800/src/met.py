import json,urllib.request,urllib.parse,concurrent.futures as cf,sys
H={"User-Agent":"Mozilla/5.0"}
def g(u):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=15))
    except Exception as e: return {"err":str(e)}
b="https://collectionapi.metmuseum.org/public/collection/"
if __name__=="__main__":
  r=g(b+"v1.1/search?hasImages=true&dateBegin=580&dateEnd=920&departmentId=6&q=Tang&limit=200"); print({k:(v if not isinstance(v,list) else len(v)) for k,v in r.items()})
  ids=r.get("objectIDs") or []
  for q in ["ox cart","figure attendant","farmer","woman","granary","camel groom","merchant","coin"]:
      ids+= (g(b+"v1.1/search?hasImages=true&dateBegin=580&dateEnd=920&departmentId=6&limit=60&q="+urllib.parse.quote(q)).get("objectIDs") or [])
  ids=list(dict.fromkeys(ids))[:330]
  with cf.ThreadPoolExecutor(6) as ex: o=list(ex.map(lambda i:g(b+f"v1/objects/{i}"),ids))
  o=[x for x in o if x.get("isPublicDomain") and x.get("primaryImage")]
  json.dump(o,open("met.json","w"))
  for x in o: print(x["objectID"],x["title"][:55],"|",x["objectDate"][:28],"|",x["medium"][:38])
  