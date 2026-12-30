"""Arrange unmodified Electron QA captures on a soft, light backdrop."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

root = Path(__file__).resolve().parents[1]
qa = root / ".work/qa"
out = root / "previews"
out.mkdir(exist_ok=True)
W,H = 1840,1080
bg = Image.new("RGB", (W//4,H//4))
colors = [(58,65,260,(219,230,248)),(388,162,208,(255,223,197)),(182,283,230,(239,236,247))]
for i in range(bg.width):
    for j in range(bg.height):
        pixel = (248,247,244)
        for x,y,r,c in colors:
            opacity = max(0,1-((x-i)**2+(y-j)**2)/r**2)**2
            pixel=tuple(round(a+(b-a)*opacity) for a,b in zip(pixel,c))
        bg.putpixel((i,j),pixel)
canvas=bg.resize((W,H),Image.Resampling.BICUBIC).convert("RGBA")
def image(file,xy):
    pic=Image.open(qa/file).convert('RGBA')
    if file=='studio.png':
        edge=Image.new('L',(4*pic.width,4*pic.height))
        ImageDraw.Draw(edge).rounded_rectangle((0,0,edge.width-1,edge.height-1),radius=88,fill=255)
        pic.putalpha(edge.resize(pic.size,Image.Resampling.LANCZOS))
    x,y=xy
    for offset,radius,alpha in [(20,33,.12),(4,7,.07)]:
        shade=Image.new('L',canvas.size)
        shade.paste(pic.getchannel("A"),(x,y+offset))
        shade=shade.filter(ImageFilter.GaussianBlur(radius)).point(lambda a:int(a*alpha))
        canvas.paste((52,44,48),mask=shade)
    canvas.alpha_composite(pic,xy)
def label(text,x,y,size,font='msyhbd.ttc',color='#23242b'):
    ImageDraw.Draw(canvas).text((x,y),text,fill=color,font=ImageFont.truetype(font,size),anchor='lm')
logo=Image.open(root/'companion/desktop/orbit.png').resize((66,66),Image.Resampling.LANCZOS)
canvas.alpha_composite(logo,(82,57))
label('Orbit',167,87,49,'segoeuib.ttf')
label('桌面伙伴',320,92,30)
label('Windows  /  3.1',1518,94,25,'segoeui.ttf','#66646d')
image("studio.png",(80,164))
image("request.png",(1390,149))
image("choiceMini.png",(1390,576))
canvas.convert("RGB").save(out/"Orbit-desktop.png",optimize=True)
