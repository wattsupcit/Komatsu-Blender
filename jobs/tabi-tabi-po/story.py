"""Tabi-Tabi Po, 39.8 s. state(f) is plain Python; setup()/pose(f) put it in Blender."""
import math, os, wave, json
import world
from timing import TALK
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, 'art')
TOTAL = 1194
FOCAL, TILT = 3520.0, math.tan(math.radians(1))      # lens 66 mm on a 36 mm vertical sensor, 1920 px high
HJ, HN = 2.9, 2.0                                   # card heights: Jepoy, Lolo Nuno
LOUD = json.load(open(os.path.join(HERE, 'loud.json')))
SHOTS = [0, 103, 181, 232, 297, 349, 446, 498, 551, 743, 833, 914, 1027, 1133, TOTAL]
DAY = ((150,208,240), .75, 2.4); GOLD = ((255,190,130), .72, 2.2); DARK = ((86,56,116), .34, .8); DAWN = ((255,200,168), .72, 2.0)

def clamp(x): return max(0.0, min(1.0, x))
def ease(f, a, b): t = clamp((f-a)/(b-a)); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b-a)*t
def pop(f, f0, n=8):
    """0 -> overshoot -> 1"""
    t = clamp((f-f0)/n); return 0 if f < f0 else 1 + 2.7*(t-1)**3 + 1.7*(t-1)**2

def screen_z(y, d, cz): return cz + d*((960-y)/FOCAL - TILT)   # world height that lands on screen row y

