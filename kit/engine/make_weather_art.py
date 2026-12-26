"""Draws fx_art/{wave,splash,drop}.png and h_panic.png for every character. Needs cairosvg, numpy, pillow."""
import io, os, glob, cairosvg, numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); A = f'{H}/fx_art'; INK = '#2B1F2D'
def svg(body, w, h, path):
    cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>'.encode(), write_to=path)
d = 'M20,300 ' + ''.join(f'Q{20+i*196+100},{150} {20+(i+1)*196},{300} ' for i in range(10)) + 'L1980,580 L20,580 Z'
crest = ''.join(f'<path d="M{80+i*196},262 q40,-34 92,-8" fill="none" stroke="#E8F6FF" stroke-width="16" stroke-linecap="round"/>' for i in range(10))
svg(f'<path d="{d}" fill="#3F86C4" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>{crest}', 2000, 600, f'{A}/wave.png')
drops = ''.join(f'<path d="M{x},{y} q26,44 0,60 q-26,-16 0,-60Z" transform="rotate({r} {x} {y+35})" fill="#BFE6FF" stroke="{INK}" stroke-width="8"/>' for x, y, r in ((90,190,-55),(150,90,-30),(235,50,0),(320,90,30),(390,190,55),(200,190,-12),(290,185,14)))
svg(drops + f'<path d="M110,340 Q240,230 370,340 Z" fill="#BFE6FF" stroke="{INK}" stroke-width="10" stroke-linejoin="round"/>', 480, 400, f'{A}/splash.png')
svg('<path d="M20,6 L12,154" stroke="#D6EBFF" stroke-width="7" stroke-linecap="round" opacity="0.75"/>', 32, 160, f'{A}/drop.png')

for d_ in sorted(glob.glob(f'{H}/../chars/*/h_shock.png')):
    c = os.path.dirname(d_)
    s = Image.open(d_).convert('RGBA'); a = np.asarray(s).astype(int); b = np.asarray(Image.open(f'{c}/h_deadpan.png').convert('RGBA')).astype(int)
    diff = np.abs(a - b).sum(2) > 80
    ys, xs = np.nonzero(diff); top, bot = ys.min(), ys.max()
    cut = top + (bot - top)*.62                                   # changed pixels below this are the mouth
    mx, my = xs[ys > cut], ys[ys > cut]
    x0, x1, y0, y1 = mx.min(), mx.max(), my.min(), my.max()
    cx, cy = (x0 + x1)//2, (y0 + y1)//2; w = max(int((x1 - x0)*.75), 55); h = max(int((y1 - y0)*.55), 28)
    g = ImageDraw.Draw(s)
    g.rounded_rectangle((cx-w, cy-h, cx+w, cy+h), h//1.3, fill='white', outline=INK, width=9)
    g.line((cx-w, cy, cx+w, cy), fill=INK, width=5)
    for i in range(-2, 3): g.line((cx+i*w//3, cy-h, cx+i*w//3, cy+h), fill=INK, width=4)
    hx = np.nonzero(a[..., 3] > 0)
    for px, py, k in ((hx[1].min()+75, top, 1.1), (hx[1].max()-75, top-20, .9), (hx[1].max()-55, top+110, .7)):
        r = 30*k
        g.polygon([(px, py-r*1.9), (px-r*.85, py-r*.4), (px+r*.85, py-r*.4)], fill='#9FD8FF', outline=INK)
        g.ellipse((px-r, py-r, px+r, py+r), fill='#9FD8FF', outline=INK, width=6)
    s.save(f'{c}/h_panic.png')
