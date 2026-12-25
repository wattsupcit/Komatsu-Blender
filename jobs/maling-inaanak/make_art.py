import os, shutil, math
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(H,'..','..','kit'); A=H+'/art'
INK=(43,31,46,255)
op=lambda p:Image.open(p).convert('RGBA')
for d in ('chars/poses','walk/office','p'): os.makedirs(f'{A}/{d}',exist_ok=True)
for f in os.listdir(f'{K}/chars/poses'):
    if f.startswith(('g_','legs_')): shutil.copy(f'{K}/chars/poses/{f}',f'{A}/chars/poses/{f}')
torso=op(f'{K}/walk/office/intern_torso.png'); ta=torso.getchannel('A')
def shirt(c1,c2,deco):
    g=Image.new('RGBA',torso.size); d=ImageDraw.Draw(g)
    for x in range(160,595):
        u=(x-160)/435; d.line([(x,650),(x,1170)],fill=tuple(int(a+(b-a)*u) for a,b in zip(c1,c2))+(255,))
    deco(d); g.putalpha(ta)
    edge=ImageChops.subtract(ta,ta.filter(ImageFilter.MinFilter(17)))
    g.paste(Image.new('RGBA',g.size,INK),(0,0),edge); return g
def red(d):
    d.polygon([(300,680),(372,770),(330,800),(280,700)],fill=(255,240,220),outline=INK)
    d.polygon([(445,680),(372,770),(415,800),(465,700)],fill=(255,240,220),outline=INK)
    for y in (830,920,1010,1090): d.ellipse([360,y,386,y+26],fill=(255,205,60),outline=INK,width=4)
def green(d):
    d.rectangle([150,1010,600,1060],fill=(120,80,40),outline=INK,width=6)
    d.rectangle([340,1000,400,1070],fill=(240,190,60),outline=INK,width=8)
    for x in range(170,600,90): d.polygon([(x,660),(x+45,790),(x+90,660)],fill=(120,190,80),outline=INK)
def boyhead(im,face):
    px=im.load()
    for y in range(250,420):
        for x in range(740):
            r,g,b,a=px[x,y]
            if a>100 and r>110 and g>80 and r-b>55 and g-b>30: px[x,y]=(55,38,40,a)
    d=ImageDraw.Draw(im)
    for s in (-1,1): d.polygon([(368,478),(368+s*45,466),(368+s*105,500),(368+s*50,508)],fill=INK)
    if face=='sus':   # left eyebrow gone
        d.rounded_rectangle([244,343,352,382],16,fill=im.getpixel((300,400)))
        px=im.load()
        for y in range(338,388):   # blend the patch into the forehead shading
            for x in range(240,357):
                if px[x,y]==px[300,400]: px[x,y]=px[368,y]
    return im
def elfhead(im,face):
    d=ImageDraw.Draw(im)
    for s,x in ((-1,135),(1,590)): d.polygon([(x,430),(x+s*95,385),(x,540)],fill=(255,232,220),outline=INK,width=16)
    if face=='sus':
        d.line([(245,330),(345,395)],fill=INK,width=30); d.line([(490,330),(385,395)],fill=INK,width=30)
    d.polygon([(95,375),(210,230),(390,150),(560,215),(650,365),(500,320),(360,345),(230,320)],fill=(90,165,60),outline=INK,width=18)
    d.line([(130,360),(390,200),(610,345)],fill=(50,110,40),width=12)
    d.line([(390,160),(420,75),(465,60)],fill=INK,width=20)
    return im
def shorts(im):
    d=ImageDraw.Draw(im)
    d.polygon([(245,1140),(500,1140),(515,1300),(412,1305),(372,1205),(332,1305),(232,1295)],fill=(55,90,150),outline=INK,width=14)
    for x0 in (195,455): d.ellipse([x0,1555,x0+125,1597],fill=(215,50,50),outline=INK,width=10)
    return im
def make(name,torsoim,headfn,extra=None):
    os.makedirs(f'{A}/chars/{name}',exist_ok=True)
    torsoim.save(f'{A}/chars/{name}/body.png')
    heads={}
    for f in ('deadpan','blink','sus','smug','shock','happy','talk'):
        src=f if not (name=='boy' and f=='sus') else 'shock'
        heads[f]=headfn(op(f'{K}/chars/intern/h_{src}.png'),f); heads[f].save(f'{A}/chars/{name}/h_{f}.png')
    for i in range(8):
        w=op(f'{K}/walk/office/intern_walk{i}.png')
        diff=ImageChops.difference(w.convert('RGB'),torso.convert('RGB')).convert('L').point(lambda v:255 if v<12 else 0)
        mask=ImageChops.multiply(diff,ta.point(lambda v:255 if v>200 else 0))
        w.paste(torsoim,(0,0),ImageChops.multiply(mask,torsoim.getchannel('A')))
        if extra: extra(w)
        w.alpha_composite(heads['deadpan']); w.save(f'{A}/walk/office/{name}_walk{i}.png')
    return heads
