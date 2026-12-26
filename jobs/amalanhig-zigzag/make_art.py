import os, shutil
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(H,'..','..','kit'); A=H+'/art'
INK=(43,31,46,255); op=lambda p:Image.open(p).convert('RGBA')
for d in ('chars/poses','walk/office','p'): os.makedirs(f'{A}/{d}',exist_ok=True)
for f in os.listdir(f'{K}/chars/poses'):
    if f.startswith(('g_','legs_')): shutil.copy(f'{K}/chars/poses/{f}',f'{A}/chars/poses/{f}')
torso=op(f'{K}/walk/office/intern_torso.png'); ta=torso.getchannel('A')
def shirt(c1,c2,deco):
    g=Image.new('RGBA',torso.size); d=ImageDraw.Draw(g)
    for x in range(160,595):
        u=(x-160)/435; d.line([(x,650),(x,1170)],fill=tuple(int(a+(b-a)*u) for a,b in zip(c1,c2))+(255,))
    deco(d); g.putalpha(ta)
    g.paste(Image.new('RGBA',g.size,INK),(0,0),ImageChops.subtract(ta,ta.filter(ImageFilter.MinFilter(17)))); return g
def tee(d):
    d.arc([310,640,430,750],0,180,fill=INK,width=16)
    for y in (860,960): d.rectangle([150,y,600,y+38],fill=(250,235,190))
def barong(d):
    d.polygon([(310,690),(370,760),(430,690)],fill=(240,220,190),outline=INK)
    d.line([(370,760),(370,1150)],fill=(160,140,100),width=8)
    for x in (300,440):
        for y in range(790,1090,55): d.polygon([(x,y-22),(x+20,y),(x,y+22),(x-20,y)],outline=(170,140,90),width=6)
def sando(d):
    d.polygon([(150,640),(290,640),(250,840),(150,880)],fill=(196,214,190)); d.polygon([(600,640),(450,640),(490,840),(600,880)],fill=(196,214,190))
    d.arc([290,620,450,840],0,180,fill=INK,width=12)
