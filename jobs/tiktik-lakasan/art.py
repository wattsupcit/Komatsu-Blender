"""Draws the cutout art (SVG -> PNG). Run locally: python art.py  (needs cairosvg). Renders only need art/*.png."""
import os, cairosvg
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
INK = '#23140f'

def save(name, body, w, h):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    cairosvg.svg2png(bytestring=s.encode(), write_to=f'{ART}/{name}.png')

def path(d, fill='none', sw=10, stroke=INK): return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def ell(cx, cy, rx, ry, fill, sw=10, stroke=INK): return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def limb(d, w, col): return path(d, sw=w+20) + path(d, sw=w, stroke=col)

def eyes(cx, cy, dx, kind, r=48, iris=INK, white='#ffffff'):
    o = ''
    for s in (-1, 1):
        x = cx + s*dx
        if kind == 'open':   o += ell(x, cy, r, r*1.15, white, 8) + ell(x, cy+6, r*.45, r*.5, iris, 0) + ell(x-10, cy-8, 9, 9, '#fff', 0)
        elif kind == 'wide': o += ell(x, cy, r*1.2, r*1.35, white, 9) + ell(x, cy, r*.2, r*.22, iris, 0)
        elif kind == 'closed': o += path(f'M{x-r},{cy} Q{x},{cy+30} {x+r},{cy}', sw=12)
        elif kind == 'happy':  o += path(f'M{x-r},{cy+12} Q{x},{cy-38} {x+r},{cy+12}', sw=13)
        elif kind == 'half':   o += ell(x, cy, r, r*1.15, white, 8) + ell(x, cy+12, r*.42, r*.42, iris, 0) + path(f'M{x-r-2},{cy-8} Q{x},{cy-r*1.5} {x+r+2},{cy-8} Z', '#8a7a8c', 8)
        elif kind == 'squeeze': o += path(f'M{x-s*30},{cy-28} L{x+s*26},{cy} L{x-s*30},{cy+28}', sw=13)
    return o

def brows(cx, cy, dx, kind, col=INK):
    o = ''
    for s in (-1, 1):
        x = cx + s*dx
        a, b = {'flat': (0, 0), 'worry': (-24, 14), 'angry': (22, -18), 'up': (-16, -16), 'smug': (-20*s, 4*s)}[kind]
        inner, outer = x - s*40, x + s*40
        o += path(f'M{inner},{cy+a} L{outer},{cy+b}', sw=18, stroke=col)
    return o

def mouth(cx, cy, kind, fangs=False):
    if kind == 'smile': o = path(f'M{cx-55},{cy} Q{cx},{cy+50} {cx+55},{cy}', sw=12)
    elif kind == 'smirk': o = path(f'M{cx-45},{cy+18} Q{cx+20},{cy+34} {cx+62},{cy-12}', sw=12)
    elif kind == 'flat': o = path(f'M{cx-35},{cy+10} L{cx+35},{cy+10}', sw=12)
    elif kind == 'wavy': o = path(f'M{cx-60},{cy+16} q20,-24 40,0 t40,0 t40,0', sw=11)
    elif kind == 'talk': o = path(f'M{cx-46},{cy-4} Q{cx},{cy-18} {cx+46},{cy-4} Q{cx+30},{cy+60} {cx},{cy+62} Q{cx-30},{cy+60} {cx-46},{cy-4}Z', '#6d1f27', 9) + ell(cx, cy+44, 24, 13, '#e8697a', 0)
    elif kind == 'shout': o = path(f'M{cx-70},{cy-12} Q{cx},{cy-36} {cx+70},{cy-12} Q{cx+62},{cy+100} {cx},{cy+104} Q{cx-62},{cy+100} {cx-70},{cy-12}Z', '#6d1f27', 10) + ell(cx, cy+70, 40, 22, '#e8697a', 0) + path(f'M{cx-52},{cy-18} L{cx+52},{cy-18}', sw=16, stroke='#fff')
    elif kind == 'o': o = ell(cx, cy+18, 28, 34, '#6d1f27', 9)
    else: o = ''
    if fangs:
        o += ''.join(path(f'M{cx+x-13},{cy-2} L{cx+x},{cy+34} L{cx+x+13},{cy-2}Z', '#fff', 7) for x in (-32, 32))
    return o

