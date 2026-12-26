"""Draws every new picture for this job: python3 make_art.py"""
import os, shutil, math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter
J = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(J, '../../kit'); A = os.path.join(J, 'art')
INK = (43, 30, 46, 255); FACES = ('deadpan', 'blink', 'sus', 'smug', 'shock', 'happy')
random.seed(7)
def load(p): return Image.open(p).convert('RGBA')
def save(im, *p):
    q = os.path.join(A, *p); os.makedirs(os.path.dirname(q), exist_ok=True); im.save(q)
def grad(size, a, b):
    g = Image.new('RGBA', size); d = ImageDraw.Draw(g)
    for x in range(size[0]):
        u = x/size[0]; d.line([(x, 0), (x, size[1])], fill=tuple(int(p+(q-p)*u) for p, q in zip(a, b))+(255,))
    return g

def outfit(kind):
    old = load(f'{K}/chars/hr/body.png'); bb = old.getchannel('A').getbbox(); x0, y0, x1, y1 = bb
    m = old.getchannel('A').point(lambda a: 255 if a > 128 else 0)
    if kind == 'bebang':   # long patched duster that flares below the torso
        d = ImageDraw.Draw(m)
        d.polygon([(x0+25, y1-130), (x1-25, y1-130), (x1+40, y1+200), (x0-40, y1+200)], fill=255)
        cols = ((132, 82, 158), (74, 40, 100))
    else: cols = ((255, 120, 180), (214, 55, 125))
    body = Image.new('RGBA', old.size); body.paste(grad(old.size, *cols), (0, 0), m)
    d = ImageDraw.Draw(body); h = m.getbbox()[3]
    if kind == 'bebang':
        for px, py, c in ((x0+50, y1-20, (190, 140, 60)), (x1-120, y1+70, (80, 130, 110)), (x0+150, y0+150, (160, 70, 80))):
            d.rectangle([px, py, px+68, py+68], fill=c+(255,), outline=INK, width=6)
            for k in range(8, 68, 18): d.line([(px+k, py-8), (px+k, py+10)], fill=INK, width=4)
    else:
        for i in range(x0, x1, 80):
            for k in range(y0+70, y1, 85):
                cx, cy = i + (40 if (k//85) % 2 else 0), k
                for a in range(5): d.ellipse([cx+14*math.cos(a*1.257)-10, cy+14*math.sin(a*1.257)-10, cx+14*math.cos(a*1.257)+10, cy+14*math.sin(a*1.257)+10], fill=(255, 245, 250, 255))
                d.ellipse([cx-8, cy-8, cx+8, cy+8], fill=(255, 205, 60, 255))
    body.putalpha(ImageChops.multiply(body.getchannel('A'), m))
    edge = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(15)))
    body.paste(Image.new('RGBA', old.size, INK), (0, 0), edge)
    d = ImageDraw.Draw(body); cx = 370
    d.arc([cx-60, y0-45, cx+60, y0+45], 0, 180, fill=INK, width=10)   # neckline
    return old, body

def headgear(head, kind):
    im = head.copy(); d = ImageDraw.Draw(im)
    bx = head.getchannel('A').point(lambda a: 255 if a > 40 else 0).getbbox()
    x0, y0, x1, _ = bx; cx = (x0+x1)//2
    if kind == 'bebang':   # hair bun and red headscarf
        d.ellipse([cx-85, y0-105, cx+85, y0+50], fill=(150, 146, 160, 255), outline=INK, width=14)
        d.chord([x0-6, y0-12, x1+6, y0+270], 180, 360, fill=(186, 45, 55, 255), outline=INK, width=14)
        d.polygon([(x1-40, y0+120), (x1+60, y0+190), (x1+10, y0+215), (x1+45, y0+290), (x1-50, y0+170)], fill=(186, 45, 55, 255), outline=INK)
        for i in range(x0+80, x1-60, 75): d.ellipse([i, y0+45, i+22, y0+67], fill=(255, 230, 210, 255))
    else:                  # hair rollers
        for i, x in enumerate((x0+55, cx-95, cx+15, x1-160)):
            y = y0 - 35 + (30 if i in (0, 3) else 0)
            d.rounded_rectangle([x, y, x+105, y+80], 36, fill=(120, 215, 235, 255), outline=INK, width=12)
            for k in (35, 70): d.line([(x+k, y+8), (x+k, y+72)], fill=(60, 140, 180, 255), width=8)
    return im

