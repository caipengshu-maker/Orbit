from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess as sp
from functools import lru_cache
root=Path(__file__).parent
paper='#f3f2ee'
@lru_cache
def font(sz,bold):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',sz)
def label(canvas,x,y,text,size,color='#222932',bold=False,anchor='lm'):
    ImageDraw.Draw(canvas).text((x,y),text,fill=color,font=font(size,bold),anchor=anchor)
def place(canvas,img,cx,cy,w):
    part=img.resize((w,w),Image.Resampling.LANCZOS)
    canvas.paste(part,(cx-w//2,cy-w//2),part)
def source(name):
    return Image.open(root/(name+'.png')).convert('RGBA')
board=Image.new('RGB',(1024,850),paper)
draw=ImageDraw.Draw(board)
draw.line((512,38,512,535),'#d4d4d1')
for x,filename,title in [(256,'before','3.0  ·  原版'),(768,'after0','巡风  ·  材质试样')]:
    label(board,x,50,title,24,bold=True,anchor='mm')
    place(board,source(filename),x,300,474)
draw.rectangle((0,568,1024,850),'#20252e')
for i,title in enumerate(['静候','察觉','被摸头','放松']):
    x=128+i*256
    place(board,source('after'+str(i)),x,675,202)
    label(board,x,805,title,21,'#f9f7f2',anchor='mm')
board.save(root/'Pip-study.jpg',quality=96,subsampling=0)
ff=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x660','-framerate','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-movflags','+faststart',str(root/'Pip-study.mp4')],stdin=sp.PIPE)
base=Image.new('RGB',(1080,660),paper)
ImageDraw.Draw(base).rectangle((664,0,1080,660),'#20252e')
label(base,872,87,'巡风   /   雪线橙',27,'#f9f7f2',True,'mm')
label(base,872,136,'微表情与材质试样',18,'#aab5c0',anchor='mm')
for i in range(165):
    image=base.copy()
    p=source('frames/p'+str(i))
    place(image,p,332,287,603)
    place(image,p,872,315,195)
    text=next(s for stop,s in [(11,'静候'),(22,'耳朵先动'),(57,'抬眼看你'),(94,'被摸头'),(135,'慢慢放松'),(170,'回到静候')] if i<stop)
    label(image,872,525,text,26,'#ffac76',True,'mm')
    ff.stdin.write(image.tobytes())
ff.stdin.close()
assert ff.wait()==0
