# Usage: python3 chatmeme.py script.json out.mp4
# script.json: {"title1":"When your boss approves","title2":"your year-end leave","channel":"# team-chat","cta":"Tag your boss 😂",
#   "people":{"B":{"name":"Encik Rahim - Boss","color":[200,80,60],"ini":"ER"},"M":{"name":"Me","color":[40,140,110],"ini":"ME"}},
#   "msgs":[["B","hey"],["M","yes boss 🙏",1.2], ...],
#   optional hook shown big for the first ~2.8 s (also the cover): "hook1":"She found RM1,200 missing...","hook2":"and I had 1 minute to explain 😳"}
import json, sys, os, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
S=json.load(open(sys.argv[1])); OUT=sys.argv[2]
W,H,FPS=1080,1920,30
FD="/usr/share/fonts/truetype/google-fonts/"
def font(n,s):
    for p in [FD+n, FD+"ofl/anton/"+n]:
        if os.path.exists(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default()
fT=font("Poppins-Bold.ttf",58); fN=font("Poppins-Bold.ttf",40); fM=font("Poppins-Regular.ttf",42); fS=font("Poppins-Regular.ttf",28); fI=font("Poppins-Bold.ttf",34); fA=font("Anton-Regular.ttf",34)
EP="/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"; EMO=ImageFont.truetype(EP,109) if os.path.exists(EP) else None
P=S["people"]; msgs=S["msgs"]
HOOK=float(S.get("hook_secs",2.8 if "hook1" in S else 1.0))
times=[]; t=HOOK
for i,m in enumerate(msgs):
    gap=m[2] if len(m)>2 else 0.55+0.035*len(m[1])
    if i: t+=gap
    times.append(t)
END=t+2.2
_emo={}
def emo(ch):
    if ch not in _emo:
        e=Image.new("RGBA",(150,150)); ImageDraw.Draw(e).text((0,0),ch,font=EMO,embedded_color=True)
        bb=e.getbbox(); e=e.crop(bb) if bb else e; _emo[ch]=e.resize((46,46))
    return _emo[ch]
def is_emo(ch): return EMO is not None and (ord(ch)>=0x2190 and not (0x2000<=ord(ch)<=0x206F))
def tlen(d,s):
    return sum(52 if is_emo(c) else d.textlength(c,font=fM) for c in s)
def wrap(d,s,mx=860):
    ls=[""]
    for w in s.split(" "):
        tt=(ls[-1]+" "+w).strip()
        if tlen(d,tt)>mx and ls[-1]: ls.append(w)
        else: ls[-1]=tt
    return ls
def draw_line(im,d,x,y,s):
    for c in s:
        if c in "️": continue
        if is_emo(c): e=emo(c); im.paste(e,(int(x),int(y+8)),e); x+=52
        else: d.text((x,y),c,font=fM,fill=(232,234,237)); x+=d.textlength(c,font=fM)
tmp=Image.new("RGB",(10,10)); td=ImageDraw.Draw(tmp)
wrapped=[wrap(td,m[1]) for m in msgs]
def frame(tn):
    im=Image.new("RGB",(W,H),(26,29,33)); d=ImageDraw.Draw(im)
    blocks=[]
    for i,(m,ts) in enumerate(zip(msgs,times)):
        if ts>tn: break
        if blocks and blocks[-1][0]==m[0]: blocks[-1][1].append((i,ts))
        else: blocks.append([m[0],[(i,ts)]])
    items=[]; y=0
    for who,ls in blocks:
        items.append(("h",who,y)); y+=58
        for i,ts in ls:
            for k,ln in enumerate(wrapped[i]): items.append(("l",ln,y,ts)); y+=58
        y+=34
    base=460-max(0,y-1150)
    for it in items:
        yy=base+it[2]
        if yy<420: continue
        if it[0]=="h":
            p=P[it[1]]; d.ellipse([40,yy,124,yy+84],fill=tuple(p["color"])); d.text((82,yy+42),p["ini"],font=fI,fill=(255,255,255),anchor="mm")
            d.text((150,yy+2),p["name"],font=fN,fill=(255,255,255)); d.text((160+d.textlength(p["name"],font=fN),yy+14),S.get("time","4:47 PM"),font=fS,fill=(140,140,145))
        else:
            pop=min(1.0,(tn-it[3])/0.12); draw_line(im,d,150+int(20*(1-pop)),yy,it[1])
    d.rectangle([0,0,W,330],fill=(18,20,23))
    d.text((W/2,165),S["title1"],font=fT,fill=(255,255,255),anchor="mm"); d.text((W/2,245),S["title2"],font=fT,fill=(255,214,10),anchor="mm")
    d.rectangle([0,330,W,410],fill=(34,37,42)); d.text((40,370),S.get("channel","# team-chat"),font=fN,fill=(200,200,205),anchor="lm")
    d.text((W-40,370),"CERITA KITA",font=fA,fill=(150,150,155),anchor="rm")
    nx=[i for i,ts in enumerate(times) if ts>tn]
    if nx and times[nx[0]]-tn<0.6:
        nm=P[msgs[nx[0]][0]]["name"].split(" -")[0]; d.text((40,1790),f"{nm} is typing...",font=fS,fill=(165,165,170))
    if tn>END-1.6: d.text((W/2,1720),S.get("cta","Tag someone who needs to see this 😂").replace("😂",""),font=fN,fill=(255,214,10),anchor="mm")
    if tn<HOOK:
        h1=S.get("hook1",S["title1"]); h2=S.get("hook2",S["title2"])
        h1="".join(c for c in h1 if not is_emo(c)).strip(); h2="".join(c for c in h2 if not is_emo(c)).strip()
        fs=84
        while fs>40 and max(d.textlength(h1,font=font("Poppins-Bold.ttf",fs)),d.textlength(h2,font=font("Poppins-Bold.ttf",fs)))>980: fs-=4
        fC=font("Poppins-Bold.ttf",fs); pop=1.0
        x0=int(W/2-(W/2-30)*pop); y0=int(940-240*pop); y1=int(940+240*pop)
        d.rounded_rectangle([x0,y0,W-x0,y1],radius=40,fill=(255,214,10))
        d.text((W/2,870),h1,font=fC,fill=(18,20,23),anchor="mm"); d.text((W/2,870+fs+24),h2,font=fC,fill=(200,30,40) if "hook1" in S else (18,20,23),anchor="mm")
        if int(tn*2)%2==0 or tn<1.0: d.text((W/2,1100),"wait for the ending",font=fN,fill=(60,60,60),anchor="mm")
    return im
p=subprocess.Popen(f"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p _v.mp4",shell=True,stdin=subprocess.PIPE)
for i in range(int(END*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); p.wait()
SR=48000; N=int(END*SR); a=np.zeros(N); tt=np.arange(N)/SR
def note(f,t0,dur,g):
    i0=int(t0*SR); n=min(int(dur*SR),N-i0)
    if n<=0: return
    x=np.arange(n)/SR; env=np.minimum(1,x/0.02)*np.exp(-x*2.2)
    a[i0:i0+n]+=g*env*(np.sin(2*np.pi*f*x)+0.35*np.sin(4*np.pi*f*x)+0.15*np.sin(6*np.pi*f*x))
m2f=lambda m:440*2**((m-69)/12); Q=60/84
CH=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
b=0; t0=0.0
while t0<END:
    ch=CH[b%4]
    note(m2f(ch[0]-24),t0,4*Q,0.10)
    for k in range(4):
        for m in ch: note(m2f(m),t0+k*Q,1.2,0.025)
        kn=int((t0+k*Q)*SR); n=min(int(0.12*SR),N-kn)
        if n>0 and k%2==0: x=np.arange(n)/SR; a[kn:kn+n]+=0.18*np.sin(2*np.pi*(55+90*np.exp(-x*40))*x)*np.exp(-x*25)
    t0+=4*Q; b+=1
for i,ts in enumerate(times):
    n=int(0.09*SR); x=np.arange(n)/SR
    f=850 if msgs[i][0]==msgs[0][0] else 1250
    s=np.sin(2*np.pi*(f+600*np.exp(-x*60))*x)*np.exp(-x*45)*0.45; i0=int(ts*SR); a[i0:i0+n]+=s[:max(0,N-i0)]
fade=np.minimum(1,np.minimum(tt/0.3,(END-tt)/1.0)); a*=fade; a/=max(1e-6,np.abs(a).max())/0.8
w=wave.open("_a.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32000).astype(np.int16).tobytes()); w.close()
subprocess.run(f'ffmpeg -y -loglevel error -i _v.mp4 -i _a.wav -c:v copy -af "loudnorm=I=-15:TP=-2" -ar 48000 -c:a aac -b:a 160k -shortest "{OUT}"',shell=True,check=True)
os.remove("_v.mp4"); os.remove("_a.wav"); print(f"done {END:.1f}s -> {OUT}")