# ---------------- Jun-jun ----------------
SK, HAIR = '#d9955f', '#231a22'
def junjun(name, eye='open', mo='smile', br='flat', arms='hold', legs='stand', sweat=False):
    b = ''
    hip = 1010
    if legs == 'stand': L = (f'M350,{hip} L335,1315', f'M450,{hip} L465,1315'); feet = ((322, 1330, 0), (480, 1330, 0))
    elif legs == 'run0': L = (f'M350,{hip} L250,1140 L150,1230', f'M450,{hip} L560,1150 L540,1310'); feet = ((132, 1232, 35), (560, 1325, 0))
    else: L = (f'M350,{hip} L400,1170 L350,1312', f'M450,{hip} L580,1120 L660,1215'); feet = ((340, 1327, 0), (678, 1222, -35))
    for d in L: b += limb(d, 62, SK)
    for x, y, r in feet:
        b += f'<g transform="rotate({r} {x} {y})">' + ell(x, y+8, 70, 27, '#c8322f') + path(f'M{x-28},{y-10} L{x},{y+10} L{x+28},{y-10}', sw=9, stroke='#7d1a18') + '</g>'
    stick = ''
    if arms in ('hold', 'hipbroom'):
        stick = ''.join(path(f'M640,780 L{x},{y}', sw=9, stroke='#9a7436') for x, y in ((578,330),(606,300),(636,285),(668,300),(698,335),(625,310),(652,305))) \
              + path('M640,720 L655,1340', sw=34) + path('M640,720 L655,1340', sw=16, stroke='#b98c45') + ell(641, 735, 34, 20, '#c8322f', 8)
    b += stick
    # shorts + sando
    b += path('M318,940 L482,940 L520,1110 L420,1120 L400,1040 L380,1120 L280,1110 Z', '#2e6db4')
    b += path('M325,700 Q400,740 475,700 L505,745 L490,970 Q400,990 310,970 L295,745 Z', '#f4f1e8')
    b += path('M325,700 Q400,770 475,700', sw=10)
    A = {'hold': ('M300,745 L215,880 L245,975', 'M500,745 L585,860 L638,850'),
         'hip':  ('M300,745 L200,860 L305,945', 'M500,745 L600,860 L495,945'),
         'cup':  ('M300,745 L170,790 L265,610', 'M500,745 L630,790 L535,610'),
         'hipbroom': ('M300,745 L200,860 L305,945', 'M500,745 L585,860 L638,850'),
         'up':   ('M300,745 L170,640 L150,480', 'M500,745 L630,640 L650,480'),
         'run':  ('M300,745 L170,820 L110,700', 'M500,745 L610,880 L700,810'),
         'down': ('M300,745 L240,890 L250,1010', 'M500,745 L560,890 L550,1010')}[arms]
    for d in A:
        hx, hy = d.split('L')[-1].split(',')
        b += limb(d, 52, SK)
        if arms != 'cup': b += ell(float(hx), float(hy), 40, 40, SK, 9)
    # head
    b += ell(178, 480, 40, 55, SK) + ell(622, 480, 40, 55, SK)
    b += path('M190,430 Q190,230 400,225 Q610,230 610,430 Q620,640 400,685 Q180,640 190,430Z', SK, 12)
    b += path('M178,455 Q140,300 240,235 L225,190 L300,205 L330,140 L400,190 L470,135 L495,205 L590,185 L570,250 Q660,310 622,455 Q590,345 520,320 Q470,370 420,315 Q370,375 300,320 Q215,345 178,455Z', HAIR, 10)
    b += brows(400, 385, 92, br) + eyes(400, 468, 92, eye) + ell(400, 535, 22, 14, '#c67f4e', 0) + mouth(400, 575, mo)
    b += ell(252, 552, 34, 19, '#e8796a', 0) + ell(548, 552, 34, 19, '#e8796a', 0)
    if arms == 'cup':
        for x in (262, 538): b += ell(x, 615, 40, 52, SK, 9)
    if sweat:
        for x, y in ((150, 330), (668, 372), (640, 270)): b += path(f'M{x},{y} q-30,55 0,70 q30,-15 0,-70Z', '#8fd6ff', 8)
    save(name, b, 800, 1400)