for name, kind in (('bebang', 'bebang'), ('marites', 'marites')):
    old, body = outfit(kind); save(body, 'chars', name, 'body.png')
    for f in FACES:
        save(headgear(load(f'{K}/chars/hr/h_{f}.png'), kind), 'chars', name, f'h_{f}.png')
    # talking / singing mouth
    s = load(f'{K}/chars/hr/h_shock.png'); save(headgear(load(f'{K}/chars/hr/h_happy.png') if kind == 'marites' else s, kind), 'chars', name, 'h_talk.png')
    torso = load(f'{K}/walk/office/hr_torso.png')
    for i in range(8):
        w = load(f'{K}/walk/office/hr_walk{i}.png')
        diff = ImageChops.difference(w.convert('RGB'), torso.convert('RGB')).convert('L').point(lambda v: 255 if v < 12 else 0)
        same = ImageChops.multiply(diff, torso.getchannel('A').point(lambda a: 255 if a > 100 else 0)).filter(ImageFilter.MaxFilter(5))
        clear = w.copy(); clear.paste((0, 0, 0, 0), (0, 0), same)
        out = body.copy(); out.alpha_composite(clear)
        if kind == 'bebang':   # the duster hangs in front of the legs
            yb = torso.getchannel('A').getbbox()[3] - 12
            out.alpha_composite(body.crop((0, yb, 740, 1600)), (0, yb))
        # head gear goes on top of the full drawing
        gear = headgear(load(f'{K}/chars/hr/h_deadpan.png'), kind)
        nk = Image.new('RGBA', out.size); nk.alpha_composite(gear); out.alpha_composite(nk)
        save(out, 'walk', 'random', f'{name}_walk{i}.png')
shutil.copytree(f'{K}/chars/poses', f'{A}/chars/poses', dirs_exist_ok=True)

# ---------- props (600x600, padded), drawn at 2x for clean edges
def canvas(): im = Image.new('RGBA', (1200, 1200)); return im, ImageDraw.Draw(im)
def done(im, name): save(im.resize((600, 600), Image.LANCZOS), 'p', name + '.png')
CLOTH = (206, 170, 118, 255)
def doll(face):
    im, d = canvas(); L = dict(fill=CLOTH, outline=INK, width=16)
    d.rounded_rectangle([390, 760, 540, 1110], 70, **L); d.rounded_rectangle([660, 760, 810, 1110], 70, **L)
    d.rounded_rectangle([170, 530, 460, 660], 60, **L); d.rounded_rectangle([740, 530, 1030, 660], 60, **L)
    d.rounded_rectangle([400, 480, 800, 850], 110, **L); d.ellipse([350, 90, 850, 540], **L)
    for y in range(580, 800, 70): d.line([(580, y), (620, y+40)], fill=INK, width=12); d.line([(620, y), (580, y+40)], fill=INK, width=12)
    if not face:
        for x in (480, 640):
            d.line([(x, 260), (x+80, 340)], fill=INK, width=18); d.line([(x+80, 260), (x, 340)], fill=INK, width=18)
        d.arc([520, 360, 680, 460], 20, 160, fill=INK, width=16)
    return im
