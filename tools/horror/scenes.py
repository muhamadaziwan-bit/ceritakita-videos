import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H=2400,1350
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def lerp(a,b,u): return tuple(int(a[i]+(b[i]-a[i])*u) for i in range(3))
def sky(top=(8,10,28),bot=(30,40,70)):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    for y in range(H): d.line([(0,y),(W,y)],fill=lerp(top,bot,y/H))
    return im
def stars(d,n=160,seed=1,maxy=700):
    r=random.Random(seed)
    for _ in range(n):
        x,y=r.randint(0,W),r.randint(0,maxy); s=r.choice([1,1,2,2,3]); d.ellipse([x-s,y-s,x+s,y+s],fill=(200,205,230))
def glow(im,xy,r,col,alpha=170):
    g=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
    x,y=xy; gd.ellipse([x-r,y-r,x+r,y+r],fill=col+(alpha,)); g=g.filter(ImageFilter.GaussianBlur(r/2.2))
    return Image.alpha_composite(im.convert("RGBA"),g).convert("RGB")
def moon(im,x=1900,y=260,r=90):
    im=glow(im,(x,y),r*3,(160,170,220),90); d=ImageDraw.Draw(im); d.ellipse([x-r,y-r,x+r,y+r],fill=(235,232,210))
    d.ellipse([x-r*0.4,y-r*0.3,x-r*0.1,y],fill=(215,212,190)); return im
def palm(d,x,base,h,col=(5,8,14),lean=0.1):
    tx=x+h*lean; d.line([(x,base),(tx,base-h)],fill=col,width=18)
    for a in range(0,360,40):
        r=math.radians(a); pts=[(tx,base-h)]
        for k in range(1,6): pts.append((tx+math.cos(r)*k*42,base-h+math.sin(r)*k*20+k*k*5))
        d.line(pts,fill=col,width=12)
def tree(d,x,base,h,w,col=(6,10,16)):
    d.rectangle([x-12,base-h*0.4,x+12,base],fill=col)
    for k in range(4): d.ellipse([x-w+k*15,base-h+k*40,x+w-k*15,base-h*0.35+k*10],fill=col)
