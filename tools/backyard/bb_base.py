import json, math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=720,1280,30
S=json.load(open("segs.json")); segs=S["segs"]; END=S["end"]
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
fcap=ImageFont.truetype(FB,50); fbadge=ImageFont.truetype(FB,30); fsm=ImageFont.truetype(FB,22); fbig=ImageFont.truetype(FB,52)
GY=560; PX0,PX1=150,520; DMAX=300; WALL=20
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def P(i,t):
    s=segs[i][1]; e=segs[i+1][1] if i+1<len(segs) else END
    return cl((t-s)/(e-s))
def started(i,t): return t>=segs[i][1]
def lerp(a,b,u): return tuple(int(a[k]+(b[k]-a[k])*u) for k in range(3))
random.seed(3)
# static soil
soil=Image.new("RGB",(W,H)); d=ImageDraw.Draw(soil)
for y in range(GY,H):
    u=(y-GY)/(H-GY); d.line([(0,y),(W,y)],fill=lerp((150,88,52),(96,52,30),u))
for _ in range(70):
    x,y,r=random.randint(0,W),random.randint(GY+40,H),random.randint(4,10)
    d.ellipse([x-r,y-r*0.7,x+r,y+r*0.7],fill=(120,70,42))
for y0 in (760,980):
    pts=[(x,y0+12*math.sin(x/60)) for x in range(0,W+10,10)]; d.line(pts,fill=(128,74,44),width=6)
rain=[(random.randint(0,W),random.randint(0,H)) for _ in range(160)]
stars=[(random.randint(0,W),random.randint(0,420)) for _ in range(40)]
fishes=[(random.uniform(0.08,0.92),random.uniform(0.15,0.85),random.uniform(0,6.28),random.choice([-1,1])) for _ in range(14)]
ESC=[1,4,6,9,11,13]  # escape in flood
def fish(d,x,y,s,dirn,col=(70,62,58)):
    L=34*s; h=12*s
    d.ellipse([x-L/2,y-h/2,x+L/2,y+h/2],fill=col)
    tx=x-dirn*L/2; d.polygon([(tx,y),(tx-dirn*12*s,y-8*s),(tx-dirn*12*s,y+8*s)],fill=col)
    ex=x+dirn*L*0.32; d.ellipse([ex-2.5*s,y-4*s,ex+2.5*s,y+1*s],fill=(255,255,255))
    hx=x+dirn*L/2
    d.line([(hx,y),(hx+dirn*10*s,y+6*s)],fill=col,width=max(1,int(2*s)))
    d.line([(hx,y+2),(hx+dirn*8*s,y+10*s)],fill=col,width=max(1,int(2*s)))
def tw(d,xy,txt,font,fill=(255,255,255),stroke=5,anchor="mm"):
    d.text(xy,txt,font=font,fill=fill,stroke_width=stroke,stroke_fill=(20,20,20),anchor=anchor)
# caption chunks
chunks=[]
for cap,s,e in segs:
    words=cap.split(); groups=[]; cur=[]
    for w in words:
        if cur and len(" ".join(cur+[w]).replace("*",""))>20: groups.append(cur); cur=[]
        cur.append(w)
    groups.append(cur); tot=sum(len(" ".join(g)) for g in groups); a=s
    for g in groups:
        b=a+(e-s)*len(" ".join(g))/tot; chunks.append((g,a,b)); a=b
def caption(d,t):
    for g,a,b in chunks:
        if a<=t<b+0.15 and not (t>=b and any(a2<=t<b2 for _,a2,b2 in chunks if a2>a)):
            yel=False; toks=[]
            for w in g:
                st=w.startswith("*"); en=w.endswith("*") or w.rstrip(".,!:").endswith("*")
                if st: yel=True
                toks.append((w.replace("*",""),yel))
                if en: yel=False
            # wrap to lines of <=14 chars
            lines=[[]];n=0
            for w,y in toks:
                if lines[-1] and n+len(w)>14: lines.append([]);n=0
                lines[-1].append((w,y)); n+=len(w)+1
            yy=1000-(len(lines)-1)*28
            for ln in lines:
                full=" ".join(w for w,_ in ln); x=W/2-d.textlength(full,font=fcap)/2
                for w,y in ln:
                    d.text((x,yy),w,font=fcap,fill=(255,214,10) if y else (255,255,255),stroke_width=5,stroke_fill=(20,20,20),anchor="lm")
                    x+=d.textlength(w+" ",font=fcap)
                yy+=62
            return