def selfie():
    im = Image.new('RGBA', (520, 600), (255, 252, 240, 255)); inner = Image.new('RGBA', (460, 470), (150, 215, 240, 255))
    h = load(f'{A}/chars/bebang/h_happy.png'); h = h.crop(h.getbbox()); h.thumbnail((410, 430))
    d = ImageDraw.Draw(inner); d.rounded_rectangle([60, 360, 400, 600], 90, fill=(120, 70, 150, 255), outline=INK, width=10)
    inner.alpha_composite(h, ((460-h.width)//2, 20))
    # peace sign
    for dx in (0, 45): d.line([(385, 360), (370+dx, 240)], fill=INK, width=24)
    d.ellipse([355, 335, 415, 395], fill=INK)
    im.paste(inner, (30, 30)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 519, 599], outline=INK, width=12)
    for k, x in enumerate((130, 210, 290)): d.ellipse([x, 525, x+50, 570], fill=(230, 70, 110, 255))
    return im
done(doll(False), 'doll')
s = selfie()
f = doll(True); p = s.resize((430, 496), Image.LANCZOS); f.alpha_composite(p, (385, 70))
d = ImageDraw.Draw(f); d.polygon([(520, 40), (690, 55), (680, 120), (510, 105)], fill=(250, 225, 120, 235))
done(f, 'doll_face')
im, d = canvas(); im.alpha_composite(s.rotate(-6, expand=True, resample=Image.BICUBIC).resize((760, 866), Image.LANCZOS), (220, 170)); done(im, 'selfie')
im, d = canvas(); d.line([(200, 600), (980, 600)], fill=INK, width=60); d.line([(205, 600), (975, 600)], fill=(205, 215, 230, 255), width=34)
d.polygon([(970, 570), (1110, 600), (970, 630)], fill=(205, 215, 230, 255), outline=INK); d.ellipse([90, 530, 240, 670], fill=(225, 55, 70, 255), outline=INK, width=16); done(im, 'needle')
im, d = canvas(); d.ellipse([200, 470, 950, 730], fill=(90, 210, 200, 255), outline=INK, width=16); d.line([(120, 600), (1060, 600)], fill=INK, width=18)
for x in range(300, 900, 90): d.line([(x, 600), (x+90, 500)], fill=INK, width=10); d.line([(x, 600), (x+90, 700)], fill=INK, width=10)
done(im, 'feather')
def worm(d, x, y, r):
    for i in range(6):
        cx = x + i*r*1.15; cy = y + (r*.35 if i % 2 else 0)
        for a in range(-160, -10, 30): d.line([(cx, cy), (cx+r*1.45*math.cos(math.radians(a)), cy+r*1.45*math.sin(math.radians(a)))], fill=INK, width=8)
        d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(140, 195, 60, 255), outline=INK, width=10)
    ex = x + 5*r*1.15; d.ellipse([ex-18, y-12, ex+6, y+12], fill=INK); d.ellipse([ex+22, y-12, ex+46, y+12], fill=INK)
im, d = canvas(); worm(d, 330, 620, 80); done(im, 'bug')
im, d = canvas(); d.rounded_rectangle([330, 330, 870, 1080], 90, fill=(185, 225, 235, 235), outline=INK, width=20)
d.rectangle([370, 220, 830, 340], fill=(170, 110, 60, 255), outline=INK, width=18)
worm(d, 410, 950, 55); worm(d, 450, 500, 45)
d.rectangle([390, 620, 810, 800], fill=(255, 245, 215, 255), outline=INK, width=12)
from PIL import ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
d.text((600, 710), 'HIGAD', font=ImageFont.truetype(F, 110), fill=INK, anchor='mm'); done(im, 'jar')
im, d = canvas(); d.line([(600, 450), (600, 1100)], fill=INK, width=100); d.ellipse([430, 130, 770, 480], fill=(170, 175, 190, 255), outline=INK, width=22)
for k in range(490, 760, 60): d.line([(k, 180), (k, 430)], fill=INK, width=10)
done(im, 'mic')
im, d = canvas(); d.ellipse([260, 760, 560, 990], fill=INK); d.line([(540, 870), (540, 240)], fill=INK, width=60); d.polygon([(540, 230), (900, 380), (880, 520), (540, 370)], fill=INK)
a = im.getchannel('A').filter(ImageFilter.MaxFilter(41)); o = Image.new('RGBA', im.size, (255, 225, 90, 255)); o.putalpha(a); o.alpha_composite(im); done(o, 'note')
im, d = canvas()
for i in range(12):
    a = i*math.pi/6; d.line([(600+230*math.cos(a), 600+230*math.sin(a)), (600+480*math.cos(a), 600+480*math.sin(a))], fill=(255, 230, 90, 255), width=45)
done(im, 'burst')
