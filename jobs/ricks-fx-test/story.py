"""8 s test of Rick's effects: dust, speed lines, pow, crack, petals."""
import math, os, random
import bpy
import sets, rig, camera, life, look, toon
HERE = os.path.dirname(os.path.abspath(__file__))
TOTAL = 240
BEATS = [(0, 0, (0, 10.6, 1.6), (0, 9.8, 1.6), 0),
         (75, 8, (.9, 6.4, 2.0), (.9, 6.0, 2.0), -4),
         (135, 8, (0, 10.0, 1.6), (0, 9.6, 1.6), 0),
         (190, 4, (1.05, 6.6, 1.95), (1.05, 6.1, 1.95), 3)]
C = camera.Camera(BEATS, [(147, .12, 18)], total=TOTAL)
chars, FX, PETALS = [], {}, []

def card(name, h, tag):
    path = f'{HERE}/art/{name}.png'
    o, _ = rig._card(tag, path, h*1600/600, (300, 1300), 0, W=600)
    s = h/600
    for i, v in enumerate(((-300, -300), (300, -300), (300, 300), (-300, 300))):
        o.data.vertices[i].co = (v[0]*s, 0, v[1]*s)
    return o

def setup():
    global cam
    cam = sets.stage(); look.setup(0)
    ground = toon.mat('ground', (196, 160, 120)); wall = toon.mat('wall', (92, 128, 150))
    wood = toon.mat('wood', (130, 84, 56)); lamp = toon.mat('lamp', (255, 214, 120), .5, 1.5)
    toon.box((0, 2, -.1), (30, 16, .2), ground, line=0)
    toon.box((0, 3.4, 1.7), (14, .2, 3.4), wall)
    for x in (-2.6, 0, 2.6):
        toon.box((x, 3.25, 1.7), (.16, .1, 3.4), wood)
        toon.ball((x + 1.3, 3.1, 2.7), (.17, .17, .22), lamp)
    chars[:] = [rig.Char('intern', -.65, H=2.6), rig.Char('nurse', .8, H=2.6, facing=-1)]
    a, b = chars
    a.walk(0, -2.5, -.65); a.arms(140, 'point'); a.talk(142, 170); a.face(200, 'happy')
    b.face(80, 'sus'); b.face(147, 'shock'); b.arms(147, 'cheek'); b.hop(147); b.face(196, 'happy'); b.arms(196, 'up')
    life.shadows(chars)
    for i in range(4): FX[f'dust{i}'] = card('dust', .6, f'dust{i}')
    for n, h in (('pow', 1.1), ('crack', .9), ('lines', 1.7)): FX[n] = card(n, h, n)
    rnd = random.Random(5)
    for i in range(22):
        PETALS.append((card('petal', .16, f'petal{i}'), rnd.uniform(-1.6, 2.0), rnd.uniform(-.8, .8), rnd.uniform(2.2, 4.6), rnd.uniform(0, 6)))

def show(o, on, loc=None, s=1.0, rot=0.0):
    o.hide_render = not on
    if on: o.location, o.scale, o.rotation_euler = loc, (s, s, s), (0, rot, 0)

def pose(f):
    for i, ch in enumerate(chars):
        ch.pose(f); life.liven(ch, f, i)
    a = chars[0]; moving = any(s <= f < e for s, e, _, _ in a.walks)
    for i in range(4):
        born = (f//8 - i)*8; t = f - born
        x = a.body[0].location.x
        show(FX[f'dust{i}'], moving and born >= 0 and t < 24, (x - .25 - t*.012, -.05, .14 + t*.006), .4 + t*.03)
    show(FX['pow'], 147 <= f < 162, (.1, -.3, 1.7), (.5, 1.2, 1.0)[min(2, (f - 147)//2)] if f >= 147 else 1)
    show(FX['crack'], 147 <= f < 180, (.75, -.25, 2.9))
    show(FX['lines'], 147 <= f < 165, (.8, .1, 2.05), 1 + .06*((f//2) % 2))
    for o, x, y, z, ph in PETALS:
        t = f - 196
        show(o, t >= 0, (x + .18*math.sin(t*.09 + ph), y, z - max(0, t)*.04), 1, math.sin(t*.12 + ph))
    look.apply()
    C.apply(cam, f)
