"""Ang Pustiso ni Lola, 63.63 s. state(f) is plain Python; setup()/pose(f) put it in Blender.
Line times come from the pauses in voice.mp3 (no SRT)."""
import math, os, json, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, 'art'); KIT = os.path.join(HERE, '..', '..', 'kit')
TOTAL = 1909
CX = 5.1                                             # second half of the story: centre of the two-shot
# start, whip frames, (x, distance, height) at start -> end of the beat, roll
BEATS = [(0, 0, (-.5, 11.8, 1.6), (-.4, 10.8, 1.58), 0),
         (56, 8, (-.08, 8.7, 1.38), (-.05, 8.3, 1.34), 0),
         (140, 6, (-.3, 10.4, 1.72), (-.3, 9.9, 1.7), -1.2),
         (195, 8, (0, 9.2, 1.45), (.15, 8.8, 1.42), 0),
         (270, 8, (-.25, 12.3, 1.68), (-.25, 12.0, 1.65), 0),
         (350, 8, (-1.25, 7.6, 1.55), (-1.25, 7.2, 1.55), 1.5),
         (474, 8, (0, 13.6, 1.74), (1.55, 12.8, 1.7), 0),
         (575, 8, (1.5, 12.6, 1.68), (4.8, 12.4, 1.67), -1.0),
         (660, 10, (CX, 12.4, 1.65), (CX, 12.0, 1.63), 0),
         (736, 6, (6.08, 7.3, 1.55), (6.08, 7.1, 1.55), 1.2),
         (765, 8, (CX, 12.2, 1.65), (CX, 11.9, 1.63), 0),
         (813, 5, (6.08, 7.3, 1.55), (6.08, 7.1, 1.55), -1.2),
         (849, 8, (4.3, 8.6, 1.42), (4.3, 8.2, 1.4), 0),
         (925, 8, (CX, 12.3, 1.65), (CX, 11.9, 1.63), 0),
         (1011, 8, (4.35, 9.0, 1.48), (4.35, 8.6, 1.46), 0),
         (1110, 8, (4.5, 8.4, 1.4), (4.55, 8.0, 1.38), 0),
         (1204, 4, (CX, 12.0, 1.75), (CX, 12.3, 1.75), -1.5),
         (1272, 8, (6.1, 7.5, 1.55), (6.1, 7.2, 1.55), 0),
         (1330, 8, (CX, 12.3, 1.65), (CX, 11.9, 1.63), 0),
         (1406, 8, (6.1, 7.7, 1.6), (6.1, 7.4, 1.58), 1.2),
         (1495, 8, (CX, 12.4, 1.75), (CX, 12.0, 1.72), 0),
         (1640, 10, (CX, 12.6, 1.9), (CX, 13.8, 2.15), 0),
         (1732, 8, (5.1, 12.3, 1.66), (5.35, 10.9, 1.53), 0),
         (1845, 6, (5.35, 11.0, 1.58), (5.3, 12.2, 1.65), 0)]
SHAKES = ((160, .04, 10), (304, .09, 18), (640, .05, 14), (1206, .08, 16), (1810, .04, 10))
from camera import Camera
C = Camera(BEATS, SHAKES, total=TOTAL, ox=0.0)

KANOR_TALK = ((141, 185), (664, 696), (1031, 1096), (1873, 1902))
LOLA_TALK = ((434, 464), (992, 1002), (1332, 1470), (1495, 1726), (1851, 1860))
# Kanor timeline
WALKS = [(0, 48, -2.3, -.4), (240, 270, -.4, .35), (318, 346, .35, .6), (474, 546, .6, 2.2), (568, 648, 2.2, 4.2), (1736, 1794, 4.2, 4.75)]
ARMS = [(146, 'up'), (196, 'hang'), (215, 'hip'), (240, 'hang'), (302, 'cheek'), (346, 'hang'), (668, 'cheek'), (700, 'hang'), (762, 'point'),
        (796, 'hang'), (888, 'hip'), (925, 'hang'), (1031, 'up'), (1096, 'hang'), (1208, 'cheek'), (1262, 'hang'), (1796, 'point'), (1832, 'hang'), (1873, 'hip')]
