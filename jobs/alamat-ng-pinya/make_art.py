"""Art for Alamat ng Pinya. python3 make_art.py"""
import os, shutil, math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); K=os.path.join(H,'..','..','kit'); A=H+'/art'
INK=(43,31,46,255); HAIR=(52,34,40,255); W_=(255,255,255,255)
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
    g.paste(Image.new('RGBA',g.size,INK),(0,0),ImageChops.subtract(ta,ta.filter(ImageFilter.MinFilter(17))))
    return g

def skirt(im,col,dots=None,apron=False):
    d=ImageDraw.Draw(im)
    d.polygon([(215,1115),(535,1115),(585,1340),(470,1360),(370,1340),(270,1360),(160,1340)],fill=col,outline=INK,width=15)
    if dots:
        for x,y in ((250,1190),(340,1270),(430,1185),(500,1275),(225,1295),(385,1165)): d.ellipse([x-18,y-18,x+18,y+18],fill=dots)
    if apron:
        d.polygon([(285,1010),(465,1010),(495,1300),(255,1300)],fill=(250,244,230),outline=INK,width=12)
        d.rounded_rectangle([325,1150,425,1225],14,outline=INK,width=9)

def rosadeco(d):
    d.polygon([(285,665),(372,800),(460,665)],fill=(250,235,210),outline=INK)
    d.ellipse([352,800,392,840],fill=(245,200,70),outline=INK,width=6)
def pinangdeco(d):
    d.polygon([(290,665),(370,745),(450,665)],fill=(255,255,255),outline=INK)
    for x,y in ((230,820),(300,940),(440,880),(510,1000),(250,1060),(410,1080)): d.ellipse([x-18,y-18,x+18,y+18],fill=(225,60,70))
    d.rectangle([150,1095,600,1140],fill=(225,60,70),outline=INK,width=8)

# ---- faces
def wipe(im,box):
    """cover features with the face shading of row 392, soft edges"""
    box=(max(box[0],190),box[1],min(box[2],555),box[3])
    row=im.crop((0,392,740,393)).resize((740,1600))
    m=Image.new('L',im.size); ImageDraw.Draw(m).rounded_rectangle(box,50,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(14))
    im.paste(row,(0,0),ImageChops.multiply(m,im.getchannel('A')))
def face(kind,im):
    d=ImageDraw.Draw(im)
    if kind=='angry':
        wipe(im,(170,340,580,600))
        d.line([(215,345),(335,405)],fill=INK,width=30); d.line([(525,345),(405,405)],fill=INK,width=30)
        for x in (285,455): d.ellipse([x-22,420,x+22,470],fill=INK)
        d.ellipse([290,505,450,625],fill=INK); d.ellipse([320,570,420,620],fill=(215,70,80))
    if kind=='cry':
        wipe(im,(170,340,580,600))
        d.line([(225,390),(325,355)],fill=INK,width=22); d.line([(515,390),(415,355)],fill=INK,width=22)
        for x in (285,455):
            d.arc([x-45,415,x+45,485],200,340,fill=INK,width=18)
            d.polygon([(x-22,460),(x+22,460),(x+30,590),(x-30,590)],fill=(150,205,255))
            d.ellipse([x-32,565,x+32,630],fill=(150,205,255))
        d.ellipse([335,540,405,595],fill=INK)
    if kind=='confused':
        wipe(im,(170,335,580,600))
        d.line([(230,385),(320,385)],fill=INK,width=20); d.arc([410,325,510,395],190,350,fill=INK,width=20)
        for x in (285,455):
            d.ellipse([x-38,412,x+38,488],fill=W_,outline=INK,width=11); d.ellipse([x-12,438,x+16,466],fill=INK)
        d.line([(320,550),(350,535),(380,555),(415,538)],fill=INK,width=16,joint='curve')
    if kind=='bored':
        wipe(im,(170,390,580,600))
        for x in (285,455):
            d.line([(x-48,440),(x+48,440)],fill=INK,width=20); d.pieslice([x-30,415,x+30,475],0,180,fill=INK)
        d.ellipse([340,525,405,580],fill=INK)

