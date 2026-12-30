"""Assemble lossless Stage frames. This study does not capture a physical desktop."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import json, sys

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OUT = ROOT/'.work'/'acting31'/(sys.argv[1] if len(sys.argv)>1 else 'frames')
PAPER = '#edece7'
NIGHT = '#232830'
def board(folder, names, width=256, bg=NIGHT):
    h=round(width*248/256)
    result=Image.new('RGB',(width*len(names[0]), h*len(names)),bg)
    for i,row in enumerate(names):
        for j,k in enumerate(row):
            x=Image.open(folder/(k+'.png')).resize((width,h),Image.Resampling.LANCZOS)
            result.paste(x,(j*width,i*h),x)
    return result

catalog=json.loads((ROOT/'characters/registry.json').read_text('utf-8'))
reports=[]
for folder in sorted(OUT.iterdir()):
    if not (folder/'record.json').exists():
        continue
    record=json.loads((folder/'record.json').read_text('utf8'))
    reports.append(record)
    if record['mode']!='both':
        continue
    save=lambda image,suffix: image.save(OUT/f'{folder.name}-{suffix}.jpg',quality=96,subsampling=0)
    save(board(folder,[['relief','ponder','look']],340),'blind')
    save(board(folder,[['rest','ear','eyes','look'],['touch-left','touch-arc','touch','touch-right'],
                       ['touch-release','relax','meet','settled'],['thinking','ponder','completed','relief']]),'grid')

def font(n):
    return ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',n)

if all((OUT/('pip'+s)/'record.json').exists() for s in ['','-classic','-acting','-finish']):
    passes=['pip-classic','pip-acting','pip-finish','pip']
    cameras=[next(x['camera'] for x in reports if x['id']=='pip' and x['mode']==m)
             for m in ('classic','acting','finish','both')]
    assert all(cameras[0]==c for c in cameras)
    w,h=320,310
    grid=Image.new('RGB',(w*4,4*h+76),PAPER)
    draw=ImageDraw.Draw(grid)
    for i,(name,tag) in enumerate(zip(passes,['3.0  原版','表情层','材质与模型','3.1  合并'])):
        draw.text(((i+.5)*w,40),tag,font=font(23),anchor='mm',fill=NIGHT)
        for j,pose in enumerate(['ear','look','touch','relax']):
            grid.paste(board(OUT/name,[[pose]],w,PAPER if j<2 else NIGHT),(i*w,76+j*h))
    grid.save(OUT/'Pip-layers.jpg',quality=96,subsampling=0)

actors=[a for a in catalog['characters'] if (OUT/a['id']/'record.json').exists()]
for page,start in enumerate(range(0,len(actors),6)):
    rows=actors[start:start+6]
    cols=['3.0  静候','3.1  静候','先看向你','摸头','思考','松一口气']
    w,h=256,248
    grid=Image.new('RGB',(112+len(cols)*w,66+h*len(rows)),PAPER)
    draw=ImageDraw.Draw(grid)
    for j,label in enumerate(cols):
        draw.text((112+(j+.5)*w,33),label,font=font(20),anchor='mm',fill=NIGHT)
    for i,actor in enumerate(rows):
        name=json.loads((ROOT/'characters'/actor['manifest']).read_text('utf8'))['display_name']
        draw.text((56,66+(i+.5)*h),name,font=font(21),anchor='mm',fill=NIGHT)
        for j,pose in enumerate(['rest','rest','look','touch','ponder','relief']):
            folder=OUT/(actor['id']+('-classic' if j==0 else ''))
            if actor['id']=='beat' and pose=='touch':
                pose='touch-mid'
            if actor['id']=='fold' and pose=='rest' and all((OUT/k/'180.png').exists() for k in ('fold','fold-classic')):
                pose='180'
            if (folder/'record.json').exists():
                grid.paste(board(folder,[[pose]],w,PAPER if j<3 else NIGHT),(112+j*w,66+i*h))
            else:
                draw.text((112+w/2,66+(i+.5)*h),'—',font=font(24),anchor='mm',fill='#7f848a')
    grid.save(OUT/f'Acting-{page+1}.jpg',quality=96,subsampling=0)
(OUT/'acting.json').write_text(json.dumps(dict(
    method='Hidden Electron, Stage.draw(1/30), deterministic input and fixed camera. 20 selected frames per pass; 151 with --full (including all frames 180-325). Not a desktop recording.',
    columns=['classic:rest','both:rest','both:look','both:touch','both:ponder','both:relief'],
    exceptions={'beat':'touch-mid (252) instead of touch (246)','fold':'frame 180 instead of rest (184) in both passes when full samples exist'},
    records=reports),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