def duster(d):
    for y in range(720,1160,90):
        for x in range(190+(y//90%2)*45,590,90):
            for dx,dy in ((0,-16),(16,0),(0,16),(-16,0)): d.ellipse([x+dx-13,y+dy-13,x+dx+13,y+dy+13],fill=(255,240,200))
            d.ellipse([x-9,y-9,x+9,y+9],fill=(230,150,40))
    d.polygon([(310,680),(370,760),(430,680)],fill=(250,225,200),outline=INK)
def skin(im):  # undead green
    r,g,b,a=im.split(); r=r.point(lambda v:v if v<80 else int(v*.78)); g=g.point(lambda v:v if v<80 else int(v*.95)); b=b.point(lambda v:v if v<80 else int(v*.80))
    return Image.merge('RGBA',(r,g,b,a))
def deyellow(im):
    px=im.load()
    for y in range(250,420):
        for x in range(740):
            r,g,b,a=px[x,y]
            if a>100 and r>110 and g>80 and r-b>55 and g-b>30: px[x,y]=(40,30,40,a)
    return im
def dodong(im,f):
    d=ImageDraw.Draw(deyellow(im))
    d.polygon([(200,400),(215,285),(270,330),(300,235),(360,310),(420,225),(455,305),(530,260),(535,400),(440,345),(330,355)],fill=(40,30,40),outline=INK)
    return im
def lolo(im,f):
    im=skin(deyellow(im)); d=ImageDraw.Draw(im)
    d.pieslice([195,265,545,480],180,360,fill=(225,228,235),outline=INK,width=14)
    for x in range(250,500,50): d.arc([x,300,x+90,430],200,300,fill=(150,150,165),width=9)
    for x in (320,425): d.polygon([(x-22,590),(x+22,590),(x,660)],fill=(255,255,255),outline=INK,width=8)
    return im
def goggles(im,f):
    im=lolo(im,f); d=ImageDraw.Draw(im)
    d.line([(190,470),(550,470)],fill=(30,90,200),width=26)
    for x in (300,440): d.ellipse([x-65,425,x+65,525],outline=(30,90,200),width=26)
    d.pieslice([200,260,540,450],180,360,fill=(240,70,60),outline=INK,width=14)
    return im
def lola(im,f):
    d=ImageDraw.Draw(deyellow(im))
    d.ellipse([310,175,430,290],fill=(205,205,215),outline=INK,width=14)
    d.pieslice([195,255,545,480],180,360,fill=(205,205,215),outline=INK,width=14)
    d.line([(300,230),(450,255)],fill=(200,50,60),width=16)
    for x in (270,475): d.ellipse([x-30,550,x+30,585],fill=(255,170,185))
    return im
def make(name,t,headfn):
    os.makedirs(f'{A}/chars/{name}',exist_ok=True); t.save(f'{A}/chars/{name}/body.png'); heads={}
    for f in ('deadpan','blink','sus','smug','shock','happy','talk'):
        heads[f]=headfn(op(f'{K}/chars/intern/h_{f}.png'),f); heads[f].save(f'{A}/chars/{name}/h_{f}.png')
    for i in range(8):
        w=op(f'{K}/walk/office/intern_walk{i}.png')
        def err(dy):
            m=ImageChops.difference(w.convert('RGB'),ImageChops.offset(torso,0,dy).convert('RGB')).convert('L').point(lambda v:255 if v<30 else 0)
            return ImageChops.multiply(m,ImageChops.offset(ta,0,dy).point(lambda v:255 if v>200 else 0))
        dy=max(range(-30,31),key=lambda y:err(y).histogram()[255])
        area=ImageChops.offset(ta,0,dy).point(lambda v:255 if v>200 else 0).filter(ImageFilter.MinFilter(5))
        arm=ImageChops.multiply(ImageChops.invert(err(dy)).point(lambda v:255 if v>128 else 0),
              w.convert('RGB').convert('L').point(lambda v:255 if v<60 else 0)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(17))
        w.paste(ImageChops.offset(t,0,dy),(0,0),ImageChops.multiply(ImageChops.subtract(area,arm),ImageChops.offset(t,0,dy).getchannel('A')))
        w.alpha_composite(heads['deadpan']); w.save(f'{A}/walk/office/{name}_walk{i}.png')
make('dodong',shirt((70,150,235),(30,80,160),tee),dodong)
make('lolo',shirt((252,246,220),(210,195,160),barong),lolo)
make('swim',shirt((150,185,150),(110,150,120),sando),goggles)
make('lola',shirt((225,90,120),(150,40,90),duster),lola)
def new(w,h): im=Image.new('RGBA',(w,h)); return im,ImageDraw.Draw(im)
def save(im,n): im.save(f'{A}/p/{n}.png')
F=lambda s:ImageFont.load_default(size=s)
im,d=new(360,330); d.arc([200,110,320,230],270,90,fill=INK,width=40); d.rounded_rectangle([60,80,260,290],30,fill=(245,245,250),outline=INK,width=14); d.ellipse([75,90,245,140],fill=(100,60,35))
for x in (110,170): d.arc([x,10,x+40,75],90,270,fill=(230,230,240),width=10)
save(im,'coffee')
im,d=new(260,260); d.ellipse([20,20,240,240],fill=(220,165,90),outline=INK,width=14); d.ellipse([190,10,270,90],fill=(0,0,0,0))
for p in ((90,90),(150,130),(95,160),(160,185)): d.ellipse([p[0],p[1],p[0]+18,p[1]+18],fill=(140,90,45))
save(im,'biscuit')
im,d=new(400,400); d.ellipse([20,20,380,380],fill=(250,245,230),outline=INK,width=18)
d.line([(200,200),(200,60)],fill=INK,width=20); d.line([(200,200),(200,95)],fill=INK,width=30)
for i,p in enumerate(((200,48),(345,200),(200,352),(55,200))): d.ellipse([p[0]-10,p[1]-10,p[0]+10,p[1]+10],fill=INK)
save(im,'clock')
def bubble(n,t,w=900,fill=(255,255,255)):
    im,d=new(w,320); d.ellipse([20,20,w-20,300],fill=fill,outline=INK,width=16); d.text((w/2,162),t,font=F(120),fill=INK,anchor='mm'); save(im,n)
bubble('amalanhig','AMALANHIG!',900,(255,235,120)); bubble('kili','KILI KILI!'); bubble('zigzag','MAG-ZIGZAG!'); bubble('ilog','SA ILOG!'); bubble('bogsh','BOGSH!',700,(255,190,90)); bubble('lo','PAANO KA, LO?',1000)
im,d=new(560,420); d.ellipse([60,90,440,370],fill=(245,165,170),outline=INK,width=16)
for x in (130,330): d.rounded_rectangle([x,330,x+55,400],12,fill=(225,135,145),outline=INK,width=10)
d.ellipse([330,60,520,240],fill=(245,165,170),outline=INK,width=16); d.ellipse([410,130,540,215],fill=(230,125,140),outline=INK,width=12)
for x in (450,490): d.ellipse([x,158,x+18,188],fill=INK)
for x in (385,450): d.ellipse([x,105,x+22,127],fill=INK)
d.polygon([(345,95),(355,20),(420,70)],fill=(230,125,140),outline=INK,width=10); d.arc([20,130,110,220],60,330,fill=INK,width=12); save(im,'pig')
im,d=new(700,520); d.rectangle([20,20,680,500],fill=(255,248,220),outline=(200,150,40),width=26)
for y,t,s in ((110,'CERTIFICATE',74),(220,'SWIMMING LESSONS',56),(300,'LOLO KULAS',70),(385,'1st PLACE',56)): d.text((350,y),t,font=F(s),fill=INK,anchor='mm')
d.ellipse([560,390,640,470],fill=(220,60,60),outline=INK,width=8); save(im,'cert')
im,d=new(700,460)
for pts in ([(100,440),(40,190),(220,330)],[(210,440),(230,60),(340,360)],[(330,440),(470,40),(480,350)],[(460,440),(660,180),(600,440)]): d.polygon(pts,fill=(190,230,255),outline=INK,width=12)
d.ellipse([90,360,610,440],fill=(190,230,255),outline=INK,width=12); save(im,'splash')
im,d=new(120,160); d.polygon([(60,12),(100,100),(20,100)],fill=(150,205,255)); d.ellipse([20,60,100,145],fill=(150,205,255),outline=INK,width=8); save(im,'sweat')
shutil.copy(f'{A}/chars/lolo/body.png',f'{A}/p/barong.png')
b=op(f'{A}/p/barong.png'); c=Image.new('RGBA',(b.getbbox()[2]-b.getbbox()[0]+80,b.getbbox()[3]-b.getbbox()[1]+80)); c.alpha_composite(b.crop(b.getbbox()),(40,40)); c.save(f'{A}/p/barong.png')
