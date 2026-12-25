"""Tiktik, Lakasan Mo!  A faint tik-tik means it is near. 9:16, 30 fps, timed to voice.mp3."""
import math, os, random
import bpy
from mathutils import Vector
from toon import mat, ball, box, cone, pivot, lin, S
from env import ENV

TOTAL = 973
HERE = os.path.dirname(os.path.abspath(__file__))
C, imgs = {}, {}
G = {}

def img(n):
    if n not in imgs: imgs[n] = bpy.data.images.load(f'{HERE}/art/{n}.png')
    return imgs[n]

def card(tag, first, w, h):
    """Unlit cutout with a tint (for night colour)."""
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.scale = (w, h, 1)
    m = bpy.data.materials.new(tag); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img(first); tex.extension = 'CLIP'
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
    nt.links.new(tex.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color'])
    nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    o.visible_shadow = False
    C[tag] = (o, tex, mul, w, h)
    return o

def show(o, v):
    o.hide_render = not v
    for k in o.children: show(k, v)

def night_world():
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    wo = nt.nodes.new('ShaderNodeOutputWorld'); mix = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath')
    sky = nt.nodes.new('ShaderNodeBackground'); sky.inputs['Color'].default_value = lin((26,32,78))
    amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs['Color'].default_value = lin((120,135,200)); amb.inputs['Strength'].default_value = .9
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); nt.links.new(amb.outputs[0], mix.inputs[1])
    nt.links.new(sky.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], wo.inputs['Surface'])
    sun = bpy.data.lights.new('moonlight', 'SUN'); sun.energy = 1.5; sun.color = (.6,.72,1); sun.angle = .1
    so = bpy.data.objects.new('moonlight', sun); S.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(30))
    G['sun'] = sun
    cam = bpy.data.cameras.new('c'); cam.lens = 66; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
    co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co; G['cam'] = co

def backyard():
    ground = mat('ground', (96,82,70)); stone = mat('stone', (130,128,140))
    wall = mat('wall', (88,150,150)); trim = mat('trim', (225,215,190)); roof = mat('roof', (150,70,52))
    wood = mat('wood', (130,84,50)); bamboo = mat('bamboo', (150,146,78)); inside = mat('inside', (255,196,92), glow=.75)
    leaf = mat('leaf', (56,122,70)); leaf2 = mat('leaf2', (40,98,62)); trunk = mat('trunk', (110,120,62))
    moon = mat('moon', (255,244,200), glow=1.1); star = mat('star', (255,255,235), glow=1.4)
    box((0,8,-.1), (40,30,.2), ground, line=0)
    # house wall, roof, window
    box((-2.15,1.95,1.75), (3.8,1.0,3.5), wall)
    box((-2.1,1.75,3.62), (4.25,1.55,.2), roof)
    for i in range(14): box((-4.1+i*.31,1.75,3.75), (.09,1.6,.08), roof, line=.012)
    box((-1.0,1.43,2.36), (1.22,.04,1.28), inside, line=0)
    for x in (-1.66,-.34): box((x,1.40,2.36), (.1,.12,1.44), trim)
    box((-1.0,1.40,3.04), (1.42,.12,.1), trim); box((-1.0,1.20,1.69), (1.56,.34,.12), trim)
    G['shutters'] = []
    for side in (-1, 1):
        pv = pivot((-1.0+side*.61, 1.34, 2.36))
        box((-1.0+side*.305,1.34,2.36), (.6,.05,1.26), wood, parent=pv)
        for k in range(5): box((-1.0+side*.305,1.30,1.9+k*.23), (.48,.03,.05), trim, parent=pv, line=.008)
        G['shutters'].append((side, pv))
    for i in range(8): box((-3.9+i*.5,1.43,.45), (.03,.03,.8), trim, line=0)
    # porch bulb
    cone((-.28,1.3,3.45), (-.28,1.3,3.25), .015, .015, wood, line=0)
    ball((-.28,1.3,3.17), (.08,.08,.1), mat('bulb', (255,214,120), glow=3), line=.008)
    lp = bpy.data.lights.new('lamp', 'POINT'); lp.energy = 45; lp.color = (1,.68,.34); lp.shadow_soft_size = .25
    lo = bpy.data.objects.new('lamp', lp); S.collection.objects.link(lo); lo.location = (-.28,.85,3.05); G['lamp'] = lp
    # bamboo fence
    for i in range(30):
        x = -.4+i*.2; cone((x,3.7,0), (x,3.7,1.05+.12*(i%3)), .06, .055, bamboo, line=.014, verts=12)
    box((2.4,3.62,.75), (6.0,.06,.09), wood); box((2.4,3.62,.35), (6.0,.06,.09), wood)
    # banana plants
    random.seed(7)
    for bx, by, h, m in ((1.55,2.7,2.5,leaf), (2.6,4.2,3.2,leaf2), (.75,4.6,2.7,leaf2), (-.1,6.5,3.3,leaf2)):
        cone((bx,by,0), (bx,by,h), .16, .09, trunk)
        for k in range(8):
            an = -.5 + k*(math.pi+1.0)/7 + random.uniform(-.15,.15); r = .72
            o = ball((bx+r*math.cos(an), by+random.uniform(-.2,.2), h+r*math.sin(an)*.8), (.8,.07,.23), m, line=.016)
            o.rotation_euler = (0, -an + .28*math.cos(an), 0)
    for x, y, r in ((-1.9,.9,.13), (1.55,.8,.1), (1.8,1.6,.17), (-.55,2.0,.11), (.4,2.8,.14)):
        ball((x,y,r*.5), (r*1.3,r,r*.7), stone, line=.014)
    # sky
    ball((1.75,14,6.3), (.72,.1,.72), moon, line=0)
    for dx, dz, r in ((-.2,.15,.14), (.22,-.2,.1), (.1,.3,.07)):
        ball((1.75+dx,13.9,6.3+dz), (r,.02,r), mat('crater', (222,208,165), glow=.8), line=0)
    for i in range(70):
        ball((random.uniform(-7,7), 16, random.uniform(2.5,11)), (.025,.025,.025), star, line=0)
    # eyes hiding in the leaves
    em = mat('eyeglow', (255,214,40), glow=4)
    G['eyes'] = [ball((x,2.35,2.42), (.075,.03,.05), em, line=0) for x in (.93, 1.17)]

