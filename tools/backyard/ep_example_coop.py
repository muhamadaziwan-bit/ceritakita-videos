# Backyard Build #2 example (chicken coop). Line indices = order of lines in voice script.
from bb_base import *
BADGE="BUILD #2 · CHICKEN COOP"
COST=[(1,120),(2,70),(3,30),(5,10),(6,150),(10,20)]   # (line index when spent, RM)
NEXT=("CHILLI GARDEN","fed by chicken poop","FOLLOW FOR PART 3")
def sky(t):
    night=0; storm=0
    if started(7,t) and not started(8,t): night=max(0,math.sin(P(7,t)*math.pi*3))**1.5
    if started(8,t) and not started(11,t): night=min(1,(t-segs[8][1])/0.6)
    if started(11,t): night=max(0,1-P(11,t)*3)
    return night,storm
def draw_build(d,t,night,storm):
    CX0,CX1=170,500; FL=GY-110; CT=GY-250
    # maggot bin (cross-section in soil)
    BX0,BX1,BT,BB=250,420,GY-30,GY+130
    if started(3,t):
        u=ease(P(3,t)*1.5); bb=BT+(BB-BT)*u
        d.rectangle([BX0,BT,BX1,bb],fill=(60,60,70)); d.rectangle([BX0+8,BT,BX1-8,max(BT,bb-8)],fill=(95,70,45))
        nsc=int(cl(P(3,t)*2-0.6)*14) if not started(4,t) else 14
        random.seed(7)
        for k in range(nsc):
            x=random.randint(BX0+14,BX1-24); y=BB-20-random.randint(0,60); c=random.choice([(230,90,60),(120,180,60),(240,200,70),(200,120,60)])
            d.ellipse([x,y,x+14,y+10],fill=c)
    if started(4,t) and not started(6,t) or (started(4,t) and night<0.5):
        for k in range(6):
            fx=BX0+80+70*math.sin(t*3+k*1.7); fy=BT-40+25*math.cos(t*4+k)
            d.ellipse([fx-6,fy-3,fx+6,fy+3],fill=(20,20,20)); d.ellipse([fx-3,fy-8,fx+5,fy-2],fill=(200,210,230))
    nm=0
    if started(4,t): nm=int(ease(P(4,t)*1.3)*22)
    random.seed(11)
    for k in range(nm):
        x=random.randint(BX0+16,BX1-30); y=BB-30-random.randint(0,70)+3*math.sin(t*6+k)
        d.ellipse([x,y,x+18,y+7],fill=(245,235,200),outline=(170,150,110))
    # frame
    if started(1,t):
        u=ease(P(1,t)*1.4)
        top=GY-(GY-FL)*u
        for x in (CX0,CX0+110,CX1-120,CX1-10): d.rectangle([x,top,x+10,GY],fill=(120,80,45))
        if u>0.99:
            v=ease(P(1,t)*1.4-1.0+0.6) if not started(2,t) else 1
            d.rectangle([CX0-10,FL-8,CX1+10,FL+6],fill=(140,95,55))
            wt=FL-(FL-CT)*cl((P(1,t)-0.7)/0.3 if not started(2,t) else 1)
            d.rectangle([CX0,wt,CX0+12,FL],fill=(150,100,60)); d.rectangle([CX1-12,wt,CX1,FL],fill=(150,100,60))
            if wt<=CT+1:
                d.polygon([(CX0-25,CT+5),((CX0+CX1)/2,CT-60),(CX1+25,CT+5)],fill=(175,180,188),outline=(130,135,145))
    # door
    DX0,DX1=CX0+20,CX0+80
    if started(1,t) and P(1,t)>0.95 or started(2,t):
        d.rectangle([DX0,FL-70,DX1,FL-2],outline=(110,70,40),width=5)
    # wire
    if started(2,t):
        u=ease(P(2,t)); xe=CX0+12+(CX1-CX0-24)*u
        for x in range(CX0+12,int(xe),14): d.line([(x,CT+4),(x+14,FL-4)],fill=(200,200,205),width=1); d.line([(x+14,CT+4),(x,FL-4)],fill=(200,200,205),width=1)
    # skirt (fix)
    if started(10,t):
        u=ease(P(10,t)*1.3); dep=60*u
        for x0 in range(CX0-14,CX1+14,12):
            d.line([(x0,GY),(x0+12,GY+dep)],fill=(170,170,178),width=1); d.line([(x0+12,GY),(x0,GY+dep)],fill=(170,170,178),width=1)
        d.rectangle([CX0-14,GY,CX1+14,GY+dep],outline=(150,150,160),width=2)
        if u>0.6: d.rectangle([DX1-14,FL-40,DX1+4,FL-28],fill=(220,190,60))
    # ramp
    if started(5,t):
        u=ease(P(5,t)*1.5); rx0,ry0=BX1-10,BT; rx1,ry1=BX1+70,FL+4
        d.line([(rx0,ry0),(rx0+(rx1-rx0)*u,ry0+(ry1-ry0)*u)],fill=(160,110,60),width=10)
        if u>0.9:
            for k in range(4):
                f=((t*0.35+k*0.25)%1); x=rx0+(rx1-rx0)*f; y=ry0+(ry1-ry0)*f-6
                d.ellipse([x-8,y-3,x+8,y+3],fill=(245,235,200))
    # hens
    nh=0
    if started(6,t): nh=min(6,int((t-segs[6][1])/0.2)+1)
    for k in range(nh):
        if started(9,t) and not started(11,t) and False: pass
        hx=CX0+50+k*48+8*math.sin(t*1.5+k); hy=FL-24
        if started(8,t) and not started(11,t): hy=FL-20  # sleeping
        col=(250,250,245) if k%2 else (170,95,50)
        d.ellipse([hx-20,hy-16,hx+18,hy+14],fill=col)
        peck=4*abs(math.sin(t*5+k)) if night<0.5 else 0
        d.ellipse([hx+8,hy-28+peck,hx+26,hy-10+peck],fill=col)
        d.polygon([(hx+13,hy-30+peck),(hx+17,hy-36+peck),(hx+21,hy-30+peck)],fill=(220,40,40))
        d.polygon([(hx+25,hy-21+peck),(hx+33,hy-18+peck),(hx+25,hy-15+peck)],fill=(240,170,40))
    # feed bill
    if started(7,t) and not started(8,t):
        u=ease(P(7,t)*1.5)
        d.rounded_rectangle([500,GY+140,680,GY+230],radius=14,fill=(255,255,255),outline=(30,30,30),width=3)
        d.text((590,GY+165),"FEED BILL",font=fsm,fill=(30,30,30),anchor="mm")
        d.text((590,GY+200),"RM120" if u<0.5 else "RM60",font=fbadge,fill=(30,30,30) if u<0.5 else (20,150,60),anchor="mm")
    # snake
    if started(8,t) and not started(11,t):
        if not started(10,t):
            u=ease(P(8,t)*1.2) if not started(9,t) else 1
            hx=-40+(DX0+10+40)*u; hy=GY-8
            if started(9,t): hx=DX0+20+30*ease(P(9,t)); hy=FL-10
        else:
            u=ease(P(10,t)*1.5); hx=DX0-10-260*u; hy=GY-8
        pts=[(hx-k*8,hy+6*math.sin(t*8-k*0.7)) for k in range(14)]
        d.line(pts,fill=(60,140,60),width=10,joint="curve"); d.ellipse([hx-6,hy-8,hx+10,hy+6],fill=(60,140,60))
        d.ellipse([hx+2,hy-5,hx+6,hy-1],fill=(255,240,90))
    if started(9,t) and not started(10,t):
        for k in range(2):
            ex=510+k*70; d.ellipse([ex,GY+150,ex+50,GY+212],fill=(245,235,215)); d.line([(ex,GY+150),(ex+50,GY+212)],fill=(220,40,40),width=7); d.line([(ex+50,GY+150),(ex,GY+212)],fill=(220,40,40),width=6)
    # egg tray
    if started(11,t):
        u=ease(P(11,t)*2); tx=30
        d.rounded_rectangle([tx,GY-40,tx+120,GY],radius=8,fill=(200,170,120))
        for k in range(int(6*u)): d.ellipse([tx+6+(k%3)*38,GY-62-(k//3)*0+((k//3)*-14),tx+34+(k%3)*38,GY-28-((k//3)*14)],fill=(245,230,205),outline=(200,180,150))
        tw(d,(tx+60,GY-95),"6 EGGS/DAY",fsm,fill=(255,214,10),stroke=3)

if __name__=="__main__": run(sys.argv)
