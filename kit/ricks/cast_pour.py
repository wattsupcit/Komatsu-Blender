"""Extra arm layers: the captain's full pouring motion (grab, lift, tip, pour, glug) and rowing arms for the rival's crew.
python3 cast_pour.py assets/ch [measure]"""
import sys, math, json
OUTDIR = sys.argv[1]; MEASURE = len(sys.argv) > 2
sys.argv = [sys.argv[0], OUTDIR]
exec(open('/home/claude/oil/castlib.py').read())

# ---------------- brass jug drawn around its handle grip, rotated by ang (deg, clockwise = tipping the spout down)
JC = (645, 545); GRIP = (548, 576); TIP = (750, 410)
def rot(p, a, c=JC):
    a = math.radians(a); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
def jug(hand, ang, sc=0.9):
    g = rot(GRIP, ang)                                   # grip after rotation about the jug centre
    tx, ty = hand[0] - (JC[0] + (g[0] - JC[0]) * sc), hand[1] - (JC[1] + (g[1] - JC[1]) * sc)
    t = rot(TIP, ang); tip = (tx + JC[0] + (t[0] - JC[0]) * sc, ty + JC[1] + (t[1] - JC[1]) * sc)
    svg = (f'<g transform="translate({tx:.1f} {ty:.1f}) translate({JC[0]} {JC[1]}) scale({sc}) translate({-JC[0]} {-JC[1]}) rotate({ang} {JC[0]} {JC[1]})">'
           f'<path d="M560,520 C520,560 540,620 590,628 C540,640 524,590 560,520Z" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>'
           f'<path d="M598,420 L686,420 L692,470 C740,500 750,600 700,650 C670,676 610,676 582,650 C534,600 544,500 592,470Z" fill="#C8923A" {SO(13)}/>'
           f'<path d="M604,500 C580,560 590,620 616,646" stroke="#FFE4A0" stroke-width="16" fill="none" stroke-linecap="round" opacity="0.9"/>'
           f'<path d="M690,500 C712,560 708,610 690,640" stroke="#7A5418" stroke-width="12" fill="none" stroke-linecap="round" opacity="0.7"/>'
           f'<path d="M584,446 h112" stroke="{INK}" stroke-width="10"/><path d="M586,436 h108" stroke="#E8B84A" stroke-width="8"/>'
           f'<path d="M686,440 L742,400 L752,416 L694,470Z" fill="#B07E2C" {SO(10)}/></g>')
    return svg, tip
def oil(tip, length, wob):
    """a glossy golden ribbon falling from the spout (drawn in the card so it always leaves the spout)"""
    x, y = tip; x1, y1 = x + 20 + wob, y + length
    w0, w1 = 15, 10
    body = (f'<path d="M{x - w0/2},{y} C{x + 30},{y + length * 0.3} {x1 - 10 - w1},{y + length * 0.6} {x1 - w1/2},{y1} '
            f'L{x1 + w1/2},{y1} C{x1 + 10},{y + length * 0.6} {x + 40},{y + length * 0.3} {x + w0/2},{y}Z" fill="#F4B636" stroke="#8A5A14" stroke-width="5"/>')
    hl = f'<path d="M{x},{y + 10} C{x + 26},{y + length * 0.3} {x1 - 8},{y + length * 0.6} {x1 - 3},{y1 - 12}" stroke="#FFF2B0" stroke-width="5" fill="none" stroke-linecap="round"/>'
    drops = ''.join(f'<ellipse cx="{x1 + dx}" cy="{y1 + dy}" rx="7" ry="10" fill="#F4B636" stroke="#8A5A14" stroke-width="4"/>' for dx, dy in ((wob * 0.5 + 4, 26), (-wob * 0.3 - 6, 50)))
    return body + hl + drops
