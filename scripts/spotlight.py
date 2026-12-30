"""Reproduce the two uncut Electron recordings and the desktop contact sheets."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import bisect, json, subprocess, hashlib

root=Path(__file__).resolve().parents[1]
previews=root/'previews'
evidence=root/'evidence'
read=lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
def text(canvas,at,caption,px,color='#efe4c3',face='msyh.ttc'):
    ImageDraw.Draw(canvas).text(at,caption,font=ImageFont.truetype(face,px),fill=color,anchor='lm')

def clip(mode,subtitle):
    shots=read(evidence/(mode+'.json'))['frames']
    assert all(v[3]==1 for v in shots)
    times=[v[0]-shots[0][0] for v in shots]
    where=root/'.work'/mode
    target=previews/('Orbit-'+mode+'.mp4')
    background=Image.new('RGB',(1280,720),'#081c20')
    d=ImageDraw.Draw(background)
    for j in range(400):
        x=j/400
        rgb=tuple(int(a+(b-a)*x) for a,b in zip((8,28,32),(17,56,52)))
        d.ellipse((230+j, -342+j,1680-j,1108-j),fill=rgb)
    text(background,(74,79),'Orbit',45,'#fff5d8','segoeuib.ttf')
    text(background,(204,84),'3.1',19,'#9cc7bb','segoeui.ttf')
    text(background,(78,250),'11    /    HELIO',22,'#95c6b8','segoeuib.ttf')
    text(background,(73,341),subtitle,68,'#f3db9d','msyhbd.ttc')
    text(background,(77,426),'衔曦    ·    御翠鎏金',26)
    text(background,(77,627),'透明小窗实录    /    本地预览',19,'#b3c9c4')
    text(background,(77,663),'256 × 248 DIP     ·     Windows x64',17,'#90afa8','segoeui.ttf')
    d.line((77,517,415,517),fill='#345853',width=3)
    fps=60
    writer=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-f','rawvideo','-s','1280x720',
        '-pix_fmt','rgb24','-framerate',str(fps),'-i','-','-an','-vcodec','libx264','-threads','4',
        '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709',
        '-color_primaries','bt709','-crf','15','-movflags','+faststart','-y',str(target)],stdin=subprocess.PIPE)
    previous=None
    try:
        for i in range(round(fps*times[-1]/1000)+1):
            ms=i*1000/fps
            k=max(0,bisect.bisect_right(times,ms)-1)
            if previous!=k:
                im=Image.open(where/f'{k}.png').convert('RGBA')
                assert im.size==(256,248)
                im=im.resize((512,496),Image.Resampling.LANCZOS)
                previous=k
            frame=background.copy()
            frame.paste(im,(629,115),im)
            ImageDraw.Draw(frame).line((77,517,77+round(ms/times[-1]*338),517),fill='#e9bf73',width=3)
            writer.stdin.write(frame.tobytes())
    finally:
        writer.stdin.close()
    assert writer.wait()==0
    positions=[round(x*times[-1]/19) for x in range(20)]
    board=Image.new('RGB',(1320,1120),'#0a1d21')
    for j,ms in enumerate(positions):
        k=max(0,bisect.bisect_right(times,ms)-1)
        im=Image.open(where/f'{k}.png').convert('RGBA')
        x,y=264*(j%5)+4,280*(j//5)
        board.paste(im,(x,y),im)
        text(board,(x+12,y+258),f'{k+1:03}     {times[k]/1000:.3f} s',15,'#afcbc2','segoeui.ttf')
    board.save(previews/('Orbit-'+mode+'.jpg'),quality=96)
    print(target.name,len(shots),times[-1],hashlib.sha256(target.read_bytes()).hexdigest())

def portraits(mode):
    ids=[p['id'] for p in read(root/'characters/registry.json')['characters']]
    scale=1 if mode=='portraits' else 1.5
    w,h=int(256*scale),int(248*scale)
    board=Image.new('RGB',(w*6,(h+27)*((len(ids)+2)//3)),'#142025')
    for i,id in enumerate(ids):
        for col,variant in enumerate(['day','night']):
            shot=Image.open(root/'.work'/mode/f'{id}-{variant}.png').convert('RGBA')
            x=(i%3*2+col)*w
            y=i//3*(h+27)
            board.paste('#f6f4f0' if not col else '#182127',(x,y,x+w,y+h))
            board.paste(shot,(x,y),shot)
            if not col:text(board,(x+10,y+h+12),id.upper()+'     /     '+str(int(100*scale))+'%',15,'#c7e1d3','segoeuib.ttf')
    board.save(evidence/(mode+'.png'))

if __name__=='__main__':
    clip('arrival','破界')
    clip('eclipse','日食归环')
    for name in ['portraits','portraits-hidpi']:portraits(name)