FACES = [(60, 'sus'), (100, 'shock'), (140, 'happy'), (200, 'smug'), (270, 'sus'), (300, 'shock'), (474, 'sus'), (575, 'shock'), (664, 'sus'),
         (736, 'deadpan'), (760, 'smug'), (800, 'sus'), (848, 'deadpan'), (888, 'smug'), (960, 'sus'), (1011, 'sus'), (1031, 'shock'),
         (1096, 'deadpan'), (1120, 'sus'), (1206, 'shock'), (1340, 'happy'), (1412, 'deadpan'), (1545, 'sus'), (1601, 'blink'),
         (1662, 'sus'), (1736, 'sus'), (1806, 'smug'), (1868, 'happy'), (1900, 'smug')]
LOUD = None

def clamp(x): return max(0.0, min(1.0, x))
def ease(f, a, b): t = clamp((f-a)/(b-a)); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b-a)*t
def pop(f, f0, n=8):
    t = clamp((f-f0)/n); return 0.001 if f < f0 else max(.001, 1 + 2.7*(t-1)**3 + 1.7*(t-1)**2)
def arc(a, b, t, h): return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t) + h*math.sin(math.pi*t))
def within(f, ranges): return any(a <= f < b for a, b in ranges)
def now(ev, f, d): return ([d] + [v for g, v in ev if g <= f])[-1]

def kanor_x(f):
    x = WALKS[0][2]
    for a, b, x0, x1 in WALKS:
        if f >= b: x = x1
        elif f >= a: x = lerp(x0, x1, (f-a)/(b-a))
    return x
def facing(f): return -1 if 280 <= f < 474 else 1

def flame_at(f):
    """-> (x, y, z) of Lola's pivot, or None before she appears"""
    if f < 302: return None
    bob = .11*math.sin(f*.13); y = 0.0; z = .32 + bob
    if f < 474: x = -1.05
    elif f < 546: x = lerp(-1.05, .45, ease(f, 474, 546))
    elif f < 603: x = lerp(.45, 2.1, ease(f, 546, 603))
    elif f < 656:
        t = ease(f, 603, 656); x = lerp(2.1, 5.9, t); z += 1.75*math.sin(math.pi*t); y = .25
    else:
        # pushed off frame while the camera is close on Kanor
        x = 5.9 + 1.2*max(ease(f, 841, 849)*(1-ease(f, 921, 927)), ease(f, 1006, 1012)*(1-ease(f, 1200, 1206)))
    return (x, y, z)

# image -> (w, h) in px
SIZES = {'tooth': (200, 240), 'pustiso': (640, 440), 'bayong': (420, 440), 'glint': (200, 200), 'salt': (60, 60), 'rays': (900, 900),
         'poof': (400, 400), 'jackpot': (1000, 300), 'z': (160, 160), 'clock1': (400, 480), 'clock3': (400, 480), 'grass': (500, 180)}
for n in ('hmf', 'hmmf', 'hmfq', 'hmfd', 'psst', 'alam', 'talaga', 'grabe', 'eto'): SIZES[n] = (520, 300)
UI = {'rays', 'jackpot', 'z', 'clock1', 'clock3', 'hmf', 'hmmf', 'hmfq', 'hmfd', 'psst', 'alam', 'talaga', 'grabe', 'eto', 'glint'}

