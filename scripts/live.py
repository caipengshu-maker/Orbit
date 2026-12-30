"""Compose capturePage images at their actual timestamps. No system desktop is captured."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json, subprocess, bisect
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'evidence/live.json').read_text(encoding='utf-8'))
frames=data['frames']
out=root/'previews/Orbit-live.mp4'
work=root/'.work/live'
times=[x[0] for x in frames]
sections=[s['at'] for s in data['sections']]
bg=Image.new('RGB',(320,180))
for x in range(320):
    for y in range(180):
        c=(244,243,240)
        for cx,cy,r,p in [(219,42,154,(191,211,239)),(292,166,138,(254,214,189)),(85,185,140,(232,226,238))]:
            a=max(0,1-((x-cx)**2+(y-cy)**2)/r**2)**2
            c=tuple(round(j+(k-j)*a) for j,k in zip(c,p))
        bg.putpixel((x,y),c)
bg=bg.resize((1280,720),Image.Resampling.LANCZOS)
def text(canvas,x,y,s,n,font='msyh.ttc',color='#222329'):
    ImageDraw.Draw(canvas).text((x,y),s,font=ImageFont.truetype(font,n),fill=color,anchor='lm')
logo=Image.open(root/'companion/desktop/orbit.png').convert('RGBA').resize((56,56),Image.Resampling.LANCZOS)
bg.paste(logo,(82,68),logo)
text(bg,155,92,'Orbit',42,'segoeuib.ttf')
text(bg,272,97,'3.1',21,'segoeui.ttf')
text(bg,86,618,'透明小窗实录   /   本地模拟请求',20,color='#646773')
text(bg,86,661,'Windows x64      •      Electron',17,'segoeui.ttf','#646773')
pages=[]
for i,s in enumerate(data['sections']):
    page=bg.copy()
    text(page,87,286,f'{i+1:02}     /     {len(sections):02}',21,'segoeuib.ttf','#b9512c')
    text(page,83,372,s['label'],48,'msyhbd.ttc')
    pages.append(page)
fps=30
args=['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(fps),'-i','-',
      '-an','-c:v','libx264','-threads','5','-crf','15','-vf','scale=out_color_matrix=bt709,format=yuv420p',
      '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-y',str(out)]
p=subprocess.Popen(args,stdin=subprocess.PIPE)
last=None
try:
    for i in range(round(fps*data['durationMs']/1000)):
        now=i*1000/fps
        j=max(0,bisect.bisect_right(times,now)-1)
        k=bisect.bisect_right(sections,now)-1
        page=pages[k].copy()
        if j!=last:
            shot=Image.open(work/f'{j}.png').convert('RGBA')
            shot=shot.resize(tuple(round(d*1.26) for d in shot.size),Image.Resampling.LANCZOS)
            last=j
        _,dx,dy,*_=frames[j]
        page.paste(shot,(850+round(1.26*dx),325+round(1.26*dy)),shot)
        draw=ImageDraw.Draw(page)
        draw.rectangle((86,447,480,449),fill='#ddd9d5')
        draw.rectangle((86,447,86+round(394*now/data['durationMs']),449),fill='#df632c')
        p.stdin.write(page.tobytes())
finally:
    p.stdin.close()
if p.wait():raise RuntimeError('Could not encode capture')
print(len(frames),'captures,',len(frames)*1000/data['durationMs'],'captures/s')