make('boy',shirt((235,70,60),(150,25,35),red),boyhead,shorts)
if True:
    for n in ('stand','wide'): shorts(op(f'{K}/chars/poses/legs_{n}.png')).save(f'{A}/chars/poses/legs_{n}.png')
eh=make('elf',shirt((120,200,80),(50,120,45),green),elfhead)
# elf legs have no shorts: boy legs are swapped in by name in story.py
shutil.copy(f'{K}/chars/poses/legs_stand.png',f'{A}/chars/poses/plain.png')
sib=op(f'{A}/walk/office/elf_walk0.png'); sib.alpha_composite(eh['happy']); sib.save(f'{A}/p/sib.png')
def new(w,h): im=Image.new('RGBA',(w,h)); return im,ImageDraw.Draw(im)
def save(im,n): im.save(f'{A}/p/{n}.png')
F=lambda s:ImageFont.load_default(size=s)
im,d=new(640,340); d.rounded_rectangle([20,20,620,320],24,fill=(110,175,230),outline=INK,width=16); d.ellipse([60,80,240,260],fill=(200,225,250),outline=INK,width=8); d.text((430,170),'1000',font=F(130),fill=INK,anchor='mm'); save(im,'bill')
im,d=new(300,300); d.ellipse([20,20,280,280],fill=(215,185,90),outline=INK,width=18); d.ellipse([60,60,240,240],outline=(150,120,50),width=10); d.text((150,152),'1',font=F(150),fill=INK,anchor='mm'); save(im,'coin')
im,d=new(520,420); d.rounded_rectangle([20,100,500,400],40,fill=(135,85,50),outline=INK,width=16); d.polygon([(40,110),(120,30),(470,60),(480,110)],fill=(100,60,35),outline=INK,width=14)
for x in (110,200,300): d.ellipse([x,200,x+90,290],fill=(190,150,110),outline=INK,width=10)
save(im,'wallet')
im,d=new(220,460); d.rounded_rectangle([20,20,200,440],40,fill=(70,70,85),outline=INK,width=16); d.ellipse([75,55,145,125],fill=(225,60,60))
for y in (170,240,310):
    for x in (55,100,145): d.ellipse([x,y,x+26,y+26],fill=(230,230,235))
save(im,'remote')
im,d=new(520,380); d.ellipse([20,40,400,360],fill=(215,110,85),outline=INK,width=16); d.rounded_rectangle([370,170,480,220],20,fill=(250,240,225),outline=INK,width=12); d.ellipse([445,130,505,200],fill=(250,240,225),outline=INK,width=12)
for k in range(3): d.line([(80+k*80,90),(170+k*80,310)],fill=(160,70,55),width=10)
save(im,'ham')
im,d=new(360,280)
for x in (20,190): d.rounded_rectangle([x,20,x+150,260],70,fill=(215,50,50),outline=INK,width=14); d.line([(x+25,140),(x+75,60),(x+125,140)],fill=INK,width=18)
save(im,'slippers')
im,d=new(120,160); d.polygon([(60,12),(100,100),(20,100)],fill=(150,205,255)); d.ellipse([20,60,100,145],fill=(150,205,255),outline=INK,width=8); save(im,'sweat')
im,d=new(600,760)
pts=[(300+(270 if i%2==0 else 115)*math.sin(i*math.pi/5),300-(270 if i%2==0 else 115)*math.cos(i*math.pi/5)) for i in range(10)]
d.polygon(pts,fill=(255,205,50),outline=INK,width=16); d.ellipse([200,200,400,400],fill=(235,70,60),outline=INK,width=14)
for x in (150,450):
    for k in range(3): d.line([(x,520),(x-30+k*30,740)],fill=((235,70,60),(80,180,90),(255,205,50))[k],width=18)
save(im,'parol')
for n,t in (('knock','TOK TOK!'),('psst','Mano po...'),('mano','MANO PO!')):
    im,d=new(900,320); d.ellipse([20,20,880,300],fill=(255,255,255),outline=INK,width=16); d.text((450,162),t,font=F(130),fill=INK,anchor='mm'); save(im,n)