def shadow(tag):
    m = bpy.data.materials.new('sh'+tag); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.008,0.006,0.012,1); b.inputs['Specular IOR Level'].default_value = 0
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=1, fill_type='NGON'); o = bpy.context.object
    o.scale = (.46,.2,1); o.data.materials.append(m); return o

def setup():
    backyard(); night_world()
    card('jun', 'j_idle', 2.6*800/1400, 2.6); card('paos', 't_lurk', 2.75*800/1400, 2.75)
    card('lola', 'l_idle', 1.35, 1.35)
    for t, n in (('w1','w_tik1'), ('w2','w_tik2'), ('w3','w_tik3')): card(t, n, 1.25, 1.25*420/800)
    for t in ('s1','s2','s3','s4'): card(t, 'w_small', 1.3, 1.3*420/800)
    card('dots', 'w_dots', 1.2, .63); card('quest', 'w_quest', 1.0, .53); card('candy', 'candy', .34, .255)
    G['jsh'] = shadow('j'); G['psh'] = shadow('p')
    G['dust'] = [ball((0,0,-3), (.1,.1,.08), mat(f'dust{i}', (205,196,185), glow=.35), line=0) for i in range(5)]

# ---------------- helpers ----------------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(f, a, b): t = clamp((f-a)/(b-a)); return t*t*(3-2*t)
def pop(f, a, d=6):
    t = clamp((f-a)/d); return 0 if f < a else 1 + 2.2*(t-1)**3 + 1.2*(t-1)**2
