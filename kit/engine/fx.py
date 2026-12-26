"""Rick's effects: pow burst, crack, speed lines, dust puffs, falling petals.

In setup():  import fx;  E = fx.FX()           (after sets.stage())
In pose(f):  E.impact(f, 147, pow_at=(x,y,z), head_at=(x,y,z))   burst, crack and lines around a hit
             E.dust(f, ch)                      puffs behind a walking rig.Char
             E.petals(f, 196, centre_x)         falling petals from frame 196
Call every method every frame (also when inactive) so frames render correctly in any order.
One impact, one petal shower per FX(); make another FX() for a second one.
"""
import math, os, random
import rig

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fx_art')

def card(name, h, tag):
    o, _ = rig._card(tag, f'{ART}/{name}.png', h, (300, 300), 0, W=600)
    s = h/600
    for i, v in enumerate(((-300, -300), (300, -300), (300, 300), (-300, 300))):
        o.data.vertices[i].co = (v[0]*s, 0, v[1]*s)
    o.hide_render = True
    return o

def show(o, on, loc=(0, 0, 0), s=1.0, rot=0.0):
    o.hide_render = not on
    if on: o.location, o.scale, o.rotation_euler = loc, (s, s, s), (0, rot, 0)

class FX:
    def __init__(self, seed=5, petals=22):
        self.pow, self.crack, self.lines = card('pow', 1.1, 'fx_pow'), card('crack', .9, 'fx_crack'), card('lines', 1.7, 'fx_lines')
        self.puffs = {}
        r = random.Random(seed)
        self.leaf = [(card('petal', .16, f'fx_petal{i}'), r.uniform(-1.6, 2.0), r.uniform(-.8, .8), r.uniform(2.2, 4.6), r.uniform(0, 6)) for i in range(petals)]

    def impact(self, f, start, pow_at, head_at):
        t = f - start; x, y, z = head_at
        show(self.pow, 0 <= t < 15, pow_at, (.5, 1.2, 1.0)[max(0, min(2, t//2))])
        show(self.crack, 0 <= t < 33, (x - .05, y - .25, z + .85))
        show(self.lines, 0 <= t < 18, (x, y + .1, z), 1 + .06*((f//2) % 2))

    def dust(self, f, ch):
        if ch.name not in self.puffs:
            self.puffs[ch.name] = [card('dust', .6, f'fx_dust_{ch.name}{i}') for i in range(4)]
        walk = next(((a, b, x0, x1) for a, b, x0, x1 in ch.walks if a <= f < b), None)
        x = ch.body[0].location.x
        for i, o in enumerate(self.puffs[ch.name]):
            born = (f//8 - i)*8; t = f - born
            on = walk is not None and born >= walk[0] and t < 24
            back = -1 if walk and walk[3] > walk[2] else 1
            show(o, on, (x + back*(.25 + t*.012), ch.y - .05, .14 + t*.006), .4 + t*.03)

    def petals(self, f, start, cx=0.0):
        t = f - start
        for o, x, y, z, ph in self.leaf:
            show(o, t >= 0, (cx + x + .18*math.sin(t*.09 + ph), y, z - max(0, t)*.04), 1, math.sin(t*.12 + ph))
