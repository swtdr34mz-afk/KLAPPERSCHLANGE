"""The app's own icon out of the scene: python3 icon.py ../../res/gui ../../src/Pieces.h ../../res/swtdr34mz-tag.png ../../res/icon.png"""
import re,sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
gui,head,tag,out=sys.argv[1:5]; P={n:[float(v) for v in q] for n,*q in re.findall(r'"(\w+)_jpg", ([\d.]+)f, ([\d.]+)f, ([\d.]+)f, ([\d.]+)f',open(head).read())}
b=np.asarray(Image.open(gui+'/scene.jpg')).astype('f4')
for n,k in (('light2',1.),('light3',.35)): x,y,w,h=[round(v*2) for v in P[n]]; c=np.asarray(Image.open(f'{gui}/{n}.jpg')).astype('f4')*k; h,w=c.shape[:2]; b[y:y+h,x:x+w]=b[y:y+h,x:x+w]*(1-c.max(2,keepdims=True)/255)+c
x,y,s=600,318,330; im=Image.fromarray(b.clip(0,255).astype('uint8')).crop((x*2,y*2,(x+s)*2,(y+s)*2)).resize((940,940),3).convert('RGBA')
g=Image.new('RGBA',(940,940)); d=ImageDraw.Draw(g)
for i in range(940): d.line((0,i,940,i),fill=(8,5,3,int(225*min(1,max(0,(i-600)/150)))+int(150*max(0,1-i/190))))
im=Image.alpha_composite(im,g); t=Image.open(tag).convert('RGBA'); t=t.resize((520,round(520*t.height/t.width)),3); im.alpha_composite(t,(210,74)); f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','BigShoulders-ExtraBold.ttf'),250); d=ImageDraw.Draw(im); d.text((470,792),'KLPPR',font=f,fill=(255,158,66),anchor='mm')
m=Image.new('L',(1880,1880),0); ImageDraw.Draw(m).rounded_rectangle((0,0,1879,1879),420,fill=255); im.putalpha(m.resize((940,940),3)); o=Image.new('RGBA',(1024,1024)); o.alpha_composite(im,(42,42)); o.save(out)
