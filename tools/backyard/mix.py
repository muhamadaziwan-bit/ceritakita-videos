# Usage: python3 mix.py out.mp4   (needs video.mp4, voice.wav, segs.json) -> soft synth music bed + voice, loudnorm
import json, sys, subprocess, wave, numpy as np
END=json.load(open("segs.json"))["end"]; SR=48000; N=int(END*SR); a=np.zeros(N)
def note(f,t0,dur,g):
    i0=int(t0*SR); n=min(int(dur*SR),N-i0)
    if n<=0: return
    x=np.arange(n)/SR; env=np.minimum(1,x/0.01)*np.exp(-x*3.0)
    a[i0:i0+n]+=g*env*(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))
m2f=lambda m:440*2**((m-69)/12); Q=60/100
CH=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]; t0=0; b=0
while t0<END:
    ch=CH[b%4]; note(m2f(ch[0]-24),t0,4*Q,0.12)
    for k in range(8): note(m2f(ch[k%3]+12*(k%2)),t0+k*Q/2,0.5,0.05)
    t0+=4*Q; b+=1
tt=np.arange(N)/SR; a*=np.minimum(1,np.minimum(tt/0.5,(END-tt)/2.0)); a/=max(1e-6,np.abs(a).max())/0.8
w=wave.open("_m.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32000).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video.mp4","-i","voice.wav","-i","_m.wav","-filter_complex",
 "[1:a]aresample=48000,volume=1.6[v];[2:a]volume=0.10[m];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-2:LRA=11[a]",
 "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-shortest",sys.argv[1]],check=True); print("done",sys.argv[1])
