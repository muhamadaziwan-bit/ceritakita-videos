# Usage: python3 render.py qs.py "ANIMAL QUIZ" out.mp4   (after voice.py; ~1 min render per minute of video)
# qs.py: Q=[(question, (emojiA,LABEL_A), (emojiB,LABEL_B), correct 0/1, reveal line), ...]; emoji must be single Noto Color Emoji characters
import json, math, subprocess, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
exec(open(sys.argv[1]).read()); TL=json.load(open("tl.json")); TITLE=sys.argv[2]; OUT=sys.argv[3]  # TITLE e.g. "ANIMAL QUIZ"
n=len(Q); g1=int(n*0.4); g2=int(round(n*0.75))
W,H,FPS=1920,1080,24
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"; FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
EMO=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
def F(s,p=FB): return ImageFont.truetype(p,s)
PAL=[(66,96,245),(30,170,120),(245,170,30),(230,80,110),(140,80,220),(20,160,200)]
_e={}
def emo(ch,size):
    k=(ch,size)
    if k not in _e:
        e=Image.new("RGBA",(160,160)); ImageDraw.Draw(e).text((10,10),ch,font=EMO,embedded_color=True)
        e=e.crop(e.getbbox()); s=size/max(e.size); _e[k]=e.resize((int(e.size[0]*s),int(e.size[1]*s)),Image.LANCZOS)
    return _e[k]
def bgimg(col):
    im=Image.new("RGB",(W,H),col); d=ImageDraw.Draw(im); dark=tuple(max(0,c-25) for c in col)
    for x in range(-H,W,90): d.line([(x,H),(x+H,0)],fill=dark,width=28)
    v=Image.new("L",(W,H),0); ImageDraw.Draw(v).ellipse([-300,-250,W+300,H+250],fill=255); v=v.filter(ImageFilter.GaussianBlur(150))
    return Image.composite(im,Image.new("RGB",(W,H),tuple(max(0,c-70) for c in col)),v)