def house(im,x,base,s=1.0,lit=True,lamp=False,col=(14,16,24)):
    d=ImageDraw.Draw(im); w,h=int(520*s),int(260*s); st=int(120*s)
    for k in range(5): d.rectangle([x+k*w//4-8,base-st,x+k*w//4+8,base],fill=col)
    d.rectangle([x,base-st-h,x+w,base-st],fill=col)
    d.polygon([(x-60*s,base-st-h+10),(x+w/2,base-st-h-190*s),(x+w+60*s,base-st-h+10)],fill=(10,12,18))
    wx,wy=x+int(90*s),base-st-h+int(70*s)
    if lit or lamp:
        im=glow(im,(wx+50*s,wy+60*s),int(160*s),(255,170,70),150 if lamp else 90); d=ImageDraw.Draw(im)
    d.rectangle([wx,wy,wx+100*s,wy+120*s],fill=(255,190,90) if (lit or lamp) else (25,28,40))
    d.line([(wx+50*s,wy),(wx+50*s,wy+120*s)],fill=col,width=6); d.line([(wx,wy+60*s),(wx+100*s,wy+60*s)],fill=col,width=6)
    d.rectangle([x+int(300*s),base-st-h+int(70*s),x+int(420*s),base-st],fill=(20,22,32))
    return im
def ground(d,y,col=(10,14,12)): d.rectangle([0,y,W,H],fill=col)
def fog(im,y,alpha=60):
    f=Image.new("RGBA",(W,H),(0,0,0,0)); fd=ImageDraw.Draw(f); r=random.Random(5)
    for _ in range(40):
        x=r.randint(-200,W); yy=y+r.randint(-80,80); fd.ellipse([x,yy-50,x+500,yy+50],fill=(150,160,190,alpha))
    f=f.filter(ImageFilter.GaussianBlur(40)); return Image.alpha_composite(im.convert("RGBA"),f).convert("RGB")
def eyes(im,x,y):
    im=glow(im,(x,y),40,(255,40,30),160); d=ImageDraw.Draw(im)
    d.ellipse([x-22,y-6,x-8,y+6],fill=(255,90,70)); d.ellipse([x+8,y-6,x+22,y+6],fill=(255,90,70)); return im
def figure(d,x,base,h,col=(4,4,8)):
    d.ellipse([x-h*0.07,base-h,x+h*0.07,base-h*0.86],fill=col)
    d.polygon([(x-h*0.1,base-h*0.86),(x+h*0.1,base-h*0.86),(x+h*0.16,base),(x-h*0.16,base)],fill=col)

def make(name):
    if name=="house" or name=="end":
        im=moon(sky()); d=ImageDraw.Draw(im); stars(d)
        for x in range(1300,2400,140): tree(d,x,1000,380+(x%3)*60,150)
        ground(d,1000); palm(d,300,1000,520); palm(d,520,1000,430,lean=-0.15)
        im=house(im,800,1000,1.2,lit=False,lamp=(name=="end")); im=fog(im,1020,50)
    elif name=="road":
        im=moon(sky(),400,220,70); d=ImageDraw.Draw(im); stars(d,seed=2)
        for x in range(0,W,110): d.line([(x,1050),(x+20,420+(x%7)*20)],fill=(8,10,14),width=16); d.ellipse([x-90,330+(x%5)*30,x+130,560],fill=(8,12,14))
        ground(d,1050,(14,10,8)); d.polygon([(900,1350),(1500,1350),(1260,1050),(1140,1050)],fill=(60,30,20))
        im=glow(im,(1120,1180),180,(255,240,200),120); im=glow(im,(1300,1180),180,(255,240,200),120); d=ImageDraw.Draw(im)
        d.rounded_rectangle([1000,1100,1420,1300],radius=40,fill=(20,22,30)); d.ellipse([1040,1170,1130,1230],fill=(255,250,220)); d.ellipse([1290,1170,1380,1230],fill=(255,250,220))
        im=house(im,1700,1050,0.6,lit=False)
    elif name=="pakmat":
        im=sky((6,8,20),(22,28,48)); d=ImageDraw.Draw(im); stars(d,seed=3); ground(d,1050)
        for x in range(0,W,200): d.line([(x,1050),(x,900)],fill=(30,26,20),width=10)
        d.line([(0,940),(W,940)],fill=(30,26,20),width=8); d.line([(0,1000),(W,1000)],fill=(30,26,20),width=8)
        figure(d,1500,1060,560,(3,3,6))
        beam=Image.new("RGBA",(W,H),(0,0,0,0)); bd=ImageDraw.Draw(beam); bd.polygon([(1530,700),(600,560),(600,1100)],fill=(255,240,190,70)); beam=beam.filter(ImageFilter.GaussianBlur(20))
        im=Image.alpha_composite(im.convert("RGBA"),beam).convert("RGB"); im=glow(im,(1530,700),40,(255,250,220),220); im=fog(im,1060,40)
    elif name=="living":
        im=Image.new("RGB",(W,H),(22,15,10)); d=ImageDraw.Draw(im)
        for x in range(0,W,90): d.line([(x,0),(x,1000)],fill=(30,20,14),width=4)
        d.rectangle([0,1000,W,H],fill=(32,22,14)); d.rectangle([1500,300,2000,750],fill=(10,14,30))
        d.line([(1750,300),(1750,750)],fill=(40,28,18),width=14); d.line([(1500,525),(2000,525)],fill=(40,28,18),width=14)
        im=glow(im,(1750,800),80,(120,90,60),40); d=ImageDraw.Draw(im)
        d.rectangle([1700,760,1800,800],fill=(70,50,30)); d.ellipse([1715,690,1785,770],outline=(120,100,70),width=5)
        d.rectangle([500,700,800,900],fill=(60,40,25)); d.rectangle([530,730,700,870],fill=(40,28,18)); d.ellipse([720,760,770,810],fill=(90,70,40))
        d.polygon([(900,1000),(1250,1000),(1220,700),(930,700)],fill=(70,48,26)); d.rectangle([900,600,1250,720],fill=(80,55,30))
        im=Image.blend(im,Image.new("RGB",(W,H),(0,0,0)),0.35)
    elif name=="roof":
        im=sky((5,6,14),(15,18,30)); d=ImageDraw.Draw(im)
        for k in range(14): y=520+k*58; d.polygon([(0,y+300),(W,y-100),(W,y-60),(0,y+340)],fill=(48+k%2*12,50+k%2*12,58+k%2*12))
        for i,x in enumerate(range(400,1900,300)): d.ellipse([x,640-i*80,x+70,680-i*80],fill=(15,15,20))
    elif name=="orchard":
        im=moon(sky((4,6,14),(14,20,30)),600,200,60); d=ImageDraw.Draw(im); stars(d,80,seed=4,maxy=400); ground(d,1080,(6,10,8))
        r=random.Random(9)
        for x in range(-100,W+200,170): tree(d,x+r.randint(-40,40),1080,600+r.randint(0,250),220,(4,8,10))
        im=fog(im,1000,70); im=eyes(im,1220,820)
    elif name=="phone":
        im=Image.new("RGB",(W,H),(4,4,8)); im=glow(im,(1200,700),400,(60,90,160),80); d=ImageDraw.Draw(im)
        d.rounded_rectangle([960,250,1440,1150],radius=60,fill=(20,20,26)); d.rounded_rectangle([990,300,1410,1100],radius=30,fill=(10,14,28))
        d.rounded_rectangle([1080,620,1300,720],radius=14,outline=(200,60,60),width=10); d.rectangle([1300,650,1320,690],fill=(200,60,60)); d.rectangle([1095,635,1125,705],fill=(220,60,60))
        f=ImageFont.truetype(FB,60); d.text((1200,800),"1%",font=f,fill=(220,70,70),anchor="mm")
    elif name=="door":
        im=Image.new("RGB",(W,H),(20,14,10)); d=ImageDraw.Draw(im)
        for x in range(0,W,90): d.line([(x,0),(x,H)],fill=(28,20,14),width=4)
        d.rectangle([850,150,1550,1350],fill=(55,36,22)); d.rectangle([880,180,1520,1350],outline=(40,26,16),width=12)
        im=glow(im,(1450,760),60,(200,170,90),80); d=ImageDraw.Draw(im)
        d.rounded_rectangle([1410,700,1490,800],radius=10,fill=(150,130,70)); d.arc([1420,640,1480,720],180,360,fill=(170,150,90),width=10)
        d.rectangle([200,1000,520,1350],fill=(120,120,130)); d.ellipse([200,970,520,1030],fill=(150,150,160))
        im=Image.blend(im,Image.new("RGB",(W,H),(0,0,0)),0.3)
    elif name=="notebook":
        im=Image.new("RGB",(W,H),(30,22,14)); im=glow(im,(1200,650),500,(255,190,100),60); d=ImageDraw.Draw(im)
        d.polygon([(500,250),(1200,300),(1200,1150),(500,1100)],fill=(225,210,170)); d.polygon([(1200,300),(1900,250),(1900,1100),(1200,1150)],fill=(215,200,160))
        r=random.Random(3)
        for side in (0,1):
            for k in range(14):
                y=380+k*52; x0=560 if side==0 else 1260
                xx=x0
                while xx<x0+(560 if k%4!=3 else 300):
                    w=r.randint(20,70); d.line([(xx,y+r.randint(-2,2)),(xx+w,y+r.randint(-2,2))],fill=(60,50,70),width=5); xx+=w+16
    elif name=="lamp":
        im=Image.new("RGB",(W,H),(8,8,14)); d=ImageDraw.Draw(im); d.rectangle([700,150,1700,1050],fill=(6,10,22))
        for x in range(800,1700,180): tree(d,x,1050,500,160,(3,6,8))
        d.rectangle([700,150,1700,1050],outline=(40,28,18),width=40); d.rectangle([600,1050,1800,1130],fill=(50,34,20))
        im=glow(im,(1200,850),420,(255,160,60),170); d=ImageDraw.Draw(im)
        d.ellipse([1110,900,1290,1050],fill=(120,80,40)); d.rectangle([1170,860,1230,905],fill=(90,60,30))
        d.ellipse([1130,620,1270,880],outline=(255,230,180),width=6); d.ellipse([1180,720,1220,830],fill=(255,220,120))
    elif name=="storm":
        im=sky((20,24,40),(40,46,66)); d=ImageDraw.Draw(im)
        pts=[(1600,0)]; x=1600
        for y in range(120,800,110): x+=random.Random(y).randint(-90,90); pts.append((x,y))
        im=glow(im,(1600,300),500,(200,210,255),70); d=ImageDraw.Draw(im); d.line(pts,fill=(240,240,255),width=8)
        ground(d,1050,(8,10,10))
        for x in range(1300,2400,150): tree(d,x,1050,420,170,(5,7,10))
        figure(d,1880,1050,620,(2,2,4)); im=house(im,350,1050,1.0,lit=False)
        d=ImageDraw.Draw(im)
        for k in range(600): x=random.Random(k).randint(0,W); y=random.Random(k*7).randint(0,H); d.line([(x,y),(x-12,y+50)],fill=(150,160,190),width=2)
    elif name=="match":
        im=Image.new("RGB",(W,H),(3,3,5)); im=glow(im,(1200,560),300,(255,150,50),150); d=ImageDraw.Draw(im)
        d.polygon([(1150,650),(1250,650),(1500,1350),(900,1350)],fill=(40,26,18))
        d.line([(1200,700),(1200,560)],fill=(200,170,120),width=14); d.ellipse([1185,535,1215,575],fill=(120,40,20))
        d.polygon([(1200,380),(1240,520),(1200,560),(1160,520)],fill=(255,200,80)); d.polygon([(1200,440),(1220,520),(1200,550),(1180,520)],fill=(255,250,220))
    elif name=="dawn":
        im=sky((90,110,170),(250,180,130)); im=glow(im,(1700,900),300,(255,220,150),180); d=ImageDraw.Draw(im)
        ground(d,1000,(30,40,30))
        for x in range(1300,2400,140): tree(d,x,1000,380,150,(25,32,30))
        palm(d,300,1000,520,(25,30,28)); im=house(im,800,1000,1.2,lit=False,lamp=True,col=(40,36,34))
        d=ImageDraw.Draw(im); figure(d,1500,1060,330,(30,28,30)); im=fog(im,1000,40)
    elif name=="buyer":
        im=moon(sky(),1900,240,70); d=ImageDraw.Draw(im); stars(d,seed=6); ground(d,1050)
        for x in range(0,W,120): tree(d,x,1050,450+(x%5)*30,150,(5,8,10))
        im=fog(im,980,80); im=eyes(im,700,860); im=eyes(im,1700,800)
        d=ImageDraw.Draw(im); d.rounded_rectangle([900,560,1500,760],radius=20,fill=(240,235,220)); f=ImageFont.truetype(FB,56)
        d.text((1200,620),"Encik Razak",font=f,fill=(30,30,30),anchor="mm"); d.text((1200,700),"012-XXX XXXX",font=ImageFont.truetype(FB,44),fill=(80,80,80),anchor="mm")
    return im
if __name__=="__main__":  # python3 scenes.py -> renders the example scenes + sheet.jpg
    import sys
    names=["house","road","pakmat","living","roof","orchard","phone","door","notebook","lamp","storm","match","dawn","buyer","end"]
    for n in names: make(n).save(f"sc_{n}.png")
    ims=[Image.open(f"sc_{n}.png").resize((480,270)) for n in names]
    s=Image.new("RGB",(480*5,270*3))
    for i,m in enumerate(ims): s.paste(m,((i%5)*480,(i//5)*270))
    s.save("sheet.jpg")