def loud(f, th=.16): return ENV[min(f, len(ENV)-1)] > th
def flap(f, a, b): return a <= f < b and loud(f) and (f//3) % 2 == 0

def person(tag, state, x, y, feet=0, tint=(1,1,1), lean=0, sq=1, flip=False, height=None):
    o, tex, mul, w, h = C[tag]
    show(o, True); tex.image = img(state)
    off = (660/1400)*h*sq
    o.scale = (-w if flip else w, h*sq, 1)
    o.rotation_euler = (math.pi/2, lean, 0)
    o.location = (x + math.sin(lean)*off, y, feet + math.cos(lean)*off)
    mul.inputs[1].default_value = tint

def sprite(tag, x, y, z, s=1.0, rot=0, tint=(1,1,1), state=None):
    o, tex, mul, w, h = C[tag]
    if s <= 0: return
    show(o, True)
    if state: tex.image = img(state)
    o.scale = (w*s, h*s, 1); o.location = (x, y, z); o.rotation_euler = (math.pi/2, rot, 0); mul.inputs[1].default_value = tint

def camera(tx, tz, d, f=0, shake=0):
    c = G['cam']
    sx = shake*math.sin(f*2.9); sz = shake*math.cos(f*3.7)
    c.location = (tx+sx, -d, tz+sz); c.rotation_euler = (math.pi/2, 0, 0)

NIGHT, DIM, COLD = (.86,.87,.98), (.5,.56,.85), (.68,.72,.95)

def lola_window(f, state, opened):
    for side, pv in G['shutters']: pv.rotation_euler = (0, 0, side*math.radians(168)*opened)
    if opened > .45:
        k = ease(f, 250, 266)
        bob = .025*(1 if flap(f, 248, 973) else 0)
        sprite('lola', -1.0, 1.22, 1.75 + .675 - .35*(1-k) + bob, 1, 0, (.98,.94,.92), state)
        C['lola'][0].location.z = max(C['lola'][0].location.z, 1.75+.675-.02)

def pose(f):
    for o, *_ in C.values(): show(o, False)
    for o in G['eyes'] + G['dust']: show(o, False)
    for o in (G['jsh'], G['psh']): show(o, False)
    for side, pv in G['shutters']: pv.rotation_euler = (0, 0, 0)
    G['lamp'].energy = 45; G['sun'].energy = 1.5

    def jun(state, x=.2, y=0, **kw):
        kw.setdefault('tint', NIGHT); person('jun', state, x, y, **kw)
        show(G['jsh'], True); G['jsh'].location = (x, y+.05, .012)
    def paos(state, x, y, **kw):
        kw.setdefault('tint', NIGHT); person('paos', state, x, y, **kw)
        show(G['psh'], True); G['psh'].location = (x, y+.05, .014)
    breathe = 1 + .008*math.sin(f/9)

    if f < 101:                                   # 1. night, Jun-jun on guard
        camera(.0, 1.66, 11.2 - 1.0*ease(f, 0, 101))
        st = 'j_blink' if f in range(30, 34) else 'j_idle'
        hop = 0; lean = 0
        if f >= 55: st = 'j_listen'; lean = .07*ease(f, 55, 66)
        jun(st, .25, sq=breathe, lean=lean, feet=hop)
    elif f < 137:                                 # 2. TIK! TIK! TIK!
        hits = (104, 113, 121)
        sh = max([.05*(1-(f-h)/7) for h in hits if 0 <= f-h < 7] or [0])
        camera(.15, 1.62, 10.0, f, sh)
        hop = max([.22*math.sin(math.pi*(f-h)/8) for h in hits if 0 <= f-h < 8] or [0])
        jun('j_alert' if f >= 104 else 'j_listen', .2, feet=hop, sq=1 + hop*.15)
        for tag, h, x, z, r in (('w1',104,-.5,2.68,-.05), ('w2',113,.65,2.98,.08), ('w3',121,-.1,3.38,0)):
            sprite(tag, x, -.1, z, pop(f, h), r)
    elif f < 244:                                 # 3. "Ang lakas! Buti na lang, malayo pa."
        camera(.2, 1.22, 7.8 - .5*ease(f, 137, 244))
        talking = flap(f, 139, 180) or flap(f, 188, 237)
        giggle = .03*abs(math.sin(f*.8)) if 139 <= f < 156 else 0
        jun('j_smug_talk' if talking else 'j_smug', .2, feet=giggle, lean=-.06*ease(f, 188, 205), sq=breathe)
    elif f < 413:                                 # 4. Lola at the window
        camera(-.92, 2.18, 6.3 - .9*ease(f, 320, 400))
        opened = ease(f, 247, 258)
        talking = flap(f, 282, 395)
        if f < 280: st = 'l_idle'
        else: st = 'l_point_talk' if talking else 'l_point'
        lola_window(f, st, opened)
    elif f < 452:                                 # 5. tik... tik...
        camera(.3, 1.4, 8.8 - .5*ease(f, 413, 452))
        G['lamp'].energy = 45 if (f//2) % 5 else 18
        jun('j_listen' if f < 436 else 'j_scared', .2, tint=COLD, lean=-.05 if f >= 436 else .06)
        sprite('s1', -.5, -.1, 2.7 + .1*ease(f, 415, 440), pop(f, 415)*1.6, tint=(1,1,1))
        sprite('s2', .72, -.1, 2.8 + .1*ease(f, 436, 452), pop(f, 436)*1.25)
        if f >= 440:
            for o in G['eyes']: show(o, True)
    elif f < 588:                                 # 6. "Lakasan mo pa, please!"
        camera(.2, 1.18, 7.6 - .35*ease(f, 484, 588), f, .012 if f >= 484 else 0)
        if f < 482: jun('j_scared', .2, tint=COLD, feet=.16*math.sin(math.pi*clamp((f-454)/10)))
        else:
            talking = loud(f)
            st = 'j_beg' if (f//6) % 2 == 0 and talking else 'j_beg_b'
            jun(st, .2 + .02*math.sin(f*1.9), tint=COLD, lean=.07*math.sin(f/6), sq=1 + .03*(1 if talking else 0))
        for i, (tag, a, x, z) in enumerate((('s1',460,-.45,2.4), ('s2',498,.82,2.45), ('s3',532,-.3,2.55), ('s4',560,.65,2.55))):
            if a <= f < a+40: sprite(tag, x, -.1, z + .001*(f-a), pop(f, a)*(1.35 - .25*i), tint=(1,1,1))
        if f < 484 or 540 <= f:
            for o in G['eyes']: show(o, True)
    elif f < 710:                                 # 7. silence... then a tap
        k = ease(f, 588, 640)
        G['lamp'].energy = 45*(1-k) + 6 + (20 if f in (600,601,607,608,609) else 0); G['sun'].energy = 1.5 - .7*k
        camera(.62, 1.4, 10.4 - 1.0*ease(f, 600, 710))
        tint = tuple(COLD[i] + (DIM[i]-COLD[i])*k for i in range(3))
        tap = 1 if f >= 678 else 0
        jolt = .2*math.sin(math.pi*clamp((f-678)/9))
        st = 'j_jolt' if f >= 678 else 'j_scared'
        if 622 <= f < 626: st = 'j_blink'
        jun(st, .15, tint=tint, feet=jolt, sq=1 + .006*math.sin(f/3))
        if f >= 636:
            x = 2.9 - 1.75*ease(f, 636, 672)
            state = 't_reach' if f >= 664 else 't_lurk'
            float_ = .05*math.sin(f/8)*(1-tap)
            paos(state, x, -.06, feet=float_, tint=tuple(t*.85 for t in tint))
        if 598 <= f < 650: sprite('dots', .15, -.1, 2.75, pop(f, 598)*1.8)
    elif f < 845:                                 # 8. "Kuya... sorry, paos ako. May menthol candy ka?"
        camera(.66, 1.4, 9.3 - .4*ease(f, 710, 845))
        G['lamp'].energy = 30
        if f < 736: st = 't_talk' if flap(f, 712, 732) else 't_throat'
        elif f < 790: st = 't_talk' if flap(f, 738, 780) else 't_throat'
        else: st = 't_talk' if flap(f, 793, 833) else 't_shy'
        paos(st, 1.18, -.06, tint=NIGHT, lean=-.05 + .02*math.sin(f/11))
        js = 'j_scared' if f < 800 else ('j_blink' if f < 812 else 'j_listen')
        jun(js, .1, tint=NIGHT, lean=-.06*(1-ease(f, 760, 810)))
    elif f < 911:                                 # 9. "Lola, paos lang pala!"
        camera(.66, 1.4, 8.9)
        jun('j_relief_talk' if flap(f, 852, 903) else 'j_relief', .1, feet=.04*abs(math.sin(f*.5)) if f > 876 else 0)
        got = f >= 874
        paos('t_candy' if got else 't_shy', 1.18, -.06, feet=.12*math.sin(math.pi*clamp((f-874)/10)))
        if 854 <= f < 874:
            t = (f-854)/20
            sprite('candy', .42 + .67*t, -.2, 1.15 + .9*math.sin(math.pi*t) , 1, t*7)
    elif f < 938:                                 # 10a. "Aswang pa rin 'yan!"
        camera(-.92, 2.18, 5.5 - .5*ease(f, 911, 938), f, .02)
        lola_window(f, 'l_yell' if (f//4) % 2 else 'l_yell_b', 1)
    else:                                         # 10b. TAKBO!
        camera(.07, 1.9, 12.3)
        for side, pv in G['shutters']: pv.rotation_euler = (0, 0, side*math.radians(168))
        sprite('lola', -1.0, 1.22, 2.42, 1, 0, (.98,.94,.92), 'l_yell' if (f//4) % 2 and f < 958 else 'l_idle')
        if f < 962:
            t = clamp((f-942)/20)
            if f < 942: jun('j_alert', .1, sq=.92)
            else:
                x = .1 - 2.7*t*t - .3*t
                jun('j_run0' if (f//3) % 2 else 'j_run1', x, -.1, feet=.08*abs(math.sin(f)), flip=True, lean=-.14)
                for i, o in enumerate(G['dust']):
                    a = f - (944 + i*3)
                    if 0 <= a < 12:
                        show(o, True); px = .1 - 2.7*((944+i*3-942)/20)**2
                        o.location = (px + .2, -.05, .1 + .012*a); o.scale = (1+a*.12,)*3
        paos('t_huh' if f >= 948 else 't_candy', .86, -.06)
        if f >= 956: sprite('quest', .86, -.2, 2.75, pop(f, 956))