def hair(who,im):
    px=im.load()
    for y in range(270,400):
        for x in range(90,650):
            r,g,b,a=px[x,y]
            if a>60 and r-b>70 and g>110: px[x,y]=HAIR[:3]+(a,)
    d=ImageDraw.Draw(im)
    if who=='rosa':
        d.ellipse([285,95,465,255],fill=HAIR,outline=INK,width=16)
        d.polygon([(92,470),(96,345),(150,262),(250,210),(370,196),(490,210),(590,262),(642,345),(646,470),(598,450),(570,352),(470,318),(374,296),(280,330),(175,350),(140,455)],fill=HAIR,outline=INK,width=16)
        d.line([(300,200),(440,200)],fill=(245,200,70,255),width=26)
        d.arc([180,235,370,360],200,300,fill=(120,95,105,255),width=10)
    else:
        for cx in (88,652):
            d.ellipse([cx-68,400,cx+68,600],fill=HAIR,outline=INK,width=16)
        d.polygon([(92,455),(96,320),(170,230),(280,190),(400,184),(520,210),(610,285),(648,455),(590,420),(560,335),(515,365),(470,312),(420,358),(360,305),(300,355),(245,310),(190,358),(150,340),(135,445)],fill=HAIR,outline=INK,width=16)
        for cx in (112,628):
            for s in (-1,1): d.polygon([(cx,400),(cx+s*70,352),(cx+s*62,440)],fill=(225,60,70),outline=INK,width=11)
            d.ellipse([cx-24,378,cx+24,424],fill=(225,60,70),outline=INK,width=10)
    for x0,s in ((250,-1),(490,1)): pass

def shift(im,dx,dy):
    o=Image.new('RGBA',im.size); o.paste(im,(dx,dy)); return o
_off={}
def offset(w):
    """how far the torso moves in this walk drawing"""
    key=w.tobytes()[::4001]
    if key not in _off:
        box=(230,850,520,1090); ref=torso.crop(box).convert('L'); best=None
        for dy in range(-30,31,2):
            for dx in range(-24,25,2):
                c=w.crop((box[0]+dx,box[1]+dy,box[2]+dx,box[3]+dy)).convert('L')
                h=ImageChops.difference(c,ref).histogram(); e=sum(min(v,60)*n for v,n in enumerate(h))
                if best is None or e<best[0]: best=(e,dx,dy)
        _off[key]=best[1:]
    return _off[key]

FACES=('deadpan','blink','sus','smug','shock','happy','talk')
def make(name,torsoim,custom,skirtkw):
    os.makedirs(f'{A}/chars/{name}',exist_ok=True)
    body=torsoim.copy(); skirt(body,**skirtkw); body.save(f'{A}/chars/{name}/body.png')
    heads={}
    for f in FACES:
        src,kind=custom.get(f,(f,None))
        im=op(f'{K}/chars/intern/h_{src}.png')
        if kind: face(kind,im)
        hair(name,im); heads[f]=im; im.save(f'{A}/chars/{name}/h_{f}.png')
    for i in range(8):
        w=op(f'{K}/walk/office/intern_walk{i}.png'); dx,dy=offset(w)
        t1=shift(torsoim,dx,dy)
        rim=t1.getchannel('A').filter(ImageFilter.MaxFilter(13))
        w.paste(Image.new('RGBA',w.size,INK),(0,0),rim.point(lambda v:255 if v>128 else 0))
        w.alpha_composite(t1)
        sk=Image.new('RGBA',w.size); skirt(sk,**skirtkw); w.alpha_composite(shift(sk,dx,dy))
        w.alpha_composite(op(f'{K}/walk/office/arms_w{i}.png'))
        w.alpha_composite(shift(heads['deadpan'],dx,dy)); w.save(f'{A}/walk/office/{name}_walk{i}.png')

make('rosa',shirt((60,140,135),(30,85,95),rosadeco),{'sus':('deadpan','angry'),'smug':('deadpan','cry')},dict(col=(140,60,75,255),apron=True))
make('pinang',shirt((255,214,70),(235,160,35),pinangdeco),{'sus':('deadpan','confused'),'smug':('deadpan','bored')},dict(col=(250,190,50,255),dots=(225,60,70,255)))

# ---- props (all padded)
def new(w,h): im=Image.new('RGBA',(w,h)); return im,ImageDraw.Draw(im)
def save(im,n): im.save(f'{A}/p/{n}.png')
F=lambda s:ImageFont.load_default(size=s)

