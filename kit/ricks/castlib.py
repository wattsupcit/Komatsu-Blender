"""Cast for the 'oil on the storm' demo, built with the approved fable-kit character system (gen.py + cast.py rules),
plus a painted texture pass so clothes and heads carry brush grain like the reference Shorts."""
import sys, os, re, copy, io, subprocess, math
sys.path.insert(0, '/home/claude/kit')
import gen
import numpy as np
from PIL import Image
import cv2

INK = "#2B1F2D"
def SO(sw=12): return f'stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
L = f'fill="none" stroke="{INK}" stroke-linecap="round" stroke-linejoin="round"'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets/ch'
os.makedirs(OUT, exist_ok=True)
Z = 1.5
HDR = '<svg xmlns="http://www.w3.org/2000/svg" width="740" height="1600" viewBox="0 -120 740 1720">'
SH = f'<ellipse cx="240" cy="682" rx="38" ry="50" fill="{INK}"/>'

def paint(im, seed, amt=1.0):
    """painted grain: fine noise + vertical brush streaks on everything that is not ink"""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]; r = np.random.default_rng(seed)
    n1 = cv2.resize(r.random((h // 3, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .5
    n2 = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (3, 41), 0) - .5
    n3 = cv2.resize(r.random((h // 60, w // 60)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .5
    lum = a[..., :3].mean(-1)
    m = ((a[..., 3] > 0) & (lum > 70)).astype(np.float32)
    m = cv2.GaussianBlur(m, (5, 5), 0)
    k = 1 + amt * (0.07 * n1 + 0.16 * n2 + 0.10 * n3) * m
    a[..., :3] = np.clip(a[..., :3] * k[..., None], 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')

def R(svg, name, seed=None, amt=1.0):
    svg = svg.replace('<g filter="url(#glow)">', '<g>')
    im = Image.open(io.BytesIO(subprocess.run(['rsvg-convert', '-z', str(Z)], input=svg.encode(), capture_output=True, check=True).stdout)).convert('RGBA')
    if seed is not None: im = paint(im, seed, amt)
    im.save(f'{OUT}/{name}.png', optimize=True)

def hand(x, y): return f'<circle cx="{x}" cy="{y}" r="31" fill="{INK}"/>'
LA = dict(hang=('M232,660 C160,716 84,820 78,910 C74,990 92,1056 112,1104', (118, 1132)),
          hip=('M232,660 C150,700 52,790 46,860 C52,930 120,985 178,1004', (184, 1006)),
          up=('M232,660 C150,720 60,700 48,610 C44,560 54,520 68,486', (70, 474)),
          cheek=('M232,660 C140,740 70,700 110,600 C120,580 134,566 150,556', (156, 548)),
          high=('M232,660 C170,600 130,470 150,330 C154,290 160,250 170,214', (172, 200)))
RA = dict(hang=('M560,650 C612,730 646,830 650,910 C654,990 632,1050 606,1100', (600, 1128)),
          hip=('M536,612 C554,648 574,690 600,716 C640,742 692,790 700,830 C704,880 650,950 566,1005', (562, 1008)),
          up=('M560,650 C640,700 708,690 712,610 C714,570 708,530 700,496', (698, 484)),
          cheek=('M560,650 C650,740 700,690 650,600 C636,580 620,566 604,556', (598, 548)),
          pour=('M560,650 C650,690 700,760 676,850', (672, 862)),
          high=('M520,660 C580,600 610,470 590,330 C586,290 580,250 570,214', (568, 200)))
def arms(l, r, prop='', rot=0, prop_under=''):
    lp, lh = LA[l]; rp, rh = RA[r]
    return HDR + SH + f'<path d="{lp}" {L} stroke-width="38"/>' + hand(*lh) + f'<g transform="rotate({rot} 560 650)">' + prop_under + f'<path d="{rp}" {L} stroke-width="38"/>' + hand(*rh) + prop + '</g></svg>'
def legs(kind):
    P = dict(stand=('M290,1110 C282,1250 266,1400 252,1560 l-44,4', 'M442,1110 C464,1200 500,1340 527,1560 l44,4'),
             a=('M300,1110 C250,1230 190,1380 150,1540 l-46,-8', 'M440,1110 C500,1220 520,1320 500,1420 C490,1470 520,1520 566,1548 l40,-18'),
             b=('M300,1110 C330,1240 330,1340 300,1430 C280,1480 240,1520 190,1540 l-40,-22', 'M440,1110 C500,1230 560,1380 600,1540 l46,-6'),
             wide=('M290,1110 C250,1250 200,1400 170,1560 l-46,2', 'M442,1110 C500,1220 560,1380 590,1560 l46,2'))[kind]
    return HDR + ''.join(f'<path d="{p}" {L} stroke-width="32"/>' for p in P) + '</svg>'
LEGS_RE = r'<path d="M290,1110 C282,1250.*?stroke-width="32"/><path d="M442,1110.*?stroke-width="32"/>'
def split(svg):
    head = re.search(r'<!--H0-->(.*?)<!--H1-->', svg, re.S).group(1)
    pre = svg[:svg.index('<g filter="url(#glow)">') + len('<g filter="url(#glow)">')]; end = '</g></svg>'
    body = re.sub(r'<!--H0-->.*?<!--H1-->', '', svg, flags=re.S); body = re.sub(r'<!--A0-->.*?<!--A1-->', '', body, flags=re.S)
    body, n = re.subn(r'<ellipse cx="240" cy="682".*?<circle cx="118" cy="1132" r="30" fill="[^"]+"/>', '', body, flags=re.S); assert n == 1
    body, n = re.subn(LEGS_RE, '', body, flags=re.S); assert n == 1
    return body, pre + head + end
def make(tag, sp, heads, poses, seed):
    sp = dict(sp, pose='none'); body, _ = split(gen.char(sp)); R(body, f'{tag}_body', seed, 1.0)
    for hn, ov in heads.items():
        c = copy.deepcopy(sp); c.update(ov); R(split(gen.char(c))[1], f'{tag}_h_{hn}', seed + 1, 0.55)
    for pn, a in poses.items(): R(arms(*a), f'{tag}_a_{pn}', seed + 2, 0.8)


# Mabel/Gus head (approved): wide and slightly square at eye level, narrower rounded chin
gen.HO = "M372,170 C522,170 650,252 652,384 C654,500 566,634 380,668 C186,640 90,502 90,384 C90,252 222,170 372,170 Z"
gen.HI = "M374,202 C504,202 618,272 620,386 C622,490 536,604 382,636 C214,614 124,496 124,386 C124,276 244,202 374,202 Z"
def _brow(x1, y1, x2, y2, th, bow):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 16 - abs(bow) * 1.5
    return f'<path d="M{x1},{y1} Q{mx:.0f},{my:.0f} {x2},{y2}" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
gen.leaf = _brow
grad = gen.grad

FACE_GLOW = '<path d="M560,300 C640,380 620,520 520,600 C600,500 610,400 560,300Z" fill="#B9AECB" opacity="0.55" filter="url(#b16)"/><path d="M196,300 C170,360 168,430 186,490" stroke="#FFFFFF" stroke-width="26" fill="none" opacity="0.95" stroke-linecap="round" filter="url(#b8)"/><path d="M230,268 C300,248 380,246 450,256" stroke="#FFFFFF" stroke-width="14" fill="none" opacity="0.9" stroke-linecap="round"/><ellipse cx="250" cy="340" rx="70" ry="46" fill="#FFFFFF" opacity="0.9" filter="url(#b16)"/><ellipse cx="236" cy="468" rx="40" ry="22" fill="#F4A6A0" opacity="0.45" filter="url(#b8)"/><ellipse cx="520" cy="462" rx="40" ry="22" fill="#F4A6A0" opacity="0.4" filter="url(#b8)"/>'
def drop(x, y, s=1.0):
    return (f'<path d="M{x},{y - 40 * s} C{x + 26 * s},{y - 6 * s} {x + 26 * s},{y + 22 * s} {x},{y + 24 * s} C{x - 26 * s},{y + 22 * s} {x - 26 * s},{y - 6 * s} {x},{y - 40 * s}Z" fill="#9FD8FF" {SO(8)}/>'
            f'<ellipse cx="{x - 8 * s}" cy="{y + 2 * s}" rx="{6 * s}" ry="{9 * s}" fill="#fff"/>')
TEETH = (f'<rect x="296" y="446" width="166" height="62" rx="22" fill="#FFFFFF" {SO(12)}/><path d="M298,477 h162" stroke="{INK}" stroke-width="7"/>'
         + ''.join(f'<path d="M{x},450 v54" stroke="{INK}" stroke-width="7"/>' for x in (338, 379, 420)))
HN = dict(deadpan={}, blink=dict(blink=True), sus=dict(expr='sus'), smug=dict(expr='smug'), shock=dict(expr='shock'), happy=dict(expr='happy'),
          panic=dict(expr='shock', face=TEETH + drop(170, 300, 1.1) + drop(610, 260, 0.9) + drop(640, 400, 0.7)))
# brass oil jug, tipped toward screen right; spout tip at about (722, 470) in card pixels
JUG = (f'<g transform="translate(-62 330) rotate(42 645 545)">'
       f'<path d="M560,520 C520,560 540,620 590,628 C540,640 524,590 560,520Z" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
       f'<path d="M598,420 L686,420 L692,470 C740,500 750,600 700,650 C670,676 610,676 582,650 C534,600 544,500 592,470Z" fill="#C8923A" {SO(13)}/>'
       f'<path d="M604,500 C580,560 590,620 616,646" stroke="#FFE4A0" stroke-width="16" fill="none" stroke-linecap="round" opacity="0.9"/>'
       f'<path d="M690,500 C712,560 708,610 690,640" stroke="#7A5418" stroke-width="12" fill="none" stroke-linecap="round" opacity="0.7"/>'
       f'<path d="M584,446 h112" stroke="{INK}" stroke-width="10"/><path d="M586,436 h108" stroke="#E8B84A" stroke-width="8"/>'
       f'<path d="M686,440 L742,400 L752,416 L694,470Z" fill="#B07E2C" {SO(10)}/>'
       f'</g>')