def tw(d,xy,t,f,fill=(255,255,255),st=6,anchor="mm"): d.text(xy,t,font=f,fill=fill,stroke_width=st,stroke_fill=(25,25,40),anchor=anchor)
CX=[620,1300]; CY=540; CS=520
def card(im,i,A,state):  # state: None, 'right','wrong'
    d=ImageDraw.Draw(im); x,y=CX[i],CY; s=CS//2
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([x-s+12,y-s+18,x+s+12,y+s+18],radius=40,fill=(0,0,0,90))
    im.paste(Image.alpha_composite(im.convert("RGBA"),sh.filter(ImageFilter.GaussianBlur(12))).convert("RGB")); d=ImageDraw.Draw(im)
    bd=(60,200,90) if state=="right" else ((220,60,60) if state=="wrong" else (255,255,255))
    d.rounded_rectangle([x-s,y-s,x+s,y+s],radius=40,fill=(255,255,255),outline=bd,width=14 if state else 0)
    e=emo(A[0],330); im.paste(e,(x-e.size[0]//2,y-40-e.size[1]//2),e); d=ImageDraw.Draw(im)
    d.rounded_rectangle([x-s+30,y+s-120,x+s-30,y+s-35],radius=22,fill=(30,30,50)); d.text((x,y+s-78),A[1],font=F(46),fill=(255,255,255),anchor="mm")
    if state=="wrong":
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ov).rounded_rectangle([x-s,y-s,x+s,y+s],radius=40,fill=(30,30,40,120))
        im.paste(Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB")); d=ImageDraw.Draw(im)
    if state:
        cx,cy,r=x+s-30,y+s-30,62; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=bd,outline=(255,255,255),width=8)
        if state=="right": d.line([(cx-30,cy),(cx-8,cy+24),(cx+32,cy-24)],fill=(255,255,255),width=16,joint="curve")
        else: d.line([(cx-24,cy-24),(cx+24,cy+24)],fill=(255,255,255),width=16); d.line([(cx+24,cy-24),(cx-24,cy+24)],fill=(255,255,255),width=16)
def wrapq(d,q,f,mx):
    ws=q.split(); ls=[""]
    for w in ws:
        if d.textlength((ls[-1]+" "+w).strip(),font=f)>mx: ls.append(w)
        else: ls[-1]=(ls[-1]+" "+w).strip()
    return ls
def qbase(i,reveal):
    q,A,B,c,rev=Q[i]; im=bgimg(PAL[i%len(PAL)]); d=ImageDraw.Draw(im)
    f=F(62 if len(q)<34 else 52); ls=wrapq(d,q,f,1500)
    d.rounded_rectangle([200,40,W-200,60+len(ls)*78+30],radius=40,fill=(25,25,45))
    for k,l in enumerate(ls): d.text((W/2,100+k*78),l,font=f,fill=(255,214,10) if k==0 and len(ls)>1 and False else (255,255,255),anchor="mm")
    d.ellipse([40,40,170,170],fill=(255,214,10),outline=(25,25,45),width=8); d.text((105,105),str(i+1),font=F(64),fill=(25,25,45),anchor="mm")
    tw(d,(W-50,1040),"CERITA KITA QUIZ",F(34,FA),st=3,anchor="rm")
    for j,X in enumerate((A,B)): card(im,j,X,None if not reveal else ("right" if j==c else "wrong"))
    if reveal:
        d=ImageDraw.Draw(im); ff=F(40); l2=wrapq(d,rev,ff,1500); y0=1000-(len(l2)-1)*25
        for k,l in enumerate(l2): tw(d,(W/2,y0+k*52-40),l,ff,st=5)
    return im
def intro():
    im=bgimg((66,96,245)); d=ImageDraw.Draw(im)
    tw(d,(W/2,300),TITLE,F(190,FA),fill=(255,214,10),st=10); tw(d,(W/2,470),f"{n} questions · count your score!",F(64),st=6)
    for k,ch in enumerate([q[1][0] for q in Q[:8]]):
        e=emo(ch,150); im.paste(e,(170+k*205,640),e)
    tw(d,(W/2,900),"CERITA KITA",F(56,FA),st=4); return im
def outro():
    im=bgimg((140,80,220)); d=ImageDraw.Draw(im)
    tw(d,(W/2,190),"HOW MANY DID YOU GET?",F(110,FA),fill=(255,214,10),st=8)
    for k,(a,b,col) in enumerate([(f"0 - {g1}","Keep learning!",(255,255,255)),(f"{g1+1} - {g2-1}","Great job!",(120,230,140)),(f"{g2} - {n}","GENIUS!",(255,214,10))]):
        y=400+k*150; d.rounded_rectangle([460,y-55,1460,y+55],radius=30,fill=(25,25,45)); d.text((620,y),a,font=F(60),fill=col,anchor="mm"); d.text((1120,y),b,font=F(60),fill=col,anchor="mm")
    tw(d,(W/2,880),"Comment your score · Subscribe for the next quiz!",F(54),st=5); return im
END=TL["end"]; N=int(END*FPS)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p","video.mp4"],stdin=subprocess.PIPE)
I=intro().tobytes(); O=outro()
cache={}
qi=0
for n in range(N):
    t=n/FPS
    if t<TL["intro"][1]: p.stdin.write(I); continue
    if t>=TL["outro"][0]-0.2:
        if "ob" not in cache: cache["ob"]=O.tobytes()
        p.stdin.write(cache["ob"]); continue
    while qi<len(TL["q"])-1 and t>=TL["q"][qi][4]: qi+=1
    s,qe,ce,re,en=TL["q"][qi]
    rev=t>=ce
    key=(qi,rev)
    if key not in cache:
        cache={k:v for k,v in cache.items() if k=="ob" or k[0]==qi}; cache[key]=qbase(qi,rev)
    im=cache[key]
    if not rev:
        im=im.copy(); d=ImageDraw.Draw(im); frac=1.0 if t<qe else max(0,1-(t-qe)/(ce-qe))
        col=(60,210,90) if frac>0.5 else ((255,200,30) if frac>0.2 else (230,60,60))
        d.rounded_rectangle([460,930,1460,980],radius=25,fill=(25,25,45)); 
        if frac>0.01: d.rounded_rectangle([468,938,468+int(984*frac),972],radius=18,fill=col)
        if t>=qe: tw(d,(W/2,1035),str(int(math.ceil(ce-t))),F(44),st=4)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
# audio fx: ticks + ding + soft music
SR=48000; M=int(END*SR); a=np.zeros(M); tt=np.arange(M)/SR
def tone(f,t0,dur,g,dec=30):
    i0=int(t0*SR); n=min(int(dur*SR),M-i0)
    if n>0: x=np.arange(n)/SR; a[i0:i0+n]+=g*np.sin(2*np.pi*f*x)*np.exp(-x*dec)
for s,qe,ce,re,en in TL["q"]:
    for k in range(6): tone(1500 if k<5 else 1800,qe+k,0.05,0.25,80)
    tone(880,ce,0.6,0.3,6); tone(1320,ce+0.08,0.6,0.25,6); tone(1760,ce+0.16,0.8,0.2,5)
mus=np.zeros(M); Q8=60/110; CH=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]; t0=0; b=0
m2f=lambda m:440*2**((m-69)/12)
while t0<END:
    ch=CH[b%4]
    for k in range(8):
        i0=int((t0+k*Q8/2)*SR); n=min(int(0.3*SR),M-i0)
        if n>0: x=np.arange(n)/SR; mus[i0:i0+n]+=0.04*np.sin(2*np.pi*m2f(ch[k%3]+12)*x)*np.exp(-x*8)
    i0=int(t0*SR); n=min(int(4*Q8*SR),M-i0)
    if n>0: x=np.arange(n)/SR; mus[i0:i0+n]+=0.05*np.sin(2*np.pi*m2f(ch[0]-12)*x)*np.exp(-x*1.2)
    t0+=4*Q8; b+=1
a+=mus; a*=np.minimum(1,np.minimum(tt/1,(END-tt)/2)); a/=max(1e-6,np.abs(a).max())/0.7
w=wave.open("fx.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32000).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","video.mp4","-i","voice.wav","-i","fx.wav","-filter_complex","[1:a]aresample=48000,volume=1.6[v];[2:a]volume=0.45[f];[v][f]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-shortest",OUT],check=True)
print("done")