def pineapple(n,eyes='open',look=(0,0)):
    im,d=new(760,1100)
    for a,L,c in ((-62,250,(70,140,60)),(62,250,(70,140,60)),(-38,320,(85,160,65)),(38,320,(85,160,65)),(-16,370,(105,180,75)),(16,370,(105,180,75)),(0,380,(125,195,85))):
        r=math.radians(a); bx,by=380,430; tip=(bx+L*math.sin(r),by-L*math.cos(r))
        d.polygon([(bx-55,by),((bx+tip[0])/2-45*math.cos(r),(by+tip[1])/2-45*math.sin(r)),tip,((bx+tip[0])/2+45*math.cos(r),(by+tip[1])/2+45*math.sin(r)),(bx+55,by)],fill=c,outline=INK,width=13)
    body,bd=new(760,1100); bd.ellipse([140,390,620,1070],fill=(248,190,45))
    for k in range(-12,13):
        bd.line([(k*95-300,390),(k*95+380,1070)],fill=(190,125,30),width=10)
        bd.line([(k*95+1060,390),(k*95+380,1070)],fill=(190,125,30),width=10)
    body.putalpha(ImageChops.multiply(body.getchannel('A'),(lambda m:(ImageDraw.Draw(m).ellipse([140,390,620,1070],fill=255),m)[1])(Image.new('L',(760,1100)))))
    im.alpha_composite(body); d.ellipse([140,390,620,1070],outline=INK,width=20)
    if eyes!='none':
        spots=[(285,600,66),(475,600,66),(380,500,40),(215,715,42),(380,730,48),(545,715,42),(290,845,44),(470,845,44),(205,875,30),(555,875,30),(380,950,40),(295,1005,28),(465,1005,28),(235,545,28),(525,545,28)]
        for x,y,r in spots:
            if eyes=='closed': d.arc([x-r,y-r*.6,x+r,y+r*.6],20,160,fill=INK,width=12); continue
            d.ellipse([x-r,y-r,x+r,y+r],fill=W_,outline=INK,width=10)
            px,py=x+look[0]*r*.38,y+look[1]*r*.38; q=r*.5
            d.ellipse([px-q,py-q,px+q,py+q],fill=INK); d.ellipse([px-q*.6,py-q*.6,px-q*.1,py-q*.1],fill=W_)
    for s in (-1,1): d.polygon([(380,395),(380+s*95,335),(380+s*85,450)],fill=(225,60,70),outline=INK,width=11)
    d.ellipse([350,365,410,425],fill=(225,60,70),outline=INK,width=10)
    save(im,n)
pineapple('pine','none'); pineapple('pine_closed','closed'); pineapple('pine_eyes','open')
pineapple('pine_left','open',(-1,0)); pineapple('pine_right','open',(1,0)); pineapple('pine_down','open',(0,1))

im,d=new(220,180); d.ellipse([15,25,205,155],fill=W_,outline=INK,width=14); d.ellipse([75,50,155,130],fill=INK); d.ellipse([90,62,115,87],fill=W_); save(im,'eye')
im,d=new(600,520); d.ellipse([40,120,560,490],fill=(190,95,60),outline=INK,width=18); d.ellipse([130,70,470,190],fill=(160,75,50),outline=INK,width=16); d.ellipse([265,30,335,95],fill=(150,70,45),outline=INK,width=14); d.arc([100,180,500,440],30,150,fill=(225,140,95),width=16); save(im,'palayok')
im,d=new(520,600); d.polygon([(110,130),(410,130),(480,320),(470,560),(50,560),(40,320)],fill=(222,200,160),outline=INK,width=18); d.polygon([(130,140),(90,40),(200,80),(260,30),(320,80),(430,40),(390,140)],fill=(205,180,140),outline=INK,width=14); d.line([(120,140),(400,140)],fill=(150,90,50),width=26); d.text((260,360),'BIGAS',font=F(105),fill=INK,anchor='mm'); save(im,'bigas')
im,d=new(260,720); d.rounded_rectangle([105,40,155,520],22,fill=(190,135,75),outline=INK,width=14); d.pieslice([30,470,230,680],0,180,fill=(130,82,45),outline=INK,width=14); save(im,'sandok')
im,d=new(400,900); d.rounded_rectangle([175,30,225,520],22,fill=(190,135,75),outline=INK,width=14); d.polygon([(160,500),(240,500),(360,840),(300,865),(250,835),(200,868),(150,835),(95,865),(40,840)],fill=(215,185,100),outline=INK,width=16)
for x in range(80,340,40): d.line([(200,540),(x,820)],fill=(150,120,60),width=7)
d.rectangle([155,500,245,560],fill=(215,60,60),outline=INK,width=10); save(im,'walis')
for n,t,c in (('q','?',(255,215,60)),('anger','!!',(235,60,60))):
    im,d=new(300,320); d.text((150,160),t,font=F(250),fill=c,anchor='mm',stroke_width=14,stroke_fill=INK); save(im,n)
