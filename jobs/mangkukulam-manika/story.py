"""Mangkukulam, Mali Ang Manika. Timed to voice.mp3 by its pauses (no SRT)."""
import math, os, random
import bpy
import sets, rig, life, look, camera, fx
from toon import S, lin
import set as place

HERE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 951
rig.ROOT = os.path.join(HERE, 'art', 'chars')
P = os.path.join(HERE, 'art', 'p')

def card(name, size, tag=None):
    o, _ = rig._card(tag or name, f'{P}/{name}.png', size, (300, 300), 0, W=600)
    s = size/600
    for i, v in enumerate(((-300, -300), (300, -300), (300, 300), (-300, 300))):
        o.data.vertices[i].co = (v[0]*s, 0, v[1]*s)
    o.hide_render = True
    return o

def put(o, on, loc=(0, 0, 0), s=1.0, rot=0.0):
    o.hide_render = not on
    if on: o.location, o.scale, o.rotation_euler = loc, (s, s, s), (0, rot, 0)

# (start, whip, (x, distance, height) at start, at end, roll)
BEATS = [(0, 0, (.1, 9.8, 1.8), (.08, 9.2, 1.75), 0),
         (80, 6, (-.55, 7.3, 1.38), (-.55, 7.0, 1.38), 0),
         (131, 1, (30, 11.2, 1.95), (30, 10.4, 1.9), 0),
         (255, 1, (-.55, 7.4, 1.4), (-.55, 7.0, 1.4), 0),
         (290, 8, (.12, 9.8, 1.86), (.12, 9.4, 1.84), 0),
         (418, 6, (-.55, 7.5, 1.4), (-.55, 7.1, 1.4), -2),
         (482, 8, (.12, 9.3, 1.75), (.12, 8.9, 1.75), 0),
         (558, 6, (-.55, 7.3, 1.4), (-.55, 7.0, 1.4), 2),
         (601, 8, (.12, 9.4, 1.8), (.12, 9.0, 1.8), 0),
         (672, 6, (-.55, 7.6, 1.4), (-.55, 7.2, 1.4), 0),
         (750, 6, (0, 12.9, 1.3), (0, 12.5, 1.3), 0),
         (852, 6, (.72, 5.6, 1.55), (.72, 4.9, 1.6), 0),
         (896, 1, (.02, 9.8, 1.8), (-.02, 9.3, 1.8), 0)]
CLOSE = ((80, 131), (255, 290), (418, 482), (558, 601), (672, 750))   # Bebang alone, doll out of shot
SHAKES = [(375, .07, 12), (392, .09, 14), (536, .05, 40), (853, .06, 10), (897, .09, 16)]
C = camera.Camera(BEATS, SHAKES, total=TOTAL)

def setup():
    global cam, B, M, I, E
    cam = sets.stage(); place.build(); look.setup(0)
    bpy.data.lights['fill'].energy = 110
    B = rig.Char('bebang', -.5); M = rig.Char('marites', 29.8)
    B.face(0, 'sus').face(80, 'shock').face(110, 'sus')
    for f in range(80, 131, 12): B.arms(f, 'cheek'); B.arms(f+6, 'hip')
    B.arms(131, 'hang')
    B.face(255, 'sus').arms(255, 'hip').arms(295, 'up').face(320, 'smug').arms(345, 'point')
    B.face(392, 'shock').arms(392, 'up').face(417, 'sus').arms(420, 'cheek').hop(392, .18, 16).hop(420, .2, 10).hop(440, .2, 10)
    B.arms(482, 'point').face(482, 'smug').face(536, 'shock').arms(540, 'cheek').face(558, 'happy')
    for f in range(558, 600, 9): B.hop(f, .14, 9)
    B.arms(601, 'up').face(601, 'smug').face(672, 'shock')
    for f in range(672, 750, 12): B.arms(f, 'cheek'); B.arms(f+6, 'hip')
    B.face(720, 'sus').face(750, 'shock').arms(750, 'up').face(790, 'sus').face(896, 'shock').arms(896, 'cheek').hop(897, .35, 14)
    B.talk(0, 2)
    for f in (30, 270, 350, 500, 620, 800, 920): B.blink(f)
    M.face(0, 'smug').arms(131, 'point').talk(134, 165).talk(170, 205).talk(212, 250)
    for f in range(140, 250, 24): M.hop(f, .16, 12)
    M.arms(160, 'up').arms(190, 'point').arms(220, 'up')
    life.shadows([B, M])
    I = {k: card(n, s, k) for k, n, s in (('doll', 'doll', 1.15), ('dface', 'doll_face', 1.15), ('needle', 'needle', .95), ('feather', 'feather', .9),
                                          ('jar', 'jar', .85), ('mic', 'mic', .55), ('selfie', 'selfie', 1.8), ('burst', 'burst', 2.2))}
    I['notes'] = [card('note', .5, f'note{i}') for i in range(6)]
    I['bugs'] = [card('bug', .42, f'bug{i}') for i in range(10)]
    I['pop'] = card('burst', 1.0, 'hit')
    E = fx.FX()

def turn(ch, theta, height):
    """lay or roll a whole character around its middle"""
    cards = [o for d in (ch.legs, ch.arm, ch.head) for o, _ in d.values()] + [ch.body[0]] + [o for o, _ in ch.cycle]
    mid = 1.35
    for o in cards:
        dx, dz = o.location.x - ch.x, o.location.z - mid
        o.location.x = ch.x + dx*math.cos(theta) + dz*math.sin(theta)
        o.location.z = height - dx*math.sin(theta) + dz*math.cos(theta)
        o.rotation_euler.y += theta