# ---------------- Lola ----------------
def lola(name, eye='open', mo='flat', br='worry', arm='rest'):
    sk, b = '#c98a62', ''
    for x, y, c in ((215,215,'#ff7fb0'),(280,135,'#7fc8ff'),(400,105,'#ff7fb0'),(520,135,'#7fc8ff'),(585,215,'#ff7fb0')):
        b += f'<rect x="{x-48}" y="{y-34}" width="96" height="68" rx="28" fill="{c}" stroke="{INK}" stroke-width="10"/>'
    b += ell(400, 330, 222, 205, '#d9d6d2')
    b += path('M160,800 Q170,590 300,560 L500,560 Q630,590 640,800 Z', '#7b4fa3', 12)
    for x, y in ((230,660),(310,740),(430,690),(520,755),(570,660),(370,620)):
        b += ''.join(ell(x+dx, y+dy, 16, 16, '#f7d34b', 0) for dx, dy in ((-17,0),(17,0),(0,-17),(0,17))) + ell(x, y, 10, 10, '#c8322f', 0)
    b += path('M225,330 Q235,190 400,190 Q565,190 575,330 Q590,545 400,590 Q210,545 225,330Z', sk, 12)
    b += path('M225,335 Q270,215 400,235 Q530,215 575,335 Q560,180 400,175 Q240,180 225,335Z', '#d9d6d2', 9)
    b += brows(400, 310, 80, br, '#8d8884') + eyes(400, 385, 80, eye, 34)
    for x in (320, 480): b += ell(x, 385, 62, 58, 'none', 11, '#5b3a1e')
    b += path('M382,378 Q400,362 418,378', sw=10, stroke='#5b3a1e')
    b += mouth(400, 490, mo) + path('M290,470 q-18,30 0,55 M510,470 q18,30 0,55', sw=7, stroke='#8f5a3c') + path('M345,265 q55,-14 110,0', sw=7, stroke='#8f5a3c')
    if arm == 'point':
        b += limb('M560,660 L690,560 L690,400', 48, sk) + ell(690, 385, 42, 42, sk, 9) + limb('M690,385 L694,290', 22, sk)
    else:
        for x in (245, 555): b += ell(x, 775, 58, 34, sk, 9)
    save(name, b, 800, 800)

# ---------------- Paos, the hoarse tiktik ----------------
def tiktik(name, eye='half', mo='flat', br='worry', arms='down', candy=False):
    sk, hr, b = '#8d8fb0', '#1b1420', ''
    b += path('M400,170 Q150,190 150,520 Q120,760 190,900 L250,800 L290,930 L520,930 L560,800 L620,900 Q690,740 650,520 Q650,190 400,170Z', hr, 12)
    for x in (335, 465):
        b += limb(f'M{x},1060 L{x+(-40 if x<400 else 40)},1180 L{x},1310', 44, sk)
        b += path(f'M{x-55},1340 Q{x},1270 {x+55},1340 Z', sk, 10) + ''.join(path(f'M{x+d},1340 l{d//3},18', sw=9) for d in (-36, 0, 36))
    b += path('M300,690 L500,690 L560,1110 L505,1070 L470,1140 L420,1075 L370,1145 L330,1070 L245,1115 Z', '#4b3f55', 12)
    A = {'down': ('M310,750 L210,930 L225,1090', 'M490,750 L590,930 L575,1090'),
         'throat': ('M310,750 L230,900 L355,720', 'M490,750 L590,930 L575,1090'),
         'reach': ('M310,750 L170,760 L45,700', 'M490,750 L590,930 L575,1090'),
         'claw': ('M310,750 L170,700 L135,540', 'M490,750 L630,700 L665,540'),
         'candy': ('M310,750 L230,900 L320,800', 'M490,750 L590,920 L545,1070'),
         'shrug': ('M310,750 L180,860 L110,760', 'M490,750 L620,860 L690,760')}[arms]
    front = arms in ('throat', 'candy'); arm_svg = ''; keep, b = b, ''
    for d in A:
        pts = d.replace('M', '').split(' L'); (x, y), (px, py) = [tuple(map(float, p.split(','))) for p in (pts[-1], pts[-2])]
        b += limb(d, 40, sk) + ell(x, y, 36, 36, sk, 9)
        vx, vy = x-px, y-py; n = (vx*vx+vy*vy) ** .5; vx, vy = vx/n, vy/n
        for k in (-.6, 0, .6):
            ux, uy = vx - vy*k, vy + vx*k
            b += path(f'M{x+ux*22},{y+uy*22} Q{x+ux*75},{y+uy*75} {x+ux*92-uy*16},{y+uy*92+ux*16}', sw=17) + path(f'M{x+ux*22},{y+uy*22} Q{x+ux*72},{y+uy*72} {x+ux*86-uy*13},{y+uy*86+ux*13}', sw=6, stroke='#f2e8c8')
    arm_svg, b = b, keep
    if not front: b += arm_svg
    if candy and not front: b += path('M285,785 l-38,-22 l4,52 Z', '#7fe0d0', 7) + path('M365,785 l38,-22 l-4,52 Z', '#7fe0d0', 7) + ell(325, 790, 45, 34, '#2fb9a4', 8)
    head_start = len(b)
    b += path('M205,440 L130,330 L235,350 Z', sk, 10) + path('M595,440 L670,330 L565,350 Z', sk, 10)
    b += path('M210,420 Q210,240 400,235 Q590,240 590,420 Q600,610 400,665 Q200,610 210,420Z', sk, 12)
    b += path('M205,440 Q180,230 400,215 Q620,230 595,440 Q570,300 500,300 L470,370 L430,285 L370,360 L340,285 Q230,300 205,440Z', hr, 9)
    b += eyes(400, 440, 90, eye, 52, '#8c1220', '#ffe873') + brows(400, 360, 92, br)
    b += mouth(400, 555, mo, fangs=True)
    # orange knitted scarf (for his sore throat)
    b += path('M270,640 Q400,700 530,640 L545,715 Q400,785 255,715Z', '#f08a24', 11) + path('M455,735 L530,715 L570,900 L495,915Z', '#f08a24', 11)
    b += ''.join(path(f'M{x},{y} l12,42', sw=8, stroke='#b85c0c') for x, y in ((300,668),(355,690),(415,695),(475,675),(495,780),(510,835)))
    if front:
        b += arm_svg
        if candy: b += path('M285,785 l-38,-22 l4,52 Z', '#7fe0d0', 7) + path('M365,785 l38,-22 l-4,52 Z', '#7fe0d0', 7) + ell(325, 790, 45, 34, '#2fb9a4', 8)
    save(name, b, 800, 1400)