im,d=new(300,420); d.polygon([(90,30),(210,30),(210,230),(275,230),(150,390),(25,230),(90,230)],fill=(230,55,60),outline=INK,width=18); save(im,'arrow')
im,d=new(300,280); d.ellipse([30,40,170,170],fill=(235,70,100)); d.ellipse([130,40,270,170],fill=(235,70,100)); d.polygon([(36,135),(264,135),(150,255)],fill=(235,70,100)); save(im,'heart')
im,d=new(130,170); d.polygon([(65,15),(105,105),(25,105)],fill=(150,205,255)); d.ellipse([25,65,105,150],fill=(150,205,255),outline=INK,width=8); save(im,'sweat')
im,d=new(720,560)
pts=[(360,280),(200,300),(520,300),(280,180),(440,180),(280,390),(440,390),(150,220),(570,220),(360,130),(360,430),(150,370),(570,370)]
for x,y in pts: d.ellipse([x-110,y-100,x+110,y+100],fill=INK)
for x,y in pts: d.ellipse([x-96,y-86,x+96,y+86],fill=(245,240,235))
save(im,'poof')
im,d=new(240,240); d.polygon([(120,10),(143,97),(230,120),(143,143),(120,230),(97,143),(10,120),(97,97)],fill=(255,240,150),outline=INK,width=7); save(im,'spark')
im,d=new(460,240)
for s in (-1,1): d.polygon([(230,110),(230+s*190,30),(230+s*180,200)],fill=(225,60,70),outline=INK,width=16)
d.ellipse([185,70,275,155],fill=(225,60,70),outline=INK,width=14); save(im,'ribbon')
im,d=new(640,520); d.ellipse([20,20,620,420],fill=W_,outline=INK,width=16)
for x,y,r in ((160,450,32),(100,490,20)): d.ellipse([x-r,y-r,x+r,y+r],fill=W_,outline=INK,width=10)
d.pieslice([170,90,470,350],0,180,fill=(215,75,70),outline=INK,width=14); d.ellipse([175,190,465,250],fill=(250,245,225),outline=INK,width=12)
for x in (260,330,400): d.line([(x,170),(x+18,140),(x,110),(x+18,80)],fill=(150,150,165),width=12,joint='curve')
save(im,'lugaw')
im,d=new(900,360); d.text((450,180),'PINYA!',font=F(230),fill=(255,205,50),anchor='mm',stroke_width=18,stroke_fill=INK); save(im,'pinya_word')
im,d=new(900,440)
edge=[(40,400),(55,230),(130,120),(240,75),(330,110),(450,60),(570,105),(690,80),(790,140),(850,250),(865,400),(760,385),(650,412),(540,388),(430,412),(320,390),(210,414),(120,388)]
d.polygon(edge,fill=(196,92,110))
tile=Image.new('RGBA',(900,440)); td=ImageDraw.Draw(tile)
for i in range(10):
    for j in range(5):
        if (i+j)%2: td.rectangle([i*95,j*90,i*95+95,j*90+90],fill=(232,160,130))
        if (i+j)%4==0: td.ellipse([i*95+30,j*90+30,i*95+65,j*90+65],fill=(250,225,170))
mask=Image.new('L',(900,440)); ImageDraw.Draw(mask).polygon(edge,fill=255)
im.paste(tile,(0,0),ImageChops.multiply(mask,tile.getchannel('A')))
d.line(edge+[edge[0]],fill=INK,width=17,joint='curve')
for p in ([(200,120),(230,250),(200,370)],[(600,130),(640,260),(610,370)],[(380,95),(400,190)]): d.line(p,fill=(130,55,75),width=10,joint='curve')
save(im,'blanket')
im,d=new(240,120); d.rounded_rectangle([20,20,220,100],30,fill=(215,240,255),outline=INK,width=11); save(im,'cloth')

