"""Art for Ang Pustiso ni Lola (PIL only). python3 art.py -> art/
Kanor: kit/walk janitor limbs and head + new camisa, shorts and salakot (normal and inside-out). Lola Santelmo and props: new."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np

H = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(H, '..', '..', 'kit')
ART = os.path.join(H, 'art'); INK = (43, 31, 45, 255); WHITE = (254, 249, 246, 255); SS = 3
for d in ('chars/kanor', 'chars/inside', 'walk/office', 'p'): os.makedirs(f'{ART}/{d}', exist_ok=True)
load = lambda p: Image.open(os.path.join(KIT, p)).convert('RGBA')
S = lambda pts: [(x*SS, y*SS) for x, y in pts]
def canvas(w, h): return Image.new('RGBA', (w*SS, h*SS), (0, 0, 0, 0))
def down(im): return im.resize((im.width//SS, im.height//SS), Image.LANCZOS)
def bez(p, n=60):
    out = []
    for i in range(n+1):
        t = i/n; q = list(p)
        while len(q) > 1: q = [((1-t)*a[0]+t*b[0], (1-t)*a[1]+t*b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out
def line(d, pts, w, c=INK):
    d.line(S(pts), fill=c, width=int(w*SS), joint='curve'); r = w/2
    for x, y in (pts[0], pts[-1]): d.ellipse(S([(x-r, y-r), (x+r, y+r)]), fill=c)
def oval(d, cx, cy, rx, ry, c=INK, o=None, ow=0): d.ellipse(S([(cx-rx, cy-ry), (cx+rx, cy+ry)]), fill=c, outline=o, width=int(ow*SS))
def poly(d, pts, c, ow=9, o=INK):
    d.polygon(S(pts), fill=c)
    if ow: line(d, list(pts)+[pts[0]], ow, o)

# ------------------------------------------------ Kanor
def shirt(inside):
    """two-tone fill of the torso shape, painted details, inked edge"""
    base = load('chars/janitor/body.png'); a = base.getchannel('A')
    x0, y0, x1, y1 = base.getbbox()
    l, r = ((212, 206, 192), (170, 162, 150)) if inside else ((255, 249, 232), (222, 205, 168))
    g = np.zeros((1600, 740, 4), np.uint8)
    u = np.clip((np.arange(740)-x0)/(x1-x0), 0, 1)[None, :, None]
    g[..., :3] = (np.array(l)*(1-u) + np.array(r)*u).astype(np.uint8); g[..., 3] = 255
    im = Image.fromarray(g); d = ImageDraw.Draw(im)
    shorts = (110, 108, 100) if inside else (122, 80, 52)
    d.rectangle([0, 1035, 740, 1600], fill=shorts + (255,)); d.line([(0, 1035), (740, 1035)], fill=INK, width=9)
    cx = 392
    if inside:                                             # seams, stitches, label
        for sx in (x0+52, x1-58, cx):
            for y in range(y0+30, y1-20, 46): d.line([(sx, y), (sx, y+24)], fill=(96, 86, 92, 255), width=8)
        for x in range(x0+30, x1-30, 46): d.line([(x, 1008), (x+24, 1008)], fill=(96, 86, 92, 255), width=8)
        d.polygon([(x1-150, 870), (x1-18, 858), (x1-10, 945), (x1-144, 958)], fill=(255, 255, 255, 255), outline=INK, width=8)
        for k in range(3): d.line([(x1-125, 885+k*20), (x1-45, 879+k*20)], fill=(90, 80, 90, 255), width=6)
    else:
        d.polygon([(cx-105, y0-5), (cx, y0+105), (cx+105, y0-5)], fill=(196, 52, 46, 255), outline=INK, width=9)   # red panyo
        d.line([(cx, y0+105), (cx, 1035)], fill=(150, 130, 100, 255), width=8)
        for y in (840, 915, 990): d.ellipse([cx-15, y-15, cx+15, y+15], fill=(120, 82, 50, 255), outline=INK, width=6)
        for sx in (cx-78, cx+78):
            for y in range(800, 1000, 34): d.line([(sx-9, y), (sx, y+13), (sx+9, y)], fill=(176, 140, 90, 255), width=6)
        d.rectangle([x0+62, 915, x0+150, 995], outline=(150, 130, 100, 255), width=8)
    sh = Image.new('L', (740, 1600), 0); ImageDraw.Draw(sh).ellipse([x0-40, y0-90, x1+40, y0+55], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im = Image.composite(Image.new('RGBA', (740, 1600), (60, 40, 70, 255)), im, sh)
    im.putalpha(a)
    edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(17)))
    return Image.composite(Image.new('RGBA', (740, 1600), INK), im, edge)

def salakot(inside):
    im = canvas(740, 1600); d = ImageDraw.Draw(im)
    dome = bez([(38, 368), (105, 190), (230, 82), (378, 74)], 40) + bez([(378, 74), (540, 84), (660, 170), (736, 325)], 40)
    brim = bez([(736, 325), (560, 368), (240, 392), (38, 368)], 50)
    poly(d, dome + brim, (214, 160, 76, 255), 14)
    for x in (70, 160, 265, 385, 505, 615, 700):
        line(d, bez([(378, 90), ((378+x)/2, 165), (x, 366 - max(0, x-385)*.12)], 30), 6, (150, 104, 46, 255))
    line(d, bez([(52, 362), (240, 378), (560, 355), (724, 320)]), 20, (122, 72, 40, 255))
    oval(d, 378, 76, 30, 22, (122, 72, 40, 255), INK, 8)
    return down(im)

HAT = salakot(False)
TORSO = load('walk/office/janitor_torso.png')

def wear(head, dx=0, dy=0):
    """remove the janitor cap, repaint the forehead, put the salakot on"""
    a = np.array(head); yy, xx = np.mgrid[0:1600, 0:740]
    a[(xx > 598+dx) & (yy < 430+dy), 3] = 0; a[(yy < 300+dy), 3] = 0
    head = Image.fromarray(a); p = canvas(740, 1600); d = ImageDraw.Draw(p)
    d.polygon(S([(141, 398), (146, 270), (590, 270), (596, 398)]), fill=WHITE)
    line(d, [(146, 270), (141, 396)], 22); line(d, [(592, 270), (596, 396)], 16)
    head.alpha_composite(shifted(down(p), dx, dy)); head.alpha_composite(shifted(HAT, dx, dy)); return head

def best_offset(frame, ref, box, rng=36):
    F = np.array(frame.convert('RGBA'), np.int16)[..., :4]; R = np.array(ref, np.int16)
    x0, y0, x1, y1 = box; r = R[y0:y1:4, x0:x1:4]; m = r[..., 3] > 200
    best = None
    for dy in range(-rng, rng+1, 2):
        for dx in range(-rng, rng+1, 2):
            f = F[y0+dy:y1+dy:4, x0+dx:x1+dx:4]
            e = np.abs(f - r)[m].mean()
            if best is None or e < best[0]: best = (e, dx, dy)
    return best[1], best[2]

def shifted(im, dx, dy):
    out = Image.new('RGBA', (740, 1600), (0, 0, 0, 0)); out.paste(im, (dx, dy)); return out

def build_kanor():
    for who, inside in (('kanor', False), ('inside', True)):
        new = shirt(inside)
        new.save(f'{ART}/chars/{who}/body.png')
        for f in ('deadpan', 'blink', 'sus', 'smug', 'shock', 'happy', 'talk'):
            h = wear(load(f'chars/janitor/h_{f}.png')); h.save(f'{ART}/chars/{who}/h_{f}.png')
        walk0 = load('walk/office/janitor_walk0.png')
        for i in range(8):
            fr = load(f'walk/office/janitor_walk{i}.png')
            tx, ty = best_offset(fr, TORSO, (164, 700, 589, 1160))
            t = np.array(shifted(TORSO, tx, ty), np.int16); F = np.array(fr, np.int16)
            same = (np.abs(F - t)[..., :3].max(axis=2) < 46) & (t[..., 3] > 60)
            mask = Image.fromarray((same*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
            blue = (F[..., 2] > F[..., 0] + 30) & (F[..., 2] > 90) & (F[..., 3] > 20) & (np.arange(1600)[:, None] > 640)
            mask = Image.fromarray(np.maximum(np.array(mask), (blue*255).astype(np.uint8))).filter(ImageFilter.MaxFilter(5))
            out = fr.copy(); out.paste(shifted(new, tx, ty), (0, 0), ImageChops.multiply(mask, shifted(new, tx, ty).getchannel('A')))
            hx, hy = best_offset(fr, walk0, (150, 420, 560, 640), 40)
            out = wear(out, hx, hy)
            out.save(f'{ART}/walk/office/{who}_walk{i}.png')

# ------------------------------------------------ Lola Santelmo (frames 900x1100, pivot (450,1050))
def flame(k):
    rnd = random.Random(40+k); ph = k*math.pi/2
    def shape(scale, lift):
        pts = []
        for i in range(120):
            a = i/120*2*math.pi; x, y = math.sin(a), -math.cos(a)
            r = 1.0
            up = max(0, -y)
            r += up**2*.32 + up*.20*max(0, math.sin(a*7 + ph))**2 + .035*math.sin(a*11 - ph*2)
            px = 450 + x*330*r*scale + math.sin(a*3+ph)*14*up
            py = 660 + lift + y*(330 if y > 0 else 440)*r*scale
            pts.append((px, py))
        return pts
    glow = Image.new('RGBA', (900*SS, 1100*SS), (255, 120, 30, 0))
    ga = Image.new('L', (900, 1100), 0); ImageDraw.Draw(ga).polygon([(x, y) for x, y in shape(1.12, 0)], fill=120)
    ga = ga.filter(ImageFilter.GaussianBlur(34))
    im = canvas(900, 1100); d = ImageDraw.Draw(im)
    poly(d, shape(1.0, 0), (238, 90, 34, 255), 14, (120, 34, 20, 255))
    poly(d, shape(.82, 30), (255, 150, 40, 255), 0)
    poly(d, shape(.62, 55), (255, 214, 82, 255), 0)
    for _ in range(5):
        x, y = 450+rnd.uniform(-300, 300), rnd.uniform(70, 330); oval(d, x, y, 11, 17, (255, 160, 50, 255))
    g = Image.new('RGBA', (900, 1100), (255, 130, 40, 0)); g.putalpha(ga); g.alpha_composite(down(im))
    return g

def teeth_row(d, cx, y, w, h, n, gold=None, down_=True):
    tw = w/n
    for i in range(n):
        x = cx - w/2 + i*tw
        d.rounded_rectangle(S([(x+1, y), (x+tw-1, y+h)]), radius=7*SS, fill=(255, 205, 40, 255) if i == gold else (255, 255, 250, 255), outline=INK, width=4*SS)

def lola_face(eyes, mouth, acc):
    im = canvas(900, 1100); d = ImageDraw.Draw(im)
    cx, cy = 450, 690
    oval(d, cx, cy, 214, 204, WHITE, INK, 16)
    for sx in (-120, 120): oval(d, cx+sx, cy+55, 36, 21, (255, 170, 175, 255))
    if eyes == 'scary':
        for s in (-1, 1):
            x = cx+s*82; oval(d, x, cy-35, 56, 56, INK); oval(d, x, cy-35, 40, 40, (255, 242, 120, 255)); oval(d, x, cy-35, 13, 13)
            line(d, [(x-s*62, cy-82), (x+s*50, cy-118)], 17)
    elif eyes in ('plain', 'flat'):
        for s in (-1, 1):
            x = cx+s*78; oval(d, x, cy-32, 19, 28)
            if eyes == 'flat': d.rectangle(S([(x-32, cy-66), (x+32, cy-34)]), fill=WHITE); line(d, [(x-36, cy-34), (x+36, cy-34)], 13)
            else: line(d, [(x-34, cy-84), (x+34, cy-90)], 12)
    elif eyes == 'happy':
        for s in (-1, 1): line(d, bez([(cx+s*78-36, cy-22), (cx+s*78, cy-78), (cx+s*78+36, cy-22)], 20), 17)
    elif eyes == 'shock':
        for s in (-1, 1): x = cx+s*80; oval(d, x, cy-40, 50, 56, (255, 255, 255, 255), INK, 12); oval(d, x, cy-40, 10, 10)
    my = cy+80
    if mouth == 'gummy':                                  # sunken toothless line
        line(d, bez([(cx-74, my+6), (cx-30, my-22), (cx+30, my+30), (cx+74, my-4)], 30), 14)
        for s in (-1, 1): line(d, bez([(cx+s*88, my-18), (cx+s*72, my+4), (cx+s*88, my+22)], 10), 8)
    elif mouth == 'gummy_open':
        oval(d, cx, my+14, 50, 46, (92, 24, 38, 255), INK, 12); oval(d, cx, my+40, 30, 16, (226, 100, 118, 255))
    elif mouth == 'o': oval(d, cx, my+14, 24, 34, (92, 24, 38, 255), INK, 10)
    elif mouth in ('grin', 'talk'):
        h = 92 if mouth == 'talk' else 68
        pts = [(cx-112, my-14), (cx+112, my-14)] + bez([(cx+112, my-14), (cx+90, my+h), (cx-90, my+h), (cx-112, my-14)], 30)
        poly(d, pts, (92, 24, 38, 255), 12)
        teeth_row(d, cx, my-12, 190, 30, 6, gold=3)
        if mouth == 'talk': teeth_row(d, cx, my+h*.75-34, 120, 26, 4)
    elif mouth == 'smile': line(d, bez([(cx-72, my), (cx, my+52), (cx+72, my)], 24), 15)
    if acc:                                               # lola bun, hair and glasses
        hair = (232, 230, 240, 255)
        oval(d, cx+8, cy-285, 92, 76, hair, INK, 14)
        line(d, [(cx-70, cy-330), (cx+95, cy-250)], 15, (170, 110, 60, 255))
        for x, y, r in ((-175, -118, 62), (-105, -175, 74), (-5, -198, 80), (100, -178, 74), (175, -118, 62)): oval(d, cx+x, cy+y, r, r*.82, hair, INK, 12)
        for x, y, r in ((-175, -112, 50), (-105, -165, 62), (-5, -186, 68), (100, -168, 62), (175, -112, 50)): oval(d, cx+x, cy+y, r, r*.75, hair)
        for s in (-1, 1):
            x = cx+s*82; d.ellipse(S([(x-64, cy-98), (x+64, cy+28)]), outline=(150, 96, 40, 255), width=13*SS)
        line(d, [(cx-20, cy-48), (cx+20, cy-48)], 11, (150, 96, 40, 255))
    return down(im)

def lola_arms(kind):
    im = Image.new('RGBA', (1300*SS, 1100*SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); o = 200
    L, R = (250+o, 800), (650+o, 800)
    P = {'hang':  ([L, (140+o, 850), (110+o, 950), (150+o, 1010)], [R, (760+o, 850), (790+o, 950), (750+o, 1010)]),
         'up':    ([L, (80+o, 800), (20+o, 620), (40+o, 500)], [R, (820+o, 800), (880+o, 620), (860+o, 500)]),
         'point': ([L, (80+o, 830), (0+o, 880), (-110+o, 900)], [R, (760+o, 850), (790+o, 950), (750+o, 1010)]),
         'gossip':([L, (100+o, 920), (200+o, 960), (330+o, 900)], [R, (840+o, 760), (880+o, 620), (740+o, 640)])}
    for p in P[kind]:
        pts = bez(p, 40); line(d, pts, 40); oval(d, pts[-1][0], pts[-1][1], 36, 36)
    return down(im)

# ------------------------------------------------ props
def save(name, im): im.save(f'{ART}/p/{name}.png')

def props():
    im = canvas(200, 240); d = ImageDraw.Draw(im)
    poly(d, bez([(40, 70), (60, 10), (100, 60), (100, 60)], 20)+bez([(100, 60), (140, 10), (170, 40), (160, 100)], 20)+bez([(160, 100), (150, 160), (140, 230), (120, 215)], 20)
         + bez([(120, 215), (100, 130), (95, 140), (80, 220)], 20)+bez([(80, 220), (50, 230), (30, 130), (40, 70)], 20), (255, 200, 40, 255), 10)
    line(d, [(62, 72), (70, 110)], 13, (255, 244, 170, 255)); save('tooth', down(im))
    im = canvas(640, 440); d = ImageDraw.Draw(im); pink = (232, 112, 132, 255)
    for top in (True, False):
        yb = 120 if top else 320; s = -1 if top else 1
        pts = bez([(50, yb), (90, yb+s*130), (550, yb+s*130), (590, yb)], 40) + bez([(590, yb), (480, yb+s*25), (160, yb+s*25), (50, yb)], 40)
        poly(d, pts, pink, 14)
        for i in range(9):
            x = 92+i*52; bulge = math.sin(math.pi*(i+.5)/9)*14
            y0, y1 = (yb-s*0-14-bulge*.3, yb+58+bulge*.4) if top else (yb-58-bulge*.4, yb+14+bulge*.3)
            d.rounded_rectangle(S([(x, y0), (x+50, y1)]), radius=17*SS, fill=(255, 196, 30, 255) if (i == 5 and top) else (255, 253, 244, 255), outline=INK, width=8*SS)
    save('pustiso', down(im))
    im = canvas(420, 440); d = ImageDraw.Draw(im); straw = (196, 146, 74, 255)
    line(d, bez([(110, 170), (130, -10), (290, -10), (310, 170)], 40), 30); line(d, bez([(110, 170), (130, -10), (290, -10), (310, 170)], 40), 14, straw)
    body = [(45, 150), (375, 150), (345, 420), (75, 420)]; poly(d, body, straw, 14)
    for y in range(190, 410, 45): line(d, [(58+(y-150)*.11, y), (362-(y-150)*.11, y)], 7, (140, 96, 44, 255))
    for k, x in enumerate(range(85, 370, 48)): line(d, [(x, 160), (x-(x-210)*.14, 410)], 7, (228, 184, 106, 255) if k % 2 else (140, 96, 44, 255))
    line(d, [(45, 152), (375, 152)], 30, (122, 72, 40, 255)); save('bayong', down(im))
    im = canvas(200, 200); d = ImageDraw.Draw(im)
    poly(d, [(100, 4), (118, 80), (196, 100), (118, 120), (100, 196), (82, 120), (4, 100), (82, 80)], (255, 250, 190, 255), 6, (240, 180, 30, 255)); save('glint', down(im))
    im = canvas(60, 60); d = ImageDraw.Draw(im); poly(d, [(30, 4), (56, 30), (30, 56), (4, 30)], (255, 255, 255, 255), 6); save('salt', down(im))
    im = canvas(900, 900); d = ImageDraw.Draw(im)
    for i in range(16):
        a = i/16*2*math.pi; d.polygon(S([(450, 450), (450+470*math.cos(a-.09), 450+470*math.sin(a-.09)), (450+470*math.cos(a+.09), 450+470*math.sin(a+.09))]), fill=(255, 232, 120, 170))
    ray = down(im); m = Image.new('L', (900, 900), 0); ImageDraw.Draw(m).ellipse([60, 60, 840, 840], fill=255); m = m.filter(ImageFilter.GaussianBlur(45))
    ray.putalpha(ImageChops.multiply(ray.getchannel('A'), m)); save('rays', ray)
    im = canvas(400, 400); d = ImageDraw.Draw(im)
    for x, y, r in ((200, 200, 120), (110, 230, 85), (290, 235, 90), (170, 120, 80), (260, 140, 75)): oval(d, x, y, r, r, (255, 196, 110, 255))
    for x, y, r in ((200, 210, 95), (135, 235, 55), (265, 230, 60), (200, 140, 55)): oval(d, x, y, r, r, (255, 240, 200, 255))
    save('poof', down(im))
    font = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', n*SS)
    def bubble(name, text, size=110, w=520, h=300):
        im = canvas(w, h); d = ImageDraw.Draw(im)
        d.ellipse(S([(10, 10), (w-10, h-70)]), fill=(255, 255, 255, 255), outline=INK, width=12*SS)
        d.polygon(S([(w*.34, h-86), (w*.26, h-8), (w*.50, h-78)]), fill=(255, 255, 255, 255))
        line(d, [(w*.34, h-80), (w*.26, h-10), (w*.50, h-72)], 11)
        d.text((w/2*SS, (h-60)/2*SS), text, font=font(size), fill=INK, anchor='mm'); save(name, down(im))
    bubble('hmf', 'Hmf!'); bubble('hmmf', 'Hmmf-hmf!', 72); bubble('hmfq', 'Hmf?'); bubble('hmfd', 'Hmf.')
    bubble('psst', 'Psst...'); bubble('alam', 'Alam mo ba?', 62); bubble('talaga', 'Tapos...', 92); bubble('grabe', 'Grabe!', 100); bubble('eto', 'Eto pa!', 96)
    im = canvas(1000, 300); d = ImageDraw.Draw(im)
    d.text((500*SS, 150*SS), 'JACKPOT!', font=font(160), fill=(255, 206, 40, 255), anchor='mm', stroke_width=16*SS, stroke_fill=INK); save('jackpot', down(im))
    im = canvas(160, 160); d = ImageDraw.Draw(im)
    d.text((80*SS, 80*SS), 'Z', font=font(110), fill=(255, 255, 255, 255), anchor='mm', stroke_width=9*SS, stroke_fill=INK); save('z', down(im))
    for name, hr, label in (('clock1', 1, '1:00 AM'), ('clock3', 3, '3:00 AM')):
        im = canvas(400, 480); d = ImageDraw.Draw(im)
        oval(d, 200, 200, 180, 180, (255, 252, 240, 255), INK, 18)
        for i in range(12):
            a = i/12*2*math.pi; line(d, [(200+140*math.sin(a), 200-140*math.cos(a)), (200+158*math.sin(a), 200-158*math.cos(a))], 10)
        line(d, [(200, 200), (200, 70)], 14); a = hr/12*2*math.pi; line(d, [(200, 200), (200+90*math.sin(a), 200-90*math.cos(a))], 22); oval(d, 200, 200, 18, 18)
        d.rounded_rectangle(S([(50, 392), (350, 470)]), radius=26*SS, fill=(196, 52, 46, 255), outline=INK, width=10*SS)
        d.text((200*SS, 431*SS), label, font=font(52), fill=(255, 255, 255, 255), anchor='mm'); save(name, down(im))
    im = canvas(500, 180); d = ImageDraw.Draw(im); rnd = random.Random(3)
    for i in range(44):
        x = 20+i*10.5; line(d, [(x, 176), (x+rnd.uniform(-35, 35), rnd.uniform(40, 130))], 13, (44, 96, 62, 255) if i % 2 else (66, 128, 72, 255))
    save('grass', down(im))

if __name__ == '__main__':
    build_kanor()
    for k in range(4): flame(k).save(f'{ART}/p/flame{k}.png')
    for n, (e, m, a) in {'scary': ('scary', 'gummy', False), 'scary_t': ('scary', 'gummy_open', False), 'plain': ('plain', 'gummy', False),
                         'plain_t': ('plain', 'gummy_open', False), 'happy': ('happy', 'grin', True), 'talk': ('happy', 'talk', True),
                         'shock': ('shock', 'o', True), 'flat': ('flat', 'gummy', True), 'flat_t': ('flat', 'gummy_open', True)}.items():
        lola_face(e, m, a).save(f'{ART}/p/face_{n}.png')
    for k in ('hang', 'up', 'point', 'gossip'): lola_arms(k).save(f'{ART}/p/arms_{k}.png')
    props(); print('art ok')
