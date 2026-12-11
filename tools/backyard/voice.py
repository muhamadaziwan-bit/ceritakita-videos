# Usage: python3 voice.py lines.json  -> voice.wav + segs.json
# lines.json: [["caption with *yellow words*", "optional spoken override or null"], ...]  (last line = next-build teaser + follow)
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
L=json.load(open(sys.argv[1]))
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
SR=24000; out=[np.zeros(int(0.4*SR))]; t=0.4; segs=[]
for i,(cap,say) in enumerate(L):
    a,sr=k.create(say or cap.replace("*",""),voice="am_michael",speed=1.0,lang="en-us"); SR=sr
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-200):nz[-1]+400]
    d=len(a)/sr; segs.append([cap,t,t+d]); out.append(a)
    gap=0.9 if cap.rstrip().endswith(("...",".*")) and i in (len(L)//2,len(L)//2+1) else 0.45
    out.append(np.zeros(int(gap*sr))); t+=d+gap
sf.write("voice.wav",np.concatenate(out),SR); json.dump({"segs":segs,"end":t+1.2},open("segs.json","w"),indent=1); print("voice",round(t,1),"s")