def pose(f):
    B.x = -.5; B.y = -.8 if 750 <= f < 852 else 0.0
    if 672 <= f < 750: B.x += .09*math.sin(f*1.9)
    if 540 <= f < 601: B.x += .06*math.sin(f*1.3)
    if 750 <= f < 852: B.x = -.12 + .14*math.sin((f-750)*.11)
    for i, ch in enumerate((B, M)): ch.pose(f); life.liven(ch, f, i)
    if 750 <= f < 852:
        u = min(1, (f-750)/10); settle = max(0, min(1, (f-800)/14))
        turn(B, u*(-1.45 + .55*math.sin((f-750)*.33)*(1-settle)), 1.35 - u*.75)
    elif 420 <= f < 482: turn(B, .13*math.sin((f-420)*.3), 1.35 + B.body[0].location.z)
    if 852 <= f < 896:
        for d in (B.legs, B.arm, B.head):
            for o, _ in d.values(): o.hide_render = True
        B.body[0].hide_render = True
        for o, _ in B.cycle: o.hide_render = True
    life.BLOBS['bebang'].hide_render = 852 <= f < 896
    C.apply(cam, f)
    look_sky()
    # doll: held on the table, jumps when hit; the photo shows only at the reveal
    close = any(a <= f < b for a, b in CLOSE)
    doll_on = (f < 131 or 255 <= f < 852) and not close
    dz, rot = 1.5, 0.0
    if 255 <= f < 300: dz = 1.5 + .9*max(0, min(1, (f-290)/6))*(f >= 290)
    if f in range(375, 392) or f in range(536, 601): rot = .14*math.sin(f*1.7)
    put(I['doll'], doll_on and f < 815, (.72, -.62, dz), 1.0, rot)
    put(I['dface'], 815 <= f < 896, (.72, -.62, 1.5 + (.12*math.sin(f*.4) if f < 852 else 0)), 1.0 if f < 852 else 1.15, 0)
    # needle into the doll's foot
    u = max(0, min(1, (f-362)/13)); wob = .03*math.sin(f) if 375 <= f < 392 else 0
    put(I['needle'], 345 <= f < 418, (1.4 - .4*u + wob, -.7, 1.55 - .5*u), 1.0, math.pi - .62)
    put(I['feather'], 494 <= f < 601, (1.12 + .12*math.sin(f*.9), -.72, 1.62 + .05*math.cos(f*.9)), 1.0, -.25 + .2*math.sin(f*.9))
    put(I['jar'], 601 <= f < 672, (.95, -.7, 2.55 + .04*math.sin(f*.8)), 1.0, -2.1*max(0, min(1, (f-606)/10)))
    r = random.Random(3)
    for i, o in enumerate(I['bugs']):
        dx, dy, start = r.uniform(-.3, .3), r.uniform(.6, 1.9), 618 + i*5
        if start <= f < start + 14:                     # falling on the doll
            v = (f-start)/14; put(o, True, (.72+dx, -.75, 2.4 - 1.2*v*v), .8, f*.3)
        elif 672 <= f < 852:                            # crawling on Bebang
            bx, bz = B.body[0].location.x, B.body[0].location.z
            flat = 750 <= f
            x = bx + dx*1.3 + (.5*math.sin(f*.13+i) if flat else 0)
            z = (.15 + .1*(i % 3)) if flat else dy + bz + .07*math.sin(f*.3+i)
            put(o, True, (x, -.2, z), .75, .4*math.sin(f*.25+i))
        else: put(o, False)
    put(I['mic'], 131 <= f < 255, (M.body[0].location.x + .5, -.1, 1.3 + M.body[0].location.z), 1.0, -.45)
    for i, o in enumerate(I['notes']):
        on = 134 <= f < 255 or 900 <= f
        k = ((f + i*13) % 72)/72
        if f < 300: base = (M.x - .7 + (i % 3)*.65, 2.0)
        else: base = (-.75 + (i % 3)*.7, 2.7)
        put(o, on, (base[0] + .2*math.sin(k*6+i), -.3, base[1] + 1.5*k), .5 + .5*math.sin(math.pi*k), .25*math.sin(f*.2+i))
    # hit flashes on the doll
    hit = next((h for h in (375, 392, 536, 640, 815) if h <= f < h+9), None)
    put(I['pop'], hit is not None, (.72, -.55, 1.45), .7 + (f-hit)*.09 if hit is not None else 1, .2)
    # the reveal
    v = max(0, min(1, (f-896)/7))
    put(I['burst'], f >= 896, (.4, -.35, 2.3), v*(1 + .05*math.sin(f*.5)), f*.012)
    put(I['selfie'], f >= 896, (.4, -.9, 2.25), .25 + .75*v + .05*math.sin(math.pi*v), .06*math.sin(f*.15))
    E.impact(f, 392, pow_at=(-.75, -.7, .6), head_at=(B.x, -.6, 3.0))

def look_sky():
    sun = bpy.data.lights['sun']; sun.color = (.55, .65, 1.0); sun.energy = 1.1
    bg = [n for n in S.world.node_tree.nodes if n.type == 'BACKGROUND']
    bg[0].inputs['Color'].default_value = lin((16, 22, 54)); bg[1].inputs['Color'].default_value = lin((140, 130, 180)); bg[1].inputs['Strength'].default_value = .5
