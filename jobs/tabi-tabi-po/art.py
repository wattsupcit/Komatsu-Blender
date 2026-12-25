"""Draw Tabi-Tabi Po art (PIL only). python3 art.py -> art/*.png
Stickman layers from kit/walk + new clothes, hats, faces. Character frames are 1140x1600, pivot (570,1563)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
OUT = os.path.join(HERE, 'art'); os.makedirs(OUT, exist_ok=True)
INK = (43, 31, 45, 255); WHITE = (254, 249, 246, 255); SS = 3
W, H, OFF = 1140, 1600, 200

def load(p): return Image.open(os.path.join(ROOT, 'kit', p)).convert('RGBA')
def canvas(w=W, h=H): return Image.new('RGBA', (w*SS, h*SS), (0, 0, 0, 0))
def down(im): return im.resize((im.width//SS, im.height//SS), Image.LANCZOS)
S = lambda pts: [(x*SS, y*SS) for x, y in pts]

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
def oval(d, cx, cy, rx, ry, c=INK, o=None, ow=0):
    d.ellipse(S([(cx-rx, cy-ry), (cx+rx, cy+ry)]), fill=c, outline=o, width=int(ow*SS))
def poly(d, pts, c, ow=9, o=INK):
    d.polygon(S(pts), fill=c)
    if ow: line(d, list(pts)+[pts[0]], ow, o)

# ---------------- arms (coordinates in the 740-wide character frame)
LS, RS = (246, 728), (548, 716)
def arm_path(kind):
    """left, right control points, shoulder to hand"""
    hang_l = [LS, (160, 790), (112, 880), (108, 960), (130, 1070)]
    hang_r = [RS, (615, 790), (660, 900), (645, 1010), (610, 1085)]
    P = {'hang': (hang_l, hang_r),
         'up':    ([LS, (130, 740), (40, 640), (20, 520)], [RS, (660, 730), (750, 630), (770, 500)]),
         'hip':   ([LS, (60, 800), (30, 930), (190, 1010)], [RS, (730, 790), (750, 920), (585, 1000)]),
         'cheek': ([LS, (40, 800), (60, 640), (135, 560)], [RS, (750, 780), (720, 630), (630, 545)]),
         'point': ([LS, (130, 700), (30, 650), (-110, 640)], hang_r),
         'pointR':(hang_l, [RS, (660, 690), (770, 640), (900, 630)]),
         'selfie':(hang_l, [RS, (650, 730), (730, 660), (770, 560)]),
         'selfiepeace': ([LS, (110, 780), (50, 700), (70, 600)], [RS, (650, 730), (730, 660), (770, 560)]),
         'hold':  ([LS, (120, 860), (150, 1000), (250, 960)], [RS, (660, 850), (650, 990), (540, 950)]),
         'show':  (hang_l, [RS, (680, 760), (720, 870), (700, 790)]),
         'sigh':  ([LS, (190, 820), (180, 940), (185, 1100)], [RS, (600, 820), (610, 940), (605, 1100)])}
    return P[kind]

def arms(kind):
    im = canvas(); d = ImageDraw.Draw(im)
    for p in arm_path(kind):
        q = [(x+OFF, y) for x, y in p]; line(d, bez(q), 36); oval(d, q[-1][0], q[-1][1], 30, 30)
    oval(d, LS[0]+OFF+4, LS[1]+16, 34, 46)
    return down(im)

# ---------------- legs
def legs(kind, i=0):
    if kind in ('stand', 'walk'):
        a = load(f'walk/random/legs_w{i}.png'); im = Image.new('RGBA', (W, H)); im.alpha_composite(a, (OFF, 0)); return im
    im = canvas(); d = ImageDraw.Draw(im)
    if kind == 'kick':   # standing on the left leg, right leg kicks out to the right
        line(d, bez([(300+OFF, 1130), (275+OFF, 1350), (262+OFF, 1575)]), 28); line(d, [(262+OFF, 1575), (222+OFF, 1580)], 28)
        line(d, bez([(430+OFF, 1130), (580+OFF, 1260), (780+OFF, 1330)]), 28); line(d, [(780+OFF, 1330), (800+OFF, 1282)], 28)
    if kind == 'swollen':   # left leg normal, right leg short: the giant foot is its own prop
        line(d, bez([(300+OFF, 1130), (275+OFF, 1350), (262+OFF, 1575)]), 28); line(d, [(262+OFF, 1575), (222+OFF, 1580)], 28)
        line(d, bez([(430+OFF, 1130), (470+OFF, 1240), (505+OFF, 1340)]), 28)
    return down(im)

# ---------------- torso
def torso(c0, c1, paint):
    base = load('walk/office/intern_torso.png'); a = base.getchannel('A').point(lambda v: 255 if v > 128 else 0)
    w, h = base.size; g = Image.new('RGBA', (w, h))
    gd = ImageDraw.Draw(g)
    for x in range(160, 600):
        t = (x-164)/425; t = max(0, min(1, t))
        gd.line([(x, 0), (x, h)], fill=tuple(int(c0[k]*(1-t)+c1[k]*t) for k in range(3))+(255,))
    hi = canvas(w, h); paint(ImageDraw.Draw(hi)); g.alpha_composite(down(hi))
    g.putalpha(a)
    edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(17)))
    g.paste(Image.new('RGBA', (w, h), INK), (0, 0), edge); g.putalpha(a)
    out = Image.new('RGBA', (W, H)); out.alpha_composite(g, (OFF, 0)); return out

def jepoy_shirt(d):
    r = random.Random(3)
    for x, y in ((220, 760), (330, 720), (470, 790), (260, 920), (400, 880), (530, 930), (220, 1060), (350, 1030), (470, 1090), (540, 750)):
        for k in range(5):
            a = k*2*math.pi/5 + x
            oval(d, x+24*math.cos(a), y+24*math.sin(a), 17, 17, (255, 244, 214, 255))
        oval(d, x, y, 13, 13, (255, 190, 40, 255))
    poly(d, [(300, 660), (376, 790), (452, 660)], (255, 236, 205, 255), 8)
    line(d, [(376, 790), (376, 1160)], 7)
    d.rectangle(S([(160, 1105), (600, 1170)]), fill=(52, 66, 96, 255)); line(d, [(160, 1105), (600, 1105)], 8)

def nuno_robe(d):
    poly(d, [(290, 660), (380, 860), (470, 660)], (222, 196, 140, 255), 8)
    for y in range(900, 1100, 66): oval(d, 378, y, 11, 11, (235, 205, 120, 255), INK, 4)
    d.rectangle(S([(150, 1060), (610, 1120)]), fill=(150, 60, 50, 255)); line(d, [(150, 1060), (610, 1060)], 7); line(d, [(150, 1120), (610, 1120)], 7)
    for x, y in ((230, 900), (500, 960), (250, 1000)):
        oval(d, x, y, 22, 12, (120, 175, 80, 255), INK, 4)

# ---------------- heads
def blank_head():
    h = load('chars/intern/h_deadpan.png'); px = h.load()
    def erase(x0, x1, y0, y1, col):
        for y in range(y0, y1):
            c = px[col, y]
            for x in range(x0, x1): px[x, y] = c
    erase(232, 482, 336, 377, 360); erase(225, 500, 392, 490, 360); erase(272, 466, 498, 556, 270)
    return h

def eyes_dot(d, look=0, r=13, ring=42, lid=0):
    for x, y in ((295, 438), (428, 434)):
        oval(d, x, y, ring, ring+4, WHITE, INK, 11); oval(d, x+look, y+2, r, r)

def face(name, d):
    E = ((295, 432), (428, 426))
    def brows(dy_in=0, dy_out=0, y=358):
        line(d, bez([(252, y+dy_out), (292, y-14+(dy_in+dy_out)/2), (338, y+dy_in)]), 17)
        line(d, bez([(384, y-4+dy_in), (428, y-18+(dy_in+dy_out)/2), (470, y-4+dy_out)]), 17)
    def lids(tilt=0):
        for k, (x, y) in enumerate(E):
            s = 1 if k == 0 else -1
            oval(d, x, y+22, 21, 36); line(d, [(x-48, y-tilt*s), (x+48, y+tilt*s)], 18)
    if name == 'deadpan': brows(); lids(); line(d, bez([(294, 527), (366, 512), (440, 523)]), 20)
    elif name == 'blink':
        brows(); [line(d, bez([(x-42, y+8), (x, y+26), (x+42, y+8)]), 16) for x, y in E]; line(d, bez([(294, 527), (366, 515), (440, 523)]), 18)
    elif name in ('happy', 'happytalk'):
        brows(y=350); [line(d, bez([(x-42, y+22), (x, y-30), (x+42, y+22)]), 18) for x, y in E]
        o = 60 if name == 'happy' else 34
        pts = [(292, 505), (446, 500)] + bez([(446, 500), (424, 505+o*1.3), (316, 505+o*1.3), (292, 505)])
        d.polygon(S(pts), fill=INK); oval(d, 370, 505+o*.72, 34, o*.18, (224, 92, 100, 255))
    elif name in ('shock', 'shocktalk'):
        brows(y=346); eyes_dot(d, r=10, ring=44)
        if name == 'shock': oval(d, 368, 537, 34, 45)
        else: oval(d, 368, 535, 45, 28)
    elif name in ('angry', 'angrytalk'):
        brows(dy_in=40, dy_out=-12); eyes_dot(d, r=12, ring=34)
        if name == 'angrytalk':
            poly(d, [(300, 500), (436, 494), (452, 566), (290, 570)], INK, 12); d.rectangle(S([(308, 505), (428, 520)]), fill=WHITE)
        else: line(d, bez([(300, 548), (368, 494), (436, 544)]), 20)
    elif name in ('smug', 'smugtalk'):
        brows(dy_out=-8, y=352); lids(-6); line(d, bez([(300, 520), (380, 556), (452, 498)]), 20)
        if name == 'smugtalk': d.polygon(S(bez([(304, 522), (380, 556), (448, 502)])+bez([(448, 502), (400, 600), (304, 522)])), fill=INK)
    elif name in ('sad', 'sadtalk'):
        brows(dy_in=-22, dy_out=14); eyes_dot(d, r=17, ring=38)
        if name == 'sadtalk': oval(d, 368, 538, 36, 24)
        else: line(d, bez([(306, 545), (368, 502), (430, 542)]), 19)
    elif name == 'talk': brows(); lids(); oval(d, 368, 528, 40, 30)

def freckles(d):
    for x, y in ((217, 523), (232, 502), (256, 517), (478, 513), (492, 492), (517, 506)): oval(d, x, y, 6, 6, (210, 143, 106, 255))

def cap(d):   # Jepoy's backwards cap
    poly(d, [(112, 350)] + bez([(112, 350), (130, 120), (600, 110), (622, 340)]) + bez([(622, 340), (370, 285), (112, 350)]), (222, 60, 62, 255), 17)
    line(d, bez([(195, 250), (270, 190), (380, 180)]), 9, (255, 140, 130, 255))
    d.pieslice(S([(320, 262), (420, 362)]), 180, 360, fill=(45, 45, 60, 255)); line(d, bez([(320, 312), (370, 302), (420, 312)]), 12)
    poly(d, [(590, 278), (690, 300), (700, 338), (612, 348)], (170, 40, 48, 255), 14)

def nuno_head(d):
    for x, sx in ((128, -1), (610, 1)):   # white side hair
        for k in range(3): oval(d, x+sx*(k % 2)*10, 372+k*55, 40, 36, (242, 240, 248, 255), INK, 9)
    # salakot
    poly(d, [(40, 362)] + bez([(40, 362), (200, 270), (300, 130), (368, 92)]) + bez([(368, 92), (440, 130), (540, 270), (700, 350)]) + bez([(700, 350), (370, 300), (40, 362)]), (214, 164, 82, 255), 17)
    for x in (170, 270, 368, 468, 570): line(d, [(368, 105), (x, 320)], 6, (150, 105, 50, 255))
    oval(d, 368, 90, 24, 20, (150, 105, 50, 255), INK, 9)
    # reading glasses, low on the nose
    for cx in (295, 428): d.ellipse(S([(cx-56, 394), (cx+56, 488)]), outline=(120, 80, 40, 255), width=10*SS)
    line(d, bez([(350, 432), (362, 418), (374, 430)]), 9, (120, 80, 40, 255))

def beard(d, mouth_open):
    pts = bez([(180, 520), (170, 660), (260, 700), (300, 840)]) + bez([(300, 840), (340, 790), (360, 800), (380, 880)]) + bez([(380, 880), (410, 790), (440, 800), (470, 840)]) + bez([(470, 840), (490, 700), (580, 650), (560, 515)]) + bez([(560, 515), (470, 600), (280, 600), (180, 520)])
    poly(d, pts, (245, 243, 250, 255), 14)
    for x in (300, 380, 450): line(d, bez([(x, 640), (x-14, 700), (x, 760)]), 7, (190, 186, 205, 255))
    if mouth_open: oval(d, 370, 572, 34, 24)
    for s in (-1, 1): poly(d, [(370, 522)] + bez([(370, 522), (370+s*60, 505), (370+s*110, 540), (370+s*135, 585)]) + bez([(370+s*135, 585), (370+s*70, 575), (370, 548)]), (252, 250, 255, 255), 9)

def head(who, name):
    h = blank_head(); ov = canvas(740, H); d = ImageDraw.Draw(ov)
    fname = name
    face(fname, d)
    if who == 'jepoy': freckles(d); cap(d)
    else:
        px = h.load()
        for x0, x1 in ((205, 266), (466, 530)):   # no freckles on Lolo
            for y in range(490, 534):
                for x in range(x0, x1): px[x, y] = px[270, y]
        nuno_head(d)
        beard(d, name in ('talk', 'angrytalk', 'smugtalk', 'happytalk', 'sadtalk', 'shock', 'happy'))
    h.alpha_composite(down(ov))
    out = Image.new('RGBA', (W, H)); out.alpha_composite(h, (OFF, 0)); return out

# ---------------- props
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(d, xy, s, size, fill=INK, anchor='mm'):
    f = ImageFont.truetype(FONT, size*SS); d.text((xy[0]*SS, xy[1]*SS), s, font=f, fill=fill, anchor=anchor)

def receipt(n):
    im = canvas(900, 1150); d = ImageDraw.Draw(im)
    pts = [(30, 30), (870, 30), (870, 1090)] + [(870-k*60, 1090+(45 if k % 2 else 0)) for k in range(1, 15)] + [(30, 1090)]
    poly(d, pts, (255, 250, 232, 255), 12)
    text(d, (450, 110), 'RESIBO NI LOLO NUNO', 54); text(d, (450, 180), 'Punso Damages', 36, (130, 100, 90, 255))
    line(d, [(80, 235), (820, 235)], 7)
    items = [('BUBONG', '₱5,000'), ('PINTO', '₱3,000'), ('EMOTIONAL\nDAMAGE', '₱50,000')]
    ys = [320, 450, 620]
    for k in range(min(n, 3)):
        a, b = items[k]
        for j, s in enumerate(a.split('\n')): text(d, (80, ys[k]+j*70), s, 56, anchor='lm')
        text(d, (820, ys[k]+(70 if k == 2 else 0)), b, 64, (190, 40, 40, 255), 'rm')
    if n >= 4:
        line(d, [(80, 800), (820, 800)], 9); text(d, (80, 890), 'TOTAL', 70, anchor='lm'); text(d, (820, 890), '₱58,000', 84, (200, 30, 30, 255), 'rm')
        text(d, (450, 1000), 'walang tawad!', 46, (130, 100, 90, 255))
    return down(im)

def paper():
    im = canvas(220, 300); d = ImageDraw.Draw(im)
    poly(d, [(14, 14), (206, 14), (206, 270), (174, 290), (142, 270), (110, 290), (78, 270), (46, 290), (14, 270)], (255, 250, 232, 255), 10)
    for y in (60, 105, 150, 195): line(d, [(45, y), (175, y)], 12, (120, 105, 120, 255))
    return down(im)

def phone():
    im = canvas(300, 620); d = ImageDraw.Draw(im)
    line(d, [(60, 590), (150, 250)], 20, (150, 155, 170, 255)); line(d, [(60, 590), (84, 500)], 34)
    d.rounded_rectangle(S([(95, 30), (235, 290)]), radius=26*SS, fill=(40, 40, 55, 255), outline=INK, width=10*SS)
    d.rounded_rectangle(S([(108, 52), (222, 265)]), radius=12*SS, fill=(150, 215, 245, 255))
    oval(d, 130, 74, 11, 11, (230, 40, 50, 255)); text(d, (178, 74), 'LIVE', 26, WHITE)
    return down(im)

def sign():
    im = canvas(520, 640); d = ImageDraw.Draw(im)
    line(d, [(260, 500), (260, 620)], 34, (150, 100, 55, 255))
    d.rounded_rectangle(S([(20, 20), (500, 510)]), radius=34*SS, fill=(255, 255, 255, 255), outline=INK, width=13*SS)
    text(d, (260, 85), 'GCASH DITO', 56, (20, 80, 200, 255))
    r = random.Random(7)   # decorative squares, not a real QR code
    for i in range(11):
        for j in range(11):
            if r.random() < .5: d.rectangle(S([(95+i*30, 140+j*30), (123+i*30, 168+j*30)]), fill=INK)
    return down(im)

def langka():
    im = canvas(640, 480); d = ImageDraw.Draw(im)
    def body(cx, cy, rx, ry):
        oval(d, cx, cy, rx, ry, (170, 190, 60, 255), INK, 13)
        r = random.Random(5)
        for i in range(-9, 10):
            for j in range(-7, 8):
                x = cx + i*40 + (j % 2)*20; y = cy + j*34
                if ((x-cx)/(rx-30))**2 + ((y-cy)/(ry-28))**2 < 1:
                    d.polygon(S([(x-13, y+8), (x, y-13), (x+13, y+8)]), fill=(120, 142, 38, 255))
    body(320, 250, 290, 200); line(d, [(40, 240), (6, 200)], 30, (110, 80, 45, 255))
    return down(im)

def foot():   # Jepoy's swollen foot: huge, red, throbbing
    im = canvas(640, 480); d = ImageDraw.Draw(im)
    pts = bez([(70, 40), (140, 30), (150, 150), (230, 170)]) + bez([(230, 170), (420, 150), (640, 230), (610, 350)]) + bez([(610, 350), (590, 470), (200, 470), (90, 440)]) + bez([(90, 440), (10, 400), (40, 180), (70, 40)])
    poly(d, pts, (255, 150, 140, 255), 18)
    for k, (x, y) in enumerate(((590, 262), (560, 222), (515, 196))):
        oval(d, x, y, 42-k*3, 40-k*3, (255, 160, 150, 255), INK, 10); oval(d, x+8, y-6, 17, 14, (255, 220, 215, 255))
    line(d, bez([(150, 300), (240, 250), (340, 270)]), 12, (255, 200, 190, 255))
    for a, b in (((250, 330), (300, 380)), ((300, 330), (250, 380))): line(d, [a, b], 18, (255, 245, 220, 255))
    return down(im)

def puff():
    im = canvas(600, 600); d = ImageDraw.Draw(im)
    circles = [(300, 300, 150)] + [(300+170*math.cos(a), 300+150*math.sin(a), 90) for a in [k*math.pi/4 for k in range(8)]]
    for x, y, r in circles: oval(d, x, y, r+14, r+14)
    for x, y, r in circles: oval(d, x, y, r, r, (236, 232, 244, 255))
    return down(im)

def bang(t, c, size=150, w=900):
    im = canvas(w, 320); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size*SS)
    d.text((w*SS//2, 160*SS), t, font=f, fill=c, anchor='mm', stroke_width=14*SS, stroke_fill=INK)
    return down(im)

FACES = {'jepoy': ['deadpan', 'blink', 'talk', 'happy', 'happytalk', 'shock', 'shocktalk', 'smug', 'smugtalk', 'sad', 'sadtalk'],
         'nuno': ['deadpan', 'blink', 'talk', 'angry', 'angrytalk', 'smug', 'smugtalk', 'happy', 'happytalk']}
ARMS = ['hang', 'up', 'hip', 'cheek', 'point', 'pointR', 'selfie', 'selfiepeace', 'hold', 'show', 'sigh']

if __name__ == '__main__':
    torsos = {'jepoy': torso((70, 214, 200), (20, 140, 150), jepoy_shirt), 'nuno': torso((140, 178, 96), (82, 112, 60), nuno_robe)}
    for who in FACES:
        torsos[who].save(f'{OUT}/{who}_torso.png')
        for n in FACES[who]: head(who, n).save(f'{OUT}/{who}_head_{n}.png')
    for a in ARMS: arms(a).save(f'{OUT}/arms_{a}.png')
    legs('stand').save(f'{OUT}/legs_stand.png'); legs('kick').save(f'{OUT}/legs_kick.png'); legs('swollen').save(f'{OUT}/legs_swollen.png')
    for i in range(8):
        legs('walk', i).save(f'{OUT}/legs_w{i}.png')
        a = Image.new('RGBA', (W, H)); a.alpha_composite(load(f'walk/random/arms_w{i}.png'), (OFF, 0)); a.save(f'{OUT}/arms_w{i}.png')
    for n in range(5): receipt(n).save(f'{OUT}/receipt{n}.png')
    for k, v in dict(paper=paper(), phone=phone(), sign=sign(), langka=langka(), foot=foot(), puff=puff(),
                     hoy=bang('HOY!', (255, 210, 40, 255), 210), sipa=bang('BLAG!', (255, 120, 60, 255)),
                     lang=bang('?!', (255, 255, 255, 255), 200, 400)).items():
        v.save(f'{OUT}/{k}.png')
    print('art done')
