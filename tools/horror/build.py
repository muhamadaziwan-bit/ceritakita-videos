# Usage: python3 build.py "TITLE" "SUBTITLE" out.mp4   (needs sc_<scene>.png 2400x1350 for every scene in segs.json, plus voice.wav and segs.json)
# Scenes named lamp/match/living get a light flicker; storm/match get rain; match gets a heartbeat; house/road/pakmat/dawn/buyer/end get crickets. Edit those name lists for a new story.
import json, subprocess, os, sys, numpy as np, wave
TITLE,SUB,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
from PIL import Image, ImageDraw, ImageFont
S=json.load(open("segs.json")); segs=S["segs"]; END=S["end"]
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
# timeline of blocks
blocks=[]
for sc,txt,a,b in segs:
    key=sc if sc!="CH" else "CH:"+txt
    if blocks and blocks[-1][0]==key: blocks[-1][2]=b
    else: blocks.append([key,a,b])
blocks[0][1]=0
for i in range(len(blocks)-1): blocks[i][2]=blocks[i+1][1]
blocks[-1][2]=END
os.makedirs("clips",exist_ok=True)
def chapter_png(txt,path):
    im=Image.new("RGB",(1920,1080),(4,3,6)); d=ImageDraw.Draw(im)
    n,title=txt.split(" · ")
    d.text((960,470),n,font=ImageFont.truetype(FB,48),fill=(150,150,160),anchor="mm")
    d.text((960,570),title,font=ImageFont.truetype(FB,96),fill=(200,30,40),anchor="mm")
    d.line([(760,650),(1160,650)],fill=(120,20,25),width=4); im.save(path)
lst=open("clips/list.txt","w")
for i,(key,a,b) in enumerate(blocks):
    dur=b-a; out=f"clips/c{i:03d}.mp4"
    if key.startswith("CH:"):
        chapter_png(key[3:],f"clips/ch{i}.png")
        vf=f"format=yuv420p,fade=t=in:st=0:d=0.6,fade=t=out:st={dur-0.6:.2f}:d=0.6"
        cmd=["ffmpeg","-y","-loglevel","error","-loop","1","-framerate","24","-t",f"{dur:.3f}","-i",f"clips/ch{i}.png","-vf",vf]
    else:
        dirn=i%4
        xs={0:"480*t/%f"%dur,1:"480-480*t/%f"%dur,2:"240",3:"240"}[dirn]
        ys={0:"135",1:"135",2:"270*t/%f"%dur,3:"270-270*t/%f"%dur}[dirn]
        flick=",eq=brightness='0.03*sin(t*9)+0.02*sin(t*23)'" if key in ("lamp","match","living") else ""
        vf=f"crop=1920:1080:'{xs}':'{ys}',vignette=PI/4.5{flick},format=yuv420p,fade=t=in:st=0:d=0.5"
        cmd=["ffmpeg","-y","-loglevel","error","-loop","1","-framerate","24","-t",f"{dur:.3f}","-i",f"sc_{key}.png","-vf",vf]
    cmd+=["-c:v","libx264","-preset","veryfast","-crf","21","-r","24",out+".tmp.mp4"]
    subprocess.run(cmd,check=True); os.rename(out+".tmp.mp4",out); lst.write(f"file 'c{i:03d}.mp4'\n")