def frame(t):
    from __main__ import sky, draw_build, BADGE, COST, NEXT
    # sky state
    night,storm=sky(t)
    day=(120,200,245); top=lerp(day,(22,30,70),night); top=lerp(top,(70,78,92),storm)
    bot=lerp((205,235,250),(50,55,100),night); bot=lerp(bot,(110,115,125),storm)
    im=soil.copy(); d=ImageDraw.Draw(im)
    for y in range(0,GY):
        d.line([(0,y),(W,y)],fill=lerp(top,bot,y/GY))
    if night>0.3:
        for x,y in stars: d.ellipse([x-2,y-2,x+2,y+2],fill=(255,255,220))
        d.ellipse([560,250,620,310],fill=(250,245,200))
    elif storm<0.3: d.ellipse([570,240,650,320],fill=(255,220,90))
    if storm>0:
        for cx in (120,330,560):
            c=lerp((240,240,240),(90,95,105),storm)
            for dx,dy,r in ((0,0,50),(50,10,40),(-50,12,38)): d.ellipse([cx+dx-r,330+dy-r*0.7,cx+dx+r,330+dy+r*0.7],fill=c)
    # hills
    d.ellipse([-200,430,400,700],fill=lerp((110,170,90),(40,60,50),max(night,storm*0.6)))
    d.ellipse([300,450,900,720],fill=lerp((95,155,80),(35,55,45),max(night,storm*0.6)))
    im.paste(soil.crop((0,GY+22,W,H)),(0,GY+22))
    g=lerp((80,170,60),(35,70,40),max(night,storm*0.5))
    d.rectangle([0,GY-6,W,GY+22],fill=g)
    # palm
    d.line([(70,GY),(85,380)],fill=(120,85,50),width=14)
    for a in range(0,360,60):
        r=math.radians(a+10*math.sin(t*2)); d.line([(85,380),(85+90*math.cos(r),380+40*math.sin(r)+20)],fill=(60,140,60),width=12)
    # house on stilts
    hx=575
    for x in (hx+10,hx+120): d.rectangle([x,GY-60,x+10,GY],fill=(110,70,40))
    d.rectangle([hx,GY-170,hx+140,GY-60],fill=(200,150,95)); d.rectangle([hx+20,GY-140,hx+60,GY-95],fill=(90,60,40)); d.rectangle([hx+85,GY-140,hx+125,GY-60],fill=(120,80,50))
    d.polygon([(hx-20,GY-165),(hx+70,GY-245),(hx+160,GY-165)],fill=(190,60,50))
    draw_build(d,t,night,storm)
    if storm>0.2:
        for x,y in rain:
            yy=(y+t*900)%H
            if yy<GY: d.line([(x,yy),(x-6,yy+22)],fill=(200,215,235),width=2)
    # HUD
    d.rounded_rectangle([110,120,610,178],radius=28,fill=(255,214,10)); d.text((W/2,149),BADGE,font=fbadge,fill=(25,25,25),anchor="mm")
    spent=sum(c for i,c in COST if started(i,t))
    d.rounded_rectangle([230,192,490,236],radius=20,fill=(20,20,20)); d.text((W/2,214),f"SPENT: RM{spent}",font=fsm,fill=(255,255,255),anchor="mm")
    tw(d,(24,60),"CERITA KITA",fsm,stroke=3,anchor="lm")
    if t>=segs[-1][1]:
        u=ease((t-segs[-1][1])/0.5)
        ov=Image.new("RGBA",(W,H),(10,15,30,int(170*u))); im=Image.alpha_composite(im.convert("RGBA"),ov).convert("RGB"); d=ImageDraw.Draw(im)
        tw(d,(W/2,470),"NEXT BUILD:",fbadge); tw(d,(W/2,535),NEXT[0],fbig,fill=(255,214,10))
        tw(d,(W/2,600),NEXT[1],fbadge)
        d.rounded_rectangle([170,660,550,720],radius=30,fill=(230,40,60)); d.text((W/2,690),NEXT[2],font=fsm,fill=(255,255,255),anchor="mm")
    caption(d,t)
    return im
def run(argv):
        if argv[1]=="test":
            for ts in argv[2:]: frame(float(ts)).save(f"t_{ts}.png")
        else:
            n=int(END*FPS)
            p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","video.mp4"],stdin=subprocess.PIPE)
            for i in range(n): p.stdin.write(frame(i/FPS).tobytes())
            p.stdin.close(); p.wait(); print("frames",n)