def lola_face(f, talking):
    flap = talking and (f//4) % 2 == 0
    if f < 1290: return 'scary_t' if flap and f < 700 else ('plain_t' if flap else ('scary' if f < 700 else 'plain'))
    if f < 1806: return 'talk' if flap else 'happy'
    if f < 1828: return 'shock'
    return 'flat_t' if flap else 'flat'

def state(f):
    """-> (sprites, flame position). sprite = (slot, img, pos, width, anchor px, rot, mirror)"""
    o = []
    def sp(slot, img, pos, width, anchor=None, rot=0.0, mirror=1):
        w, h = SIZES[img]; o.append((slot, img, pos, width, anchor or (w/2, h/2), rot, mirror))
    kx, fc = kanor_x(f), facing(f)
    walking = any(a <= f < b for a, b, _, _ in WALKS)
    arms = now(ARMS, f, 'hang'); S = 2.9/1600
    hands = {'hang': (586, 1137), 'up': (799, 390), 'hip': (586, 1137), 'cheek': (586, 1137), 'point': (586, 1137)}
    # ---- bayong: in his right hand while the arms hang, otherwise on the ground beside him
    held = (arms == 'hang' or walking) and not (848 <= f < 925)
    if held:
        hx, hz = hands['hang']; bpos = (kx + fc*(hx-370)*S, -.05, (1563-hz)*S + .02)
    else: bpos = (kx + fc*.72, -.05, .63)
    if 1031 <= f < 1096: bpos = (kx + .78, -.05, 2.13)
    sq = 1 + .18*math.sin(math.pi*clamp((f-210)/10))
    sp('bayong', 'bayong', bpos, .6*sq, (210, 20))
    # ---- the gold tooth
    ground = (.48, -.12, .17); uphand = (kx + .78, -.1, 2.2)
    if f < 136:
        sp('tooth', 'tooth', ground, .2)
        g = .42*abs(math.sin(f*.16)) if f >= 6 else .001
        sp('glint', 'glint', (ground[0]+.05, -.2, .36), g+.05, rot=f*.04)
        sp('grass', 'grass', (ground[0], -.2, 0), .62, (250, 178))
    else:
        sp('grass', 'grass', (ground[0], -.2, 0), .62, (250, 178))
        if f < 148: sp('tooth', 'tooth', arc(ground, uphand, ease(f, 136, 148), .5), .26)
        elif f < 196:
            sp('tooth', 'tooth', uphand, .3*pop(f, 146))
            sp('glint', 'glint', (uphand[0]+.1, -.2, uphand[2]+.16), .2+.18*abs(math.sin(f*.3)), rot=f*.08)
        elif f < 212: sp('tooth', 'tooth', arc(uphand, (bpos[0], .02, bpos[2]-.15), (f-196)/16, .6), .24, rot=(f-196)*.4)
    if 150 <= f < 195: sp('jackpot', 'jackpot', (-.3, -.3, 3.3), 1.9*pop(f, 150), rot=.05*math.sin(f*.25))
    if 213 <= f < 232: sp('glint', 'glint', (bpos[0], -.15, bpos[2]-.05), .5*math.sin(math.pi*(f-213)/19)+.01, rot=f*.1)
    # ---- Lola Santelmo
    fl = flame_at(f)
    if fl:
        x, y, z = fl; H = 2.1; s = H/1100
        grow = pop(f, 302, 12)
        sq = 1 + .035*math.sin(f*.45)
        k = (f//4) % 4
        o.append(('flame', f'flame{k}', (x, y, z), 900*s*grow/sq, (450, 1050), 0.02*math.sin(f*.07), 1))
        talking = within(f, LOLA_TALK) and (f >= 1495 or LOUD is None or LOUD[f])
        face = lola_face(f, talking)
        nod = .03*math.sin(f*.3) if talking else 0
        o.append(('face', f'face_{face}', (x+nod, y-.01, z), 900*s*grow, (450, 1050), 0.0, 1))
        am = 'hang'
        if 604 <= f < 660: am = 'up'
        elif 934 <= f < 1011: am = 'point'
        elif 1290 <= f < 1332: am = 'up'
        elif 1345 <= f < 1400: am = 'gossip'
        elif 1400 <= f < 1726: am = ('gossip', 'up', 'gossip', 'hang')[(f//28) % 4]
        o.append(('arms', f'arms_{am}', (x, y-.02, z), 1300*s*grow, (650, 1050), 0.0, 1))
    if 300 <= f < 326: sp('poof', 'poof', (-1.05, -.4, 1.35), 2.2*pop(f, 300)*(1-ease(f, 312, 326))+.001, rot=(f-300)*.05)
    # ---- mumbles
    def bubble(img, a, b, pos, w=1.0):
        if a <= f < b: sp('bubble', img, pos, w*pop(f, a))
    bubble('hmf', 434, 446, (-.75, -.3, 2.72), .95); bubble('hmmf', 448, 474, (-.75, -.3, 2.72), 1.05)
    bubble('hmfd', 993, 1012, (5.75, -.3, 2.85), 1.1)
    bubble('hmfq', 1851, 1873, (5.9, -.3, 2.75), 1.05)
    # ---- salt
    if 766 <= f < 832:
        r = random.Random(11)
        for i in range(16):
            a = 766 + i*2.2; t = (f-a)/22
            if 0 <= t < 1.5:
                end = (5.55 + r.uniform(-.2, .5), -.3, 1.0 + r.uniform(-.2, .8))
                if t <= 1: p = arc((kx+.6, -.3, 1.55), end, t, .55)
                else: p = (end[0] - (t-1)*.5, -.3, end[2] - (t-1)*1.6)
                sp(f'salt{i}', 'salt', p, .085, rot=i + f*.2)
    # ---- inside-out spin
    if 852 <= f < 892:
        for i, dz in enumerate((.9, 1.7)):
            sp(f'whirl{i}', 'poof', (kx + .5*math.cos(f*.6+i*3), -.5, dz), .45*math.sin(math.pi*clamp((f-852)/40))+.01, rot=f*.3)
    if 952 <= f < 992: sp('glint', 'glint', (bpos[0]+.05, -.2, bpos[2]-.1), .35*abs(math.sin(f*.22))+.05, rot=f*.07)
    # ---- the pustiso
    mouth = (5.9, -.06, fl[2] + .58) if fl else (0, 0, 0)
    big = (5.1, -.3, 3.28)
    if 1150 <= f < 1204:
        t = ease(f, 1150, 1202); sp('pustiso', 'pustiso', (lerp(bpos[0], bpos[0]+.45, t), -.02, lerp(.35, 1.75, t)), lerp(.34, .62, t), rot=.12*math.sin(f*.9)*(1-t))
    elif 1204 <= f < 1256:
        sp('rays', 'rays', (big[0], .35, big[2]), 2.3*pop(f, 1206), rot=f*.025)
        sp('pustiso', 'pustiso', big, 1.2*pop(f, 1206), rot=.06*math.sin(f*.3))
    elif 1256 <= f < 1288:
        t = ease(f, 1256, 1288); sp('pustiso', 'pustiso', arc(big, mouth, t, .35), lerp(1.2, .3, t), rot=t*math.pi*2)
    if 1286 <= f < 1304: sp('poof', 'poof', (mouth[0], -.4, mouth[2]), 1.3*pop(f, 1286)*(1-ease(f, 1292, 1304))+.001)
    if 1292 <= f < 1320: sp('glint', 'glint', (mouth[0]+.3, -.3, mouth[2]+.35), .4*math.sin(math.pi*(f-1292)/28)+.01, rot=f*.1)
    if 1806 <= f < 1834: sp('pustiso', 'pustiso', arc(mouth, (bpos[0], -.1, bpos[2]-.2), ease(f, 1806, 1834), .9), .38, rot=(f-1806)*.35)
    # ---- chismis
    chika = [('psst', 1412), ('alam', 1440), ('grabe', 1500), ('talaga', 1524), ('eto', 1548), ('alam', 1574), ('grabe', 1600),
             ('psst', 1624), ('talaga', 1650), ('eto', 1676), ('alam', 1700)]
    for i, (img, a) in enumerate(chika):
        if a <= f < a+24:
            dx = .28 if f < 1495 else 0.0
            pos = (5.5+dx, -.3, 2.72) if i % 2 == 0 else (6.0+dx, -.3, 2.95)
            sp('bubble', img, pos, (.9 if f < 1495 else 1.0)*pop(f, a))
    if 1572 <= f < 1601: sp('clock', 'clock1', (4.35, -.3, 3.55), .85*pop(f, 1572))
    elif 1601 <= f < 1642: sp('clock', 'clock3', (4.35, -.3, 3.55), .85*pop(f, 1601))
    if 1600 <= f < 1662:
        for i in range(3):
            t = ((f-1600 + i*14) % 42)/42
            sp(f'z{i}', 'z', (kx - .15 - .25*t, -.2, 2.75 + .8*t), .16 + .2*t)
    return o, fl

# ------------------------------------------------ Blender side
chars, extra, cache, tints, sky = {}, [], {}, [], {}

def card(key, img, path):
    import bpy
    w, h = SIZES.get(img, (1300, 1100) if img.startswith('arms') else (900, 1100))
    me = bpy.data.meshes.new(key); me.from_pydata([(0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path, check_existing=True); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); me.materials.append(m)
    ob = bpy.data.objects.new(key, me); bpy.context.scene.collection.objects.link(ob); ob.visible_shadow = False
    return ob, w, h

def scenery():
    """more village to the right and far left, stars, moon and sun"""
    import bpy
    from toon import mat, box, cone, ball, Quaternion
    M = bpy.data.materials
    wood, thatch, door, leaf, trunk = M['wood'], M['thatch'], M['door'], M['leaf'], M['trunk']
    glow = mat('window', (255, 200, 90), glow=1.6)
    for hx, hy in ((8.0, 5.6), (-8.5, 6.5)):
        box((hx, hy, 1.2), (2.6, 1.8, 2.4), wood); box((hx-.55, hy-.92, .85), (.7, .1, 1.7), door)
        box((hx+.55, hy-.93, 1.35), (.55, .06, .55), glow)
        cone((hx, hy, 2.35), (hx, hy, 4.1), 2.3, .05, thatch, verts=4).rotation_quaternion @= Quaternion((0, 0, 1), math.pi/4)
    box((-2.0, 3.94, 1.5), (.5, .05, .5), glow)
    for i in range(18):
        x = 5.4 + i*.45; cone((x, 3.8, 0), (x, 3.8, .95), .07, .06, wood, line=.015)
    box((9.2, 3.8, .7), (7.9, .08, .12), wood)
    for bx, by, h in ((5.4, 7.5, 3.9), (10.4, 7.0, 4.8), (-7.0, 8.0, 4.2), (1.0, 9.5, 3.6)):
        cone((bx, by, 0), (bx-.25, by, h), .18, .12, trunk)
        for k in range(7):
            an = k*2*math.pi/7
            b = ball((bx-.25+.85*math.cos(an), by+.25*math.sin(an*2), h+.4*math.sin(an)), (.95, .12, .2), leaf); b.rotation_euler = (0, -an, 0)
    for x, y in ((4.0, 2.8), (6.9, 2.4), (8.6, 2.9), (-4.3, 2.6), (.6, 4.4), (5.2, 5.0)):
        for k in range(3): ball((x+(k-1)*.24, y, .15+(.09 if k == 1 else 0)), (.24, .2, .19), leaf)
    r = random.Random(5); star = mat('star', (255, 250, 225), glow=1.4); sky['star'] = star
    for i in range(110):
        ball((r.uniform(-14, 20), 23, r.uniform(2.4, 13)), (.035,)*3, star, line=0)
    sky['moon'] = ball((2, 22, 7), (.75, .2, .75), mat('moon', (250, 244, 205), glow=1.15), line=0)
    sky['sun'] = ball((0, 22.5, -3), (1.5, .2, 1.5), mat('dawnsun', (255, 176, 76), glow=1.3), line=0)

def setup():
    global LOUD
    import bpy
    from sets import village, stage
    import rig, life, look, heavy
    p = os.path.join(HERE, 'loud.json')
    LOUD = json.load(open(p)) if os.path.exists(p) else None
    village(); sky['cam'] = stage(); scenery()
    # rig.Char reads <ROOT>/poses, <ROOT>/<name> and <ROOT>/../walk
    tmp = tempfile.mkdtemp()
    shutil.copytree(os.path.join(KIT, 'chars', 'poses'), f'{tmp}/chars/poses')
    for n in ('kanor', 'inside'): shutil.copytree(f'{ART}/chars/{n}', f'{tmp}/chars/{n}')
    shutil.copytree(f'{ART}/walk', f'{tmp}/walk'); rig.ROOT = f'{tmp}/chars'
    for n in ('kanor', 'inside'):
        c = rig.Char(n, x=WALKS[0][2], H=2.9); chars[n] = c
        c.walks = [(a, b, x0, x1) for a, b, x0, x1 in WALKS]
        c.ev['arms'] += ARMS; c.ev['face'] += FACES
        c.talks = list(KANOR_TALK)
        for b in range(30, TOTAL, 97): c.blink(b)
        for h, amp in ((160, .22), (302, .3), (888, .12), (1206, .25), (1870, .12)): c.hop(h, amp)
    life.shadows(list(chars.values()))
    for f in range(TOTAL):
        for slot, img, *_ in state(f)[0]:
            if (slot, img) not in cache: cache[(slot, img)] = card(f'{slot}_{img}', img, f'{ART}/p/{img}.png')
    lamp = bpy.data.lights.new('flamelight', 'POINT'); lamp.color = (1.0, .42, .1); lamp.shadow_soft_size = .7
    lo = bpy.data.objects.new('flamelight', lamp); bpy.context.scene.collection.objects.link(lo); sky['lamp'] = lo
    look.setup(0.0)
    heavy.TEXTURED.update({'ground': (7, .78, 1.12, .5), 'wood': (11, .72, 1.15, .3), 'thatch': (16, .65, 1.2, .5), 'trunk': (10, .7, 1.15, .4)})
    heavy.setup(sky['cam'])
    nt = bpy.context.scene.node_tree
    sky['haze'] = next(n for n in nt.nodes if n.type == 'MIX_RGB' and not n.inputs[2].is_linked and n.blend_type == 'MIX')
    sky['grade'] = next(n for n in nt.nodes if n.type == 'COLORBALANCE')
    # a tint node on every picture card, so characters sit in the night light
    for m in bpy.data.materials:
        if not m.use_nodes or m.name == 'blob': continue
        t = m.node_tree
        tex = next((n for n in t.nodes if n.type == 'TEX_IMAGE'), None); em = next((n for n in t.nodes if n.type == 'EMISSION'), None)
        if not tex or not em: continue
        img = m.name.split('_', 1)[-1]
        fire = img.startswith(('flame', 'face_', 'arms_')) and m.name.split('_')[0] in ('flame', 'face', 'arms')
        if fire or img in UI: continue
        mul = t.nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
        t.links.new(tex.outputs['Color'], mul.inputs[1]); t.links.new(mul.outputs[0], em.inputs['Color']); tints.append(mul)

def mixc(a, b, t): return tuple(x + (y-x)*t for x, y in zip(a, b))

def pose(f):
    import bpy
    from toon import lin
    import rig, life, look, heavy
    dawn = ease(f, 1640, 1722)
    # ---- Kanor (normal and inside-out share one timeline)
    active = 'inside' if 872 <= f else 'kanor'
    spin = 1.0
    if 852 <= f < 892: spin = max(.07, abs(math.cos(math.pi*(f-852)/13.34)))
    for n, c in chars.items():
        c.facing = facing(f); c.pose(f); life.liven(c, f, 0)
        cards = [ob for d in (c.legs, c.arm, c.head) for ob, _ in d.values()] + [c.body[0]] + [ob for ob, _ in c.cycle]
        lean = math.radians(-7) if 575 <= f < 648 else (math.radians(-3) if 500 <= f < 546 else 0.0)
        for ob in cards:
            if n != active: ob.hide_render = True
            ob.scale.x *= spin
            if lean: ob.rotation_euler.y -= lean
        if n != active: life.BLOBS[n].scale = (0, 0, 0)
    # ---- sprites
    sprites, fl = state(f); seen = set()
    for slot, img, pos, width, anchor, rot, mirror in sprites:
        ob, w, h = cache[(slot, img)]; seen.add((slot, img)); k = width/w
        ax, az = anchor[0]*k*mirror, (h-anchor[1])*k
        c_, s_ = math.cos(rot), math.sin(rot)
        ob.location = (pos[0] - (ax*c_ + az*s_), pos[1], pos[2] - (-ax*s_ + az*c_)); ob.scale = (k*mirror, 1, k); ob.rotation_euler = (0, rot, 0); ob.hide_render = False
    for key, (ob, _, _) in cache.items():
        if key not in seen: ob.hide_render = True
    # ---- sky and light: night, then dawn
    tint = mixc((.80, .83, 1.0), (1.0, .93, .86), dawn)
    for n in tints: n.inputs[2].default_value = (*tint, 1)
    bgs = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
    bgs[0].inputs['Color'].default_value = lin(mixc((28, 38, 84), (255, 178, 134), dawn))
    bgs[1].inputs['Color'].default_value = lin(mixc((128, 146, 222), (238, 214, 220), dawn)); bgs[1].inputs['Strength'].default_value = lerp(.5, .72, dawn)
    look.apply()
    sun = bpy.data.lights['sun']; sun.color = mixc((.5, .62, 1.0), (1.0, .62, .38), dawn); sun.energy = lerp(1.25, 2.1, dawn)
    bpy.data.lights['fill'].energy = lerp(150, 230, dawn)
    sky['grade'].gain = mixc((.96, .99, 1.07), (1.03, 1.0, .96), dawn)
    sky['haze'].inputs[2].default_value = lin(mixc((70, 88, 160), (255, 214, 180), dawn))
    b = next(n for n in sky['star'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value = 1.4*(1-dawn)
    for n_ in ('Base Color',): b.inputs[n_].default_value = lin(mixc((255, 250, 225), (255, 178, 134), dawn))
    b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
    camx = C.state(f)[0]
    sky['moon'].location = (camx + 2.6, 22, lerp(7.2, -3, ease(f, 1590, 1705)))
    sky['sun'].location = (camx - 2.4, 22.5, lerp(-3, 5.4, ease(f, 1650, 1740)))
    lamp = sky['lamp']
    if fl:
        lamp.location = (fl[0], fl[1]-.7, fl[2]+.9); lamp.data.energy = (70 + 14*math.sin(f*.9) + 8*math.sin(f*2.3))*pop(f, 302, 12)*lerp(1, .35, dawn)
    else: lamp.data.energy = 0
    heavy.apply(sky['cam'], C, f)
