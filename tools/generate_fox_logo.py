#!/usr/bin/env python3
"""Rasterize the canonical polygon SVG into a 128x128 packed palette ROM header."""
import pathlib,re,xml.etree.ElementTree as ET
def generate(src,dst):
 root=ET.parse(src).getroot()
 palette=[None]; shapes=[]
 for elem in root:
  c=elem.attrib["fill"]
  if c not in palette:palette.append(c)
  tokens=re.findall(r"[MLZ]|-?\d+",elem.attrib["d"])
  poly=[];i=0
  while i<len(tokens):
   t=tokens[i];i+=1
   if t=="Z":
    shapes.append((palette.index(c),poly));poly=[];continue
   if t not in ("M","L"):i-=1
   x,y=map(int,tokens[i:i+2]);i+=2;poly.append((x,y))
 assert len(palette)<=16
 def inside(poly,x,y):
  yes=False
  for a,b in zip(poly,poly[1:]+poly[:1]):
   if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:yes=not yes
  return yes
 pix=[]
 for y in range(128):
  for x in range(128):
   c=0
   for j,p in shapes:
    if inside(p,x+.5,y+.5):c=j
   pix.append(c)
 packed=[pix[i]*16+pix[i+1] for i in range(0,len(pix),2)]
 def rgb(c):
  if c is None:return "0"
  return "RGB565("+",".join(str(int(c[i:i+2],16)) for i in (1,3,5))+")"
 dst.write_text("/* Generated from VK2FOX original polygon logo. */\nstatic const color_t vk_logo_palette[]={"+",".join(map(rgb,palette))+"};\nstatic const uint8_t vk_logo_pixels[]={\n"+",\n".join(",".join(map(str,packed[i:i+32])) for i in range(0,len(packed),32))+"\n};\n")