def speaking(who, f): return any(a <= f/30 < b for a, b in TALK[who]) and LOUD[f] and (f//3) % 2 == 0

def char(out, who, f, x, arms='hang', face='deadpan', y=0.0, z=0.0, walk=None, legs='stand'):
    H = HJ if who == 'jepoy' else HN; s = H/1600
    if speaking(who, f): face = face + 'talk' if face in ('happy', 'shock', 'angry', 'smug', 'sad') else 'talk'
    if face == 'deadpan' and f % 75 < 4: face = 'blink'
    if walk is None: lg, am = f'legs_{legs}', f'arms_{arms}'
    else: lg, am = f'legs_w{walk}', f'arms_w{walk}'
    front = arms in ('cheek', 'hold', 'selfiepeace', 'up') and walk is None
    for tag, img, dy in (('l', lg, .006), ('t', f'{who}_torso', 0), ('a', am, -.024 if front else -.01), ('h', f'{who}_head_{face}', -.018)):
        out.append((f'{who}_{tag}', img, (x, y+dy, z), s, (570, 1563), 0))

def held(out, who, x, img, hand, grip, z=0.0, k=1.0, rot=0, y=0.0):
    """prop whose grip pixel sits on a hand given in 740-frame pixels"""
    s = (HJ if who == 'jepoy' else HN)/1600
    out.append((f'held_{img}', img, (x+(hand[0]-370)*s, y-.04, z+(1563-hand[1])*s), s*k, grip, rot))

def sprite(out, slot, img, pos, width, anchor=None, rot=0, size=None):
    w, h = SIZES[img]; out.append((slot, img, pos, width/w, anchor or (w/2, h/2), rot))

SIZES = {'receipt0': (900,1150), 'receipt1': (900,1150), 'receipt2': (900,1150), 'receipt3': (900,1150), 'receipt4': (900,1150),
         'paper': (220,300), 'phone': (300,620), 'sign': (520,640), 'langka': (640,480), 'foot': (640,480), 'puff': (600,600),
         'hoy': (900,320), 'sipa': (900,320), 'lang': (400,320)}

def state(f):
    """-> (look, camera (x, distance, height), sprites, show_set)"""
    t = f/30; o = []; look = DAY; show = True
    if f < 103:                                     # hello, probinsya
        cam = (0, lerp(10.2, 9.4, ease(f, 24, 103)), 1.63)
        if f < 18:
            x = lerp(-1.25, -.3, f/18); char(o, 'jepoy', f, x, walk=(f//3) % 8, face='happy')
        else:
            x = -.3; hop = .16*math.sin(math.pi*clamp((f-57)/12))
            arm = 'selfie' if f < 57 else 'selfiepeace'
            char(o, 'jepoy', f, x, arms=arm, face='happy', z=hop)
            held(o, 'jepoy', x, 'phone', (770,560), (70,555), z=hop, k=.85)
    elif f < 181:                                   # the kick
        cam = (0, 9.6, 1.63)
        if f < 123: char(o, 'jepoy', f, lerp(-.3, -.12, (f-103)/20), walk=((f-103)//3) % 8, face='smug')
        elif f < 138: char(o, 'jepoy', f, -.12, arms='hip', face='smug')
        elif f < 160:
            char(o, 'jepoy', f, -.12, arms='up', face='happy', legs='kick')
            sh = .05*math.sin(f*2.6)*clamp((150-f)/12); cam = (sh, 9.6, 1.63+sh*.6)
            sprite(o, 'bang', 'sipa', (.3, -.3, 2.95), 1.15*pop(f, 138)+.001)
            u = (f-138)/30
            for i, (vx, vz) in enumerate(((-.5, 1.9), (.15, 2.4), (.45, 1.7), (-.2, 2.8), (.3, 3.0))):
                z = .6 + vz*u - 3.2*u*u
                if z > 0: sprite(o, f'bit{i}', 'puff', (.66+vx*u, .2, z), .14)
        else: char(o, 'jepoy', f, -.12, arms='hip', face='smug')
    elif f < 232:                                   # for the content daw
        x = -.12; cam = (x+.2, lerp(7.6, 7.25, ease(f, 181, 232)), 1.25)
        char(o, 'jepoy', f, x, arms='selfie', face='smug'); held(o, 'jepoy', x, 'phone', (770,560), (70,555), k=.85)
    elif f < 297:                                   # the nuno appears
        cam = (0, lerp(9.6, 9.3, ease(f, 232, 297)), 1.65)
        if f >= 244:
            z = .5*(1-ease(f, 244, 258)) + .18*math.sin(math.pi*clamp((f-244)/14))
            char(o, 'nuno', f, .66, arms='hip', face='angry' if f >= 272 else 'deadpan', y=-.12, z=z)
        if 234 <= f < 262: sprite(o, 'puff', 'puff', (.62, -.5, .95), 1.0*pop(f, 234)*(1-ease(f, 248, 262))+.001)
        hop = .22*math.sin(math.pi*clamp((f-256)/12))
        char(o, 'jepoy', f, -.5, arms='cheek' if f >= 256 else 'hip', face='shock' if f >= 256 else 'smug', z=hop)
    elif f < 349:                                   # HOY!
        d = lerp(6.5, 6.2, ease(f, 297, 303)); sh = .03*math.sin(f*2.9)*clamp((318-f)/16)
        cam = (.66+sh, d, 1.04)
        char(o, 'nuno', f, .66, arms='pointR' if f >= 314 else 'up', face='angry', y=-.12)
        if f < 330: sprite(o, 'bang', 'hoy', (.66, -.3, screen_z(342, d-.3, 1.04)), 1.55*pop(f, 298)+.001)
    elif f < 446:                                   # chill lang
        cam = (0, lerp(9.5, 9.2, ease(f, 349, 446)), 1.59)
        hop = .18*math.sin(math.pi*clamp((f-407)/12))
        char(o, 'jepoy', f, -.4, arms='up' if f >= 407 else ('show' if f >= 362 else 'hip'), face='happy', z=hop)
        char(o, 'nuno', f, .66, arms='hip', face='deadpan', y=-.12)
    elif f < 498:                                   # not laughing
        cam = (.66, lerp(6.4, 5.6, ease(f, 446, 498)), .955); char(o, 'nuno', f, .66, face='deadpan', y=-.12)
    elif f < 551:                                   # pulls out the receipt
        cam = (.66, 5.8, .98)
        if f < 508: char(o, 'nuno', f, .66, arms='hip', face='deadpan', y=-.12)
        else:
            char(o, 'nuno', f, .66, arms='hold', face='smug', y=-.12)
            held(o, 'nuno', .66, 'paper', (400,955), (110,270), k=1.2*pop(f, 508), y=-.12)
    elif f < 743:                                   # the receipt
        d = 7.0; cz = 2.2; cam = (-.4, d, cz); show = True; look = GOLD
        n = 0 if f < 553 else 1 if f < 610 else 2 if f < 666 else 3 if f < 708 else 4
        last = {0: 551, 1: 553, 2: 610, 3: 666, 4: 708}[n]
        bump = 1 + .05*math.sin(math.pi*clamp((f-last)/8))
        dd = 5.0; w = 790*dd/FOCAL*bump*(pop(f, 551, 7) if f < 560 else 1)
        sprite(o, 'receipt', f'receipt{n}', (-.4, dd-d, screen_z(850, dd, cz)), w+.001, rot=1.5*math.sin(f/19))
    elif f < 833:                                   # wala akong pera
        x = -.5; d = lerp(7.5, 7.2, ease(f, 743, 800)); cam = (x, d, 1.24)
        hop = .12*math.sin(math.pi*clamp((f-745)/12)); shake = .012*math.sin(f*2.3)
        char(o, 'jepoy', f, x+shake, arms='cheek', face='shock', z=hop)
    elif f < 914:                                   # paa mo na lang
        look = DARK; d = lerp(6.6, 5.7, ease(f, 833, 905)); cam = (.71, d, .96)
        char(o, 'nuno', f, .66, arms='pointR' if f >= 857 else 'hold', face='happy' if f >= 895 else 'smug', y=-.12)
    elif f < 1027:                                  # kinabukasan
        look = DAWN; x = -.02; cam = (-.08, lerp(10.3, 9.9, ease(f, 914, 1027)), 1.72)
        if f < 948: char(o, 'jepoy', f, x, arms='up', face='happy', z=.04*math.sin(f/5))
        else:
            boom = f < 962; sh = .06*math.sin(f*2.7) if boom else 0; cam = (-.08+sh, cam[1], cam[2])
            char(o, 'jepoy', f, x, arms='cheek', face='shock', legs='swollen')
            foot(o, x, f, pop(f, 948, 10))
            if f >= 968:
                drop = 1.4*(1-ease(f, 968, 977))
                sprite(o, 'langka', 'langka', (-.80, -.05, .34+drop), .80, anchor=(320, 250))
    elif f < 1133:                                  # mag-tabi-tabi po
        look = DAY; x = .08; cam = (-.05, lerp(10.3, 10.0, ease(f, 1027, 1133)), 1.72)
        char(o, 'jepoy', f, x, arms='sigh', face='sad', legs='swollen'); foot(o, x, f, 1)
        nod = -.05*abs(math.sin(f/7)) if f > 1095 else 0
        char(o, 'nuno', f, -.82, arms='hip', face='smug', y=-.12, z=nod)
    else:                                           # mag-GCash
        d = lerp(6.9, 6.5, ease(f, 1133, 1150)); x = .45; cam = (x+.3, d, 1.04); look = GOLD
        hop = .14*math.sin(math.pi*clamp((f-1150)/12))
        char(o, 'nuno', f, x, arms='pointR', face='happy', y=-.12, z=hop)
        held(o, 'nuno', x, 'sign', (900,630), (260,590), z=hop, k=pop(f, 1134), y=-.12)
    o = [(a, b, (x, y, z+.055), c, d_, e) for a, b, (x, y, z), c, d_, e in o]   # keep soles above the ground and path
    return look, cam, o, show

def foot(o, x, f, grow):
    """swollen right foot: ankle sits at the end of the short leg, sole on the ground"""
    s = HJ/1600; k = .75*max(.05, grow)*(1 + .035*max(0, math.sin(f/3.2)))
    o.append(('foot', 'foot', (x+(505-370)*s, -.03, (1563-1582)*s), s*k, (105, 448), 0))

# ---------------- Blender
_cards, _cam = {}, None

def _card(slot, img, anchor):
    import bpy
    tex_img = bpy.data.images.load(os.path.join(ART, img + '.png'), check_existing=True)
    W, H = tex_img.size; ax, ay = anchor
    me = bpy.data.meshes.new(slot+img)
    me.from_pydata([(-ax, 0, ay-H), (W-ax, 0, ay-H), (W-ax, 0, ay), (-ax, 0, ay)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    m = bpy.data.materials.new(slot+img); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = tex_img; tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); me.materials.append(m)
    o = bpy.data.objects.new(slot+img, me); bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    return o

def setup():
    global _cam
    import toon
    from sets import stage
    mats = {k: toon.mat(k, v, glow=.15 if k == 'white' else 0) for k, v in world.C.items()}
    for p in world.SET:
        if p[0] == 'ball': toon.ball(p[1], p[2], mats[p[3]], line=p[4])
        elif p[0] == 'box': toon.box(p[1], p[2], mats[p[3]], line=p[4])
        else: toon.cone(p[1], p[2], p[3], p[4], mats[p[5]], line=p[6], verts=p[7])
    _cam = stage()
    for f in range(TOTAL):
        for slot, img, pos, s, anchor, rot in state(f)[2]:
            key = (slot, img, anchor)
            if key not in _cards: _cards[key] = _card(slot, img, anchor)

def pose(f):
    import bpy
    from toon import lin
    (sky, amb, sun), (cx, d, cz), sprites, _ = state(f)
    for o in _cards.values(): o.hide_render = True
    for slot, img, pos, s, anchor, rot in sprites:
        o = _cards[(slot, img, anchor)]; o.hide_render = False
        o.location = pos; o.scale = (s, 1, s); o.rotation_euler = (0, math.radians(rot), 0)
    bg = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
    bg[0].inputs['Color'].default_value = lin(sky); bg[1].inputs['Strength'].default_value = amb
    bpy.data.lights['sun'].energy = sun
    _cam.location = (cx, -d, cz); _cam.rotation_euler = (math.radians(89), 0, 0)
