#!/usr/bin/env python3
"""Turn the profile photo into the halftone print used in the masthead.

    python3 tools/make_portrait.py PHOTO.png assets/portrait.png

Needs Pillow. Expects a square photo, about 1024 px, with the face centred.
"""
from PIL import Image, ImageDraw, ImageOps
import math, sys
im=Image.open(sys.argv[1]).convert('RGBA')
bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
g=bg.convert('L').crop((152,40,872,844))
g=ImageOps.autocontrast(g,cutoff=0.5)
g=g.point(lambda v: 255 if v>222 else min(255,int(255*((v/255)**0.52))))
OW, OH, cell, S = 252, 282, 4, 4  # 2x the size it shows at; dots drawn on an exact grid to avoid moire
small=g.resize((OW//cell,OH//cell),Image.LANCZOS)
out=Image.new('L',(OW*S,OH*S),255); d=ImageDraw.Draw(out)
for y in range(small.height):
  for x in range(small.width):
    v=small.getpixel((x,y)); dark=1-v/255
    if dark<0.04: continue
    r=cell*S*0.70*math.sqrt(dark)
    cx=(x+0.5)*cell*S; cy=(y+0.5)*cell*S
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=0)
out=out.resize((OW,OH),Image.BOX)
paper=(237,231,218); ink=(24,22,20)
col=Image.merge('RGB',[out.point(lambda v,p=p,i=i: int(i+(p-i)*v/255)) for p,i in zip(paper,ink)])
col.quantize(16).save(sys.argv[2])