lst.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","clips/list.txt","-c","copy","video_raw.mp4"],check=True)
# subtitles
def ts(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","","[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Sub,Poppins,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,1,2,160,160,70,1",
"Style: Title,Poppins,110,&H002A1EC8,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,2,0,1,6,2,8,60,60,120,1",
"Style: Sub2,Poppins,40,&H00DDDDDD,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,4,0,1,3,1,8,60,60,250,1",
"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
f"Dialogue: 0,{ts(0.5)},{ts(9)},Title,,0,0,0,,{{\\fad(800,800)}}{TITLE}",
f"Dialogue: 0,{ts(1.2)},{ts(9)},Sub2,,0,0,0,,{{\\fad(800,800)}}{SUB}"]
for sc,txt,a,b in segs:
    if sc=="CH": continue
    words=txt.split(); lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)>48 and cur: lines.append(cur); cur=w
        else: cur=(cur+" "+w).strip()
    lines.append(cur)
    # max 2 lines per card
    cards=[lines[k:k+2] for k in range(0,len(lines),2)]; tot=sum(len(" ".join(c)) for c in cards); t0=a
    for c in cards:
        t1=t0+(b-a)*len(" ".join(c))/tot
        ass.append(f"Dialogue: 0,{ts(t0)},{ts(t1)},Sub,,0,0,0,,"+"\\N".join(c).replace('"','\u201c',1).replace('"','\u201d',1))
        t0=t1
open("subs.ass","w").write("\n".join(ass))
# ambient audio
SR=48000; N=int(END*SR); amb=np.zeros(N); t=np.arange(N)/SR; rng=np.random.default_rng(1)
amb+=0.05*np.sin(2*np.pi*55*t)*(0.6+0.4*np.sin(2*np.pi*0.05*t))+0.035*np.sin(2*np.pi*82.4*t+1)*(0.5+0.5*np.sin(2*np.pi*0.031*t))
def span(names):
    m=np.zeros(N)
    for key,a,b in blocks:
        if key in names:
            i0,i1=int(a*SR),int(b*SR); m[i0:i1]=1
    k=int(1.5*SR); c=np.cumsum(np.concatenate([[0],m])); h=k//2
    lo=np.clip(np.arange(N)-h,0,N); hi=np.clip(np.arange(N)+h,0,N); return (c[hi]-c[lo])/k
# crickets
cr=np.zeros(N)
for s0 in np.arange(0,END,0.35):
    if rng.random()<0.6:
        i0=int((s0+rng.random()*0.2)*SR); n=int(0.06*SR)
        if i0+n<N: x=np.arange(n)/SR; cr[i0:i0+n]+=np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*40*x)>0)*np.hanning(n)*0.03
amb+=cr*span(["house","road","pakmat","dawn","buyer","end"])
# rain (filtered noise)
noise=rng.standard_normal(N); k=12; c=np.cumsum(np.concatenate([[0],noise])); rain=(c[k:]-c[:-k])[:N]; rain=np.pad(rain,(0,N-len(rain)))/k*0.12
amb+=rain*span(["storm","match"])+rain*0.4*span(["roof"])
# heartbeat in match scenes
hb=np.zeros(N)
for key,a,b in blocks:
    if key=="match":
        for s0 in np.arange(a,b,0.85):
            for off,g in ((0,0.5),(0.22,0.35)):
                i0=int((s0+off)*SR); n=int(0.12*SR)
                if i0+n<N: x=np.arange(n)/SR; hb[i0:i0+n]+=g*np.sin(2*np.pi*50*x)*np.exp(-x*30)
amb+=hb*0.6
# silence the drone during chapter cards slightly lower
amb*=np.minimum(1,np.minimum(t/2,(END-t)/3)); amb/=max(1e-6,np.abs(amb).max())/0.6
w=wave.open("amb.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((amb*32000).astype(np.int16).tobytes()); w.close()
print("blocks",len(blocks))
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video_raw.mp4","-i","voice.wav","-i","amb.wav","-filter_complex",
 "[0:v]ass=subs.ass[v];[1:a]aresample=48000,volume=1.5[vo];[2:a]volume=0.35[am];[vo][am]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
 "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","21","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","-shortest",OUT+".tmp.mp4"],check=True)
os.rename(OUT+".tmp.mp4",OUT)
print("CHAPTERS:"); print("0:00 Intro")
for key,a,b2 in blocks:
    if key.startswith("CH:"): print(f"{int(a//60)}:{int(a%60):02d}",key[3:].split(" · ")[1].title())
print("done",OUT)
