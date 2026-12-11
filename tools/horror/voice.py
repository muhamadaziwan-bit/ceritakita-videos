# Usage: python3 voice.py script.py  -> voice.wav + segs.json  (script.py defines S=[(scene,text)|("CH","CHAPTER n · TITLE")])
import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import sys
exec(open(sys.argv[1] if len(sys.argv)>1 else "script.py").read())
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
SR=24000; out=[np.zeros(int(1.0*SR))]; t=1.0; segs=[]
import re
for sc,txt in S:
    if sc=="CH":
        segs.append([sc,txt,t,t+4.0]); out.append(np.zeros(int(4.0*SR))); t+=4.0; continue
    # split into sentences for subtitle timing
    sents=re.split(r'(?<=[.?!"])\s+(?=[A-Z"])',txt)
    for s_ in sents:
        a,sr=k.create(s_.replace("...",","),voice="am_michael",speed=0.9,lang="en-us")
        nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-200):nz[-1]+600]
        d=len(a)/SR; segs.append([sc,s_,t,t+d]); out.append(a); t+=d
        g=0.45 if not s_.endswith(("...","\"")) else 0.8
        out.append(np.zeros(int(g*SR))); t+=g
    out.append(np.zeros(int(0.5*SR))); t+=0.5
out.append(np.zeros(int(3*SR))); t+=3
sf.write("voice.wav",np.concatenate(out),SR); json.dump({"segs":segs,"end":t},open("segs.json","w"),indent=0); print(round(t/60,2),"min")
