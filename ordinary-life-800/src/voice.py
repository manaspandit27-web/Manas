import numpy as np, onnxruntime as ort, json, re, os, soundfile as sf
R=os.environ.get("LIFE800",os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from phonemizer.backend.espeak.wrapper import EspeakWrapper
import espeakng_loader
EspeakWrapper.set_library(espeakng_loader.get_library_path()); 
try: EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
except Exception: pass
from misaki import espeak
V=json.load(open(f"{R}/models/tokenizer.json"))["model"]["vocab"]
so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get("TT","4"))
S=None
def sess():
    global S
    if S is None: S=ort.InferenceSession(f"{R}/models/model.onnx",so,providers=["CPUExecutionProvider"])
    return S
G={}
def g2p(text,british=False):
    k="b" if british else "a"
    if k not in G: G[k]=espeak.EspeakFallback(british=british) if False else espeak.EspeakG2P(language="en-gb" if british else "en-us")
    r=G[k](text); return r[0] if isinstance(r,tuple) else r
def say(text,voice="am_michael",speed=1.0,ph=None):
    p=ph or g2p(text,voice.startswith("b"))
    ids=[V[c] for c in p if c in V]
    vs=np.fromfile(f"{R}/models/{voice}.bin",dtype=np.float32).reshape(-1,1,256)
    st=vs[min(len(ids),len(vs)-1)]
    n=[i.name for i in sess().get_inputs()]
    out=sess().run(None,{n[0]:np.array([[0]+ids+[0]],dtype=np.int64),n[1]:st,n[2]:np.array([speed],dtype=np.float32)})[0].squeeze()
    return out.astype(np.float32),p