LHIP = LA['hip']
# right arm paths end at the hand; (path, hand, jug angle, oil length or 0, oil wobble)
CAP = dict(
    jugH=('M560,650 C612,730 646,830 650,910 C654,990 640,1040 618,1080', (612, 1092), -8, 0, 0),      # jug hanging at his side
    jugL=('M560,650 C640,720 690,800 640,860 C610,890 560,880 520,850', (512, 846), 6, 0, 0),          # lifted to the belly
    jugT=('M560,650 C650,690 690,650 640,610', (630, 606), 35, 0, 0),         # raised to the side, tipping
    pour=('M560,650 C650,690 680,630 590,604', (580, 600), 70, 60, 0),        # held out over the rail, full pour
    pour2=('M560,650 C650,686 682,626 592,598', (582, 594), 80, 60, 5),       # glug
)
spouts = {}
for nm, (rp, hnd, ang, ol, wob) in CAP.items():
    jsvg, tip = jug(hnd, ang, 0.72 if nm in ('jugT', 'pour', 'pour2') else 0.9)
    stream = oil(tip, ol, wob) if ol else ''
    mark = f'<circle cx="{tip[0] + 20 + wob:.1f}" cy="{tip[1] + ol:.1f}" r="6" fill="#FF00FF"/>' if MEASURE else ''
    mark2 = f'<circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="6" fill="#00FF00"/>' if MEASURE else ''
    svg = (HDR + SH + f'<path d="{LHIP[0]}" {L} stroke-width="38"/>' + hand(*LHIP[1]) + stream
           + f'<path d="{rp}" {L} stroke-width="38"/>' + jsvg + hand(*hnd) + mark + mark2 + '</svg>')
    R(svg, f'cap_a_{nm}', 101 + len(nm), 0.8)
# ---------------- rowing: both hands on an oar loom that runs down-right out of the card
def oar(h1, h2, ang):
    a = math.radians(ang); L_ = 520; x2, y2 = h1[0] + L_ * math.cos(a), h1[1] + L_ * math.sin(a)
    x0, y0 = h1[0] - 60 * math.cos(a), h1[1] - 60 * math.sin(a)
    return (f'<path d="M{x0:.0f},{y0:.0f} L{x2:.0f},{y2:.0f}" stroke="{INK}" stroke-width="44" stroke-linecap="round"/>'
            f'<path d="M{x0:.0f},{y0:.0f} L{x2:.0f},{y2:.0f}" stroke="#C88A4A" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M{x0 + 4:.0f},{y0 - 6:.0f} L{x2 + 4:.0f},{y2 - 6:.0f}" stroke="#F0C080" stroke-width="7" stroke-linecap="round"/>')
ROW = dict(
    rowF=('M232,660 C330,700 470,760 560,820', (566, 826), 'M560,650 C620,700 650,760 650,830', (650, 846), 36),   # reach forward
    rowP=('M232,660 C220,760 280,860 380,890', (392, 892), 'M560,650 C520,740 470,820 470,890', (472, 900), 58),     # pull to the chest
)
for nm, (lp, lh, rp, rh, ang) in ROW.items():
    svg = HDR + SH + oar(lh, rh, ang) + f'<path d="{lp}" {L} stroke-width="38"/>' + hand(*lh) + f'<path d="{rp}" {L} stroke-width="38"/>' + hand(*rh) + '</svg>'
    R(svg, f'sail_a_{nm}', 207 + len(nm), 0.8)
# ---------------- two more rowers
import numpy as np
from PIL import Image
def hue_copy(src, dst, shift):
    im = Image.open(f'{OUTDIR}/{src}_body.png').convert('RGBA'); a = np.asarray(im)
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float); m = hsv[..., 1] > 70
    hsv[..., 0] = np.where(m, (hsv[..., 0] + shift * 255) % 255, hsv[..., 0])
    rgb = np.asarray(Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB'))
    Image.fromarray(np.dstack([rgb, a[..., 3]]).astype('uint8'), 'RGBA').save(f'{OUTDIR}/{dst}_body.png')
hue_copy('sail', 'rowC', 0.12); hue_copy('sail', 'rowD', 0.78)
if MEASURE:
    out = {}
    for nm in CAP:
        a = np.asarray(Image.open(f'{OUTDIR}/cap_a_{nm}.png').convert('RGBA')).astype(int)
        for key_, col in (('end', (255, 0, 255)), ('tip', (0, 255, 0))):
            m = (abs(a[..., 0] - col[0]) < 40) & (abs(a[..., 1] - col[1]) < 40) & (abs(a[..., 2] - col[2]) < 40) & (a[..., 3] > 200)
            ys, xs = np.nonzero(m)
            if len(xs): out.setdefault(nm, {})[key_] = (round(xs.mean() / 1.5, 1), round(ys.mean() / 1.5, 1))
    json.dump(out, open('/home/claude/oil/spouts.json', 'w')); print(out)
print('ok')
