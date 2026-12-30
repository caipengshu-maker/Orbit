from PIL import Image,ImageDraw
from pathlib import Path
import math
folder=Path(__file__).resolve().parents[1]/'companion'/'desktop';folder.mkdir(exist_ok=True)
size=1024
im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
d.rounded_rectangle((16,16,1008,1008),radius=238,fill='#24252c')
def disk(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
disk(512,512,237,'#fff9ef')
pts=[]
for i in range(513):
 t=i/512*math.tau;x,y=435*math.cos(t),176*math.sin(t);a=-.61
 pts.append((512+x*math.cos(a)-y*math.sin(a),512+x*math.sin(a)+y*math.cos(a)))
d.line(pts,fill='#fff9ef',width=43,joint='curve');disk(759,242,125,'#24252c');disk(759,242,98,'#ff6d2d')
im=im.resize((256,256),Image.Resampling.LANCZOS);im.save(folder/'orbit.png');im.save(folder/'orbit.ico',sizes=[(s,s) for s in [16,24,32,48,64,128,256]])
