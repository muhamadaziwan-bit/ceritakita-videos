# Usage: python3 thumb.py sc_<scene>.png "BIG LINE" "small line" out.jpg   -> 1280x720 thumbnail
import sys
from PIL import Image, ImageDraw, ImageFont
FB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
im=Image.open(sys.argv[1]).resize((1280,720)); d=ImageDraw.Draw(im)
big,small,out=sys.argv[2],sys.argv[3],sys.argv[4]
fs=128
while d.textlength(big,font=ImageFont.truetype(FB,fs))>1200: fs-=6
d.text((640,130),big,font=ImageFont.truetype(FB,fs),fill=(255,214,10),anchor="mm",stroke_width=8,stroke_fill=(0,0,0))
fs2=54
while d.textlength(small,font=ImageFont.truetype(FB,fs2))>1180: fs2-=4
d.text((640,250),small,font=ImageFont.truetype(FB,fs2),fill=(255,255,255),anchor="mm",stroke_width=5,stroke_fill=(0,0,0))
d.rounded_rectangle([30,595,470,685],radius=14,fill=(200,30,40)); d.text((250,640),"KAMPUNG HORROR",font=ImageFont.truetype(FB,40),fill=(255,255,255),anchor="mm")
im.save(out,quality=92)
