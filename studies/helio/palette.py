"""Flat colour references and an illustrative enamel cutaway, not a 3D render."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parents[2]
tones=[('帝王翠','075B46',48),('墨玉','071F20',20),('哑鎏金','D5AF65',12),('透翠','27A47B',14),('朱砂','B33129',3),('月白金','FFF0C6',3)]
def shade(code): return np.array(list(bytes.fromhex(code)),float)
base,ink,gold,jade,red,white=[shade(h) for _,h,_ in tones]
S=2
y,x=np.mgrid[0:640*S,0:1280*S]/S
canvas=np.zeros(x.shape+(3,))+np.array([6,21,22])
def layer(mask,rgb):
    canvas[mask]=np.broadcast_to(rgb,canvas.shape)[mask]
def col(a):return np.asarray(a)[...,None]
def band(a,c,w):return np.exp(-((a-c)/w)**2)
metal=col(.66+.5*band(x-.72*y,807,50)+.22*band(x-.72*y,560,200)+.33*band(x+.6*y,1300,80))*gold
# Overlapping rounded lames, each with a concave root and convex enamel ridge.
for i in range(8):
    a=(y-830+i*136+.37*(x-920))
    b=(x-980-.045*a+.27*(y-300))
    u=b/400
    d=a+305*np.abs(u)**1.7
    mask=(d<0)&(np.abs(u)<.98)
    if i:
        layer((d>0)&(d<56)&(np.abs(u)<1),canvas*col(1-.7*band(d,0,26)))
    layer(mask,ink*.63)
    layer(mask&(d<-10),metal*.68)
    layer(mask&(d<-12),metal*1.4)
    layer(mask&(d<-14),ink)
    body=col(.28+.83*band(u,-.29,.34)+.62*band(u,.53,.26))*base
    body+=col(.4*band(u,-.25,.24)+.18*band(d,-32,10))*jade
    body+=col(.46*band(u,-.4+.0006*a,.055)+.16*band(u,.45,.11))*white
    layer(mask&(d<-21),body)
    layer(mask&(d<-21)&(d>-29),body*.6+col(.21*band(u,.22,.28))*white)
    if i==4:
        gem=(np.abs(b)/24+np.abs(a+72)/38)
        layer(gem<1.12,metal*1.18)
        layer(gem<.94,ink)
        layer(gem<.74,red*col(.6+.67*(b<0)+.22*band(a,-60,6)))
fade=col(np.clip((x-525)/204,0,1))
pic=Image.fromarray(np.uint8(np.clip(canvas*fade+(1-fade)*[6,21,22],0,255)))
draw=ImageDraw.Draw(pic)
def txt(x,y,words,size,color='FFF0C6',name='msyh.ttc'):
    font=ImageFont.truetype('C:/Windows/Fonts/'+name,S*size)
    draw.text((x*S,y*S),words,fill='#'+color,font=font,anchor='lm')
txt(64,65,'ORBIT     /     11     +     HELIO',19,'D5AF65','arial.ttf')
txt(60,155,'御翠鎏金',58,'FFF0C6','simsun.ttc')
txt(64,235,'衔曦    ·    专属色彩与鳞甲意向',22,'9CC1B1')
for j,(label,h,p) in enumerate(tones):
    tx,ty=64+j%3*169,307+j//3*137
    draw.rounded_rectangle((tx*S,ty*S,(tx+152)*S,(ty+55)*S),radius=5*S,fill='#'+h,outline='#536659' if j==1 else None,width=S)
    txt(tx,ty+81,label,20)
    txt(tx+101,ty+81,f'{p}%',17,'A8BCAF','arial.ttf')
    txt(tx,ty+107,'#'+h,17,'A8BCAF','consola.ttf')
pic.resize((1280,640),Image.Resampling.LANCZOS).save(root/'previews/studies/Helio-palette.png')
