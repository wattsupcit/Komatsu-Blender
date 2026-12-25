"""Sample, 8 s: an inaanak walks up to his ninong for aguinaldo and gets a tiny candy."""
import math, os, tempfile
import bpy
from PIL import Image, ImageDraw
from toon import mat, stroke, ball, cone
from sets import village, stage

TOTAL = 240
ART = tempfile.mkdtemp()
H, FEET = 3.15, 1580 / 1600
INK, FACE, RED, WHITE = (43,31,46), (253,249,246), (214,52,52), (252,250,250)
chars, imgs, gift, mark, cam = {}, {}, None, None, None

def draw(who, state):
    im = Image.new('RGBA', (740*2, 1600*2), (0,0,0,0)); d = ImageDraw.Draw(im)
    S = lambda p: [(x*2, y*2) for x, y in p]
    def line(p, w=34, c=INK):
        d.line(S(p), fill=c, width=w*2, joint='curve')
        for x, y in (p[0], p[-1]): d.ellipse(S([(x-w/2, y-w/2), (x+w/2, y+w/2)]), fill=c)
    def poly(p, f, w=14): d.polygon(S(p), fill=f); line(p + p[:2], w)
    def oval(b, f, w=14): d.ellipse(S([b[:2], b[2:]]), fill=f, outline=INK if w else None, width=w*2)
    kid = who == 'kid'
    # legs
    swing = {'walk0':70,'walk1':0,'walk2':-70,'walk3':0}.get(state, 0)
    for s in (-1, 1):
        fx = 370 + s*95 + s*swing*.9
        line([(370+s*60, 1100), (fx, 1560), (fx+s*55, 1565)], 36)
    # arms
    up = kid and state in ('happy','shock')
    for s in (-1, 1):
        a = [(370+s*170, 760), (370+s*270, 900), (370+s*250, 1060)]
        if up: a = [(370+s*170, 760), (370+s*300, 690), (370+s*285, 540)] if state == 'happy' else [(370+s*170, 760), (370+s*300, 850), (370+s*200, 660)]
        if not kid and s == 1 and state in ('talk','happy','give'): a = [(540, 760), (630, 860), (700, 800)]
        line(a, 36); x, y = a[-1]; oval((x-34, y-34, x+34, y+34), INK, 0)
    # torso and clothes
    body = [(245,690),(495,690),(565,860),(565,1040),(520,1120),(220,1120),(175,1040),(175,860)]
    if kid:
        poly(body, RED); poly([(182,1000),(558,1000),(520,1120),(220,1120)], (45,90,170))
        line([(370,1010),(370,1115)], 10)
        poly([(300,690),(370,760),(440,690)], WHITE, 10)
        star = [(370+(48 if i%2==0 else 21)*math.sin(i*math.pi/5), 870-(48 if i%2==0 else 21)*math.cos(i*math.pi/5)) for i in range(10)]
        poly(star, (255,205,40), 8)
    else:
        poly(body, (52,135,82)); poly([(182,1020),(558,1020),(520,1120),(220,1120)], (62,56,70))
        poly([(280,690),(370,770),(350,800),(262,715)], WHITE, 10); poly([(460,690),(370,770),(390,800),(478,715)], WHITE, 10)
        for y in (830, 900, 970): oval((356,y-14,384,y+14), WHITE, 7)
        for x in (240, 470): line([(x,760),(x,1005)], 8, (232,214,130))
    # head
    oval((120, 200, 620, 700), FACE, 30)
    ey = 440
    if not kid:
        d.chord(S([(135,205),(605,560)]), 180, 360, fill=(70,62,70)); line([(150,385),(590,385)], 14)
    for x in (280, 460):
        if state == 'blink' or (state == 'happy' and kid): line([(x-40,ey),(x,ey-22),(x+40,ey)], 16)
        elif state == 'shock': oval((x-52,ey-60,x+52,ey+60), WHITE, 12); oval((x-12,ey-12,x+12,ey+12), INK, 0)
        else: oval((x-28,ey-38,x+28,ey+38), INK, 0); oval((x-4,ey-24,x+16,ey-4), WHITE, 0)
        lift = -40 if state == 'shock' else 0
        line([(x-42, ey-70+lift), (x+42, ey-78+lift)], 16)
    if not kid:
        for x in (280, 460): d.ellipse(S([(x-70,ey-62),(x+70,ey+62)]), outline=INK, width=20)
        line([(350,ey),(390,ey)], 10)
        poly([(370,535),(300,520),(255,560),(330,572),(370,555),(410,572),(485,560),(440,520)], INK, 8)
    my = 600 if not kid else 575
    if state == 'talk': oval((338,my-22,402,my+38), (170,50,60), 12)
    elif state == 'shock': oval((340,my-30,400,my+50), INK, 0)
    elif state in ('happy','give'): d.chord(S([(300,my-70),(440,my+50)]), 0, 180, fill=(170,50,60), outline=INK, width=24)
    else: line([(325,my),(370,my+14),(415,my)], 16)
    if kid:   # santa hat
        poly([(150,310),(220,140),(390,70),(560,110),(650,250),(545,210),(590,310)], RED, 22)
        for x in range(150, 600, 70): oval((x-10,270,x+80,350), WHITE, 0)
        line([(150,290),(590,290)], 12); line([(150,345),(590,345)], 12)
        oval((600,205,710,315), WHITE, 16)
    im.resize((740, 1600), Image.LANCZOS).save(f'{ART}/{who}_{state}.png')