def carabao(n,side):
    im,d=new(700,800); G=(105,100,115); G2=(135,130,145)
    d.arc([25,60,340,420],90,300,fill=INK,width=74); d.arc([340,60,655,420],240,90,fill=INK,width=74)
    d.arc([38,73,327,407],95,295,fill=(225,215,190),width=46); d.arc([353,73,642,407],245,85,fill=(225,215,190),width=46)
    for s in (-1,1):
        cx=340+s*215; d.ellipse([cx-105,365,cx+105,470],fill=G,outline=INK,width=16); d.ellipse([cx-55,392,cx+55,443],fill=(215,140,150))
    d.rounded_rectangle([180,250,500,720],140,fill=G,outline=INK,width=20)
    d.ellipse([200,560,480,760],fill=G2,outline=INK,width=16)
    for x in (265,415): d.ellipse([x-22,635,x+22,690],fill=INK)
    for x in (265,415):
        d.ellipse([x-48,400,x+48,490],fill=W_,outline=INK,width=11); px=x+side*22
        d.ellipse([px-20,428,px+20,468],fill=INK)
    d.arc([270,660,410,725],20,160,fill=INK,width=12)
    save(im,n)
carabao('carabao',0); carabao('carabao_side',-1)

im,d=new(900,380); d.ellipse([20,120,880,350],fill=(240,240,245),outline=INK,width=18); d.ellipse([110,150,790,300],outline=(160,180,210),width=10)
for x,y in ((250,200),(450,235),(640,195)):
    d.ellipse([x-130,y-75,x+130,y+65],fill=(252,205,55),outline=INK,width=14); d.ellipse([x-35,y-27,x+35,y+17],fill=(225,165,35),outline=INK,width=8)
    for k in range(8):
        a=k*math.pi/4; d.line([(x+50*math.cos(a),y-5+32*math.sin(a)),(x+105*math.cos(a),y-5+55*math.sin(a))],fill=(225,165,35),width=9)
save(im,'slices')
im,d=new(300,800); d.rounded_rectangle([115,240,185,760],30,fill=(200,205,215),outline=INK,width=14)
d.rounded_rectangle([60,180,240,300],30,fill=(200,205,215),outline=INK,width=14)
for x in (70,135,200): d.rounded_rectangle([x,30,x+32,220],14,fill=(200,205,215),outline=INK,width=11)
save(im,'fork')
im,d=new(300,420); d.line([(150,400),(150,220)],fill=(80,140,60),width=26)
for s in (-1,1): d.ellipse([150+s*70-65,150,150+s*70+65,235],fill=(130,195,85),outline=INK,width=12)
d.ellipse([105,60,195,225],fill=(150,210,95),outline=INK,width=12); save(im,'sprout')
im,d=new(800,500)
for a in (-75,-55,-35,-15,15,35,55,75):
    r=math.radians(a); tip=(400+370*math.sin(r),450-370*math.cos(r))
    d.polygon([(360,460),((400+tip[0])/2-40*math.cos(r),(450+tip[1])/2-40*math.sin(r)),tip,(440,460)],fill=(75,135,70),outline=INK,width=12)
save(im,'leaves')
im,d=new(700,900)
d.rounded_rectangle([320,380,380,870],25,fill=(120,150,75),outline=INK,width=14)
for a,L in ((-95,300),(-55,340),(-15,360),(25,350),(65,330),(100,280)):
    r=math.radians(a); bx,by=350,400; tip=(bx+L*math.sin(r),by-L*math.cos(r)*.95)
    d.polygon([(bx,by),((bx+tip[0])/2-70*math.cos(r),(by+tip[1])/2-70*math.sin(r)),tip,((bx+tip[0])/2+70*math.cos(r),(by+tip[1])/2+70*math.sin(r))],fill=(85,155,70),outline=INK,width=13)
    d.line([(bx,by),tip],fill=(150,200,100),width=10)
save(im,'saging')
im,d=new(200,300); d.polygon([(100,20),(165,150),(150,240),(100,280),(50,240),(35,150)],fill=(245,130,40),outline=INK,width=10); d.polygon([(100,110),(135,200),(100,255),(65,200)],fill=(255,215,70)); save(im,'flame')
im,d=new(360,360); d.ellipse([20,20,340,340],fill=(255,244,200)); save(im,'moon')
print('art ok')
