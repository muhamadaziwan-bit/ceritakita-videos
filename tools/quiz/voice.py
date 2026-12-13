# Usage: python3 voice.py qs.py "animal quiz"  -> voice.wav + tl.json  (needs kokoro-v1.0.onnx + voices-v1.0.bin here)
import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
import sys
exec(open(sys.argv[1]).read()); TOPIC=sys.argv[2]  # e.g. "animal quiz"
n=len(Q); g=int(round(n*0.75))
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
SR=24000; out=[]; t=0.0
def say(txt,v="af_heart",sp=1.0):
    a,_=k.create(txt,voice=v,speed=sp,lang="en-us"); nz=np.where(np.abs(a)>0.01)[0]; return a[max(0,nz[0]-200):nz[-1]+400]
def add(a): 
    global t; out.append(a); t+=len(a)/SR
def sil(s): add(np.zeros(int(s*SR)))
tl={"intro":None,"q":[],"outro":None}
sil(0.6); a0=t; add(say(f"Welcome to the Cerita Kita {TOPIC}! {n} questions. Count how many you get right. Ready? Let's go!")); tl["intro"]=[0,t+0.6]; sil(0.6)
for i,(q,A,B,c,rev) in enumerate(Q):
    s=t; add(say(f"Number {i+1}. {q.split('! ',1)[1] if q.startswith(('HALFWAY! ','LAST ONE! ')) else q}")); qe=t
    sil(6.0); ce=t
    add(say(rev)); re=t; sil(0.7)
    tl["q"].append([s,qe,ce,re,t])
s=t; add(say(f"How many did you get right? {g} or more, you're a genius! Tell me your score in the comments, and subscribe for the next quiz!")); sil(2.0); tl["outro"]=[s,t]
sf.write("voice.wav",np.concatenate(out),SR); tl["end"]=t; json.dump(tl,open("tl.json","w")); print(round(t/60,2),"min")