def word(name, text, size, fill, w=800, h=420, rot=-8):
    t = f'x="{w/2}" y="{h/2+size*.36}" text-anchor="middle" font-family="Poppins" font-weight="bold" font-size="{size}"'
    save(name, f'<g transform="rotate({rot} {w/2} {h/2})"><text {t} fill="{INK}" stroke="{INK}" stroke-width="{size*.2}">{text}</text><text {t} fill="{fill}">{text}</text></g>', w, h)

os.makedirs(ART, exist_ok=True)
junjun('j_idle'); junjun('j_blink', eye='closed'); junjun('j_alert', eye='wide', mo='o', br='up')
junjun('j_smug', eye='happy', mo='smirk', br='smug', arms='hipbroom'); junjun('j_smug_talk', eye='happy', mo='talk', br='smug', arms='hipbroom')
junjun('j_listen', eye='open', mo='flat', br='worry', arms='hold')
junjun('j_scared', eye='wide', mo='wavy', br='worry', arms='hold', sweat=True); junjun('j_jolt', eye='wide', mo='o', br='up', sweat=True)
junjun('j_beg', eye='wide', mo='shout', br='worry', arms='cup', sweat=True); junjun('j_beg_b', eye='squeeze', mo='talk', br='worry', arms='cup', sweat=True)
junjun('j_relief', eye='happy', mo='smile', br='up'); junjun('j_relief_talk', eye='happy', mo='talk', br='up')
junjun('j_run0', eye='wide', mo='shout', br='worry', arms='run', legs='run0', sweat=True); junjun('j_run1', eye='wide', mo='shout', br='worry', arms='up', legs='run1', sweat=True)
lola('l_idle'); lola('l_talk', mo='talk'); lola('l_point', arm='point', br='up', eye='wide'); lola('l_point_talk', arm='point', br='up', mo='talk', eye='wide')
lola('l_yell', br='angry', mo='shout', arm='point'); lola('l_yell_b', br='angry', mo='talk', arm='point')
tiktik('t_lurk', eye='open', mo='smile', br='angry', arms='claw'); tiktik('t_reach', arms='reach', eye='half', mo='flat')
tiktik('t_throat', arms='throat', eye='closed', mo='wavy'); tiktik('t_talk', arms='throat', mo='talk'); tiktik('t_shy', arms='throat', eye='open', mo='smile', br='up')
tiktik('t_candy', arms='candy', eye='happy', mo='smile', br='up', candy=True); tiktik('t_huh', arms='shrug', eye='wide', mo='o', br='up')
word('w_tik1', 'TIK!', 300, '#ffd43b'); word('w_tik2', 'TIK!', 300, '#ff8c2b', rot=7); word('w_tik3', 'TIK!', 320, '#ff4d4d', rot=-5)
word('w_small', 'tik…', 120, '#cfd8ff', rot=6); word('w_dots', '…', 260, '#ffffff', rot=0); word('w_quest', '?', 300, '#ffd43b', rot=10)
save('candy', path('M55,75 l-45,-28 l6,60 Z', '#7fe0d0', 7) + path('M145,75 l45,-28 l-6,60 Z', '#7fe0d0', 7) + ell(100, 75, 52, 40, '#2fb9a4', 9) + ell(84, 62, 12, 8, '#fff', 0), 200, 150)