def img(n):
    if n not in imgs:
        draw(*n.split('_')); imgs[n] = bpy.data.images.load(f'{ART}/{n}.png')
    return imgs[n]

def cutout(tag, y):
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.scale = (H*740/1600, H, 1); o.location.y = y
    m = bpy.data.materials.new(tag); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img(f'{tag}_stand'); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    chars[tag] = (o, tex)

def setup():
    global cam, gift, mark
    village(); cam = stage()
    pine = mat('pine', (38,128,66)); gold = mat('gold', (255,200,40), glow=.8); red = mat('xred', (220,45,50), glow=.3)
    for i, z in enumerate((.5, 1.15, 1.75)): cone((2.0,3.0,z), (2.0,3.0,z+1.0), 1.0-.22*i, .05, pine)
    ball((2.0,3.0,2.85), (.17,.17,.17), gold)
    for x, z in ((1.55,.9), (2.4,1.0), (1.8,1.6), (2.25,1.8), (1.95,2.3)): ball((x, 2.3+z*.2, z), (.09,.09,.09), red)
    pts = [(-.2+(.55 if i%2==0 else .23)*math.sin(i*math.pi/5), 3.2, 3.9+(.55 if i%2==0 else .23)*math.cos(i*math.pi/5)) for i in range(11)]
    stroke(pts, .06, gold)
    cutout('ninong', 0); cutout('kid', .05)
    gift = ball((0,-.15,1.4), (.09,.07,.07), mat('candy', (240,80,150), glow=.4))
    m2 = mat('mark', (230,50,50), glow=.5)
    mark = [stroke([(1.25,-.1,3.25), (1.31,-.1,3.65)], .055, m2), ball((1.23,-.1,3.05), (.07,.07,.07), m2, line=0)]

def put(tag, x, state, hop=0, shake=0):
    o, tex = chars[tag]; tex.image = img(f'{tag}_{state}')
    o.location.x = x + shake; o.location.z = H*(FEET-.5) + hop

def pose(f):
    w = min(1, f/66); step = f'walk{(f//4) % 4}'
    kid = step if f < 66 else 'stand'
    nin = 'blink' if 30 <= f < 34 else 'stand'
    hop = shake = 0
    if 66 <= f < 105: kid = 'happy'; hop = .22*abs(math.sin(math.pi*(f-66)/19.5))
    if 105 <= f < 150: nin = 'talk' if (f//4) % 2 == 0 else 'give'
    if f >= 150: nin = 'give'
    if f >= 165:
        kid = 'shock'
        if f < 177: hop = .25*math.sin(math.pi*(f-165)/12)
        elif f < 204: shake = .025*(-1 if (f//2) % 2 else 1)
    if f >= 195: nin = 'happy'
    put('ninong', -.85, nin)
    put('kid', 2.6 - 1.75*w, kid, hop, shake)
    gift.hide_render = not 135 <= f
    gift.location = (-.85 + .67 - .2 + .2*max(0, min(1, (f-135)/20)), -.15, H*(FEET - 800/1600))
    for o in mark: o.hide_render = not 165 <= f < 219
    cam.location = (.02, -(11.4 - .8*f/TOTAL), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
