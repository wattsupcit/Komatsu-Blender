"""Both places, built for this story only: Bebang's nipa hut (x=0) and Marites' night yard (x=30)."""
import math, random
from toon import *
R = random.Random(11)

def build():
    wood = mat('wood', (116, 76, 44)); wood2 = mat('wood2', (86, 54, 34)); bam = mat('bam', (168, 128, 66))
    bam2 = mat('bam2', (142, 104, 52)); thatch = mat('thatch', (150, 118, 60)); sky = mat('nsky', (30, 42, 92), glow=.5)
    moon = mat('moon', (255, 240, 190), glow=1.2); wax = mat('wax', (240, 230, 205), glow=.2); flame = mat('flame', (255, 170, 50), glow=3.0)
    clay = mat('clay', (150, 80, 55)); herb = mat('herb', (84, 112, 62)); leaf = mat('leaf', (40, 110, 70)); leaf2 = mat('leaf2', (30, 86, 62))
    ground = mat('ground', (78, 66, 60)); wall = mat('wall', (90, 150, 150)); trim = mat('trim', (226, 214, 180)); black = mat('spk', (30, 28, 40))
    pink = mat('vk', (190, 45, 90)); screen = mat('scr', (110, 210, 255), glow=1.4)
    # ---- hut
    box((0, -3.5, -.15), (14, 16, .3), wood)
    for i in range(-7, 8): box((i*.9, -3.5, .006), (.03, 16, .01), wood2, line=0)
    for i in range(34):
        x = -5.6 + i*.34
        cone((x, 2.2, 0), (x, 2.2, 5.4), .165, .165, bam if i % 2 else bam2, line=.012, verts=12)
    for z in (.9, 2.9): box((0, 2.0, z), (12, .08, .12), wood2)
    box((-1.15, 1.98, 3.15), (1.35, .1, 1.35), wood2); box((-1.15, 1.9, 3.15), (1.15, .06, 1.15), sky, line=0)
    ball((-.92, 1.84, 3.38), (.24, .03, .24), moon, line=0)
    box((-1.15, 1.82, 3.15), (.07, .05, 1.2), wood2, line=0); box((-1.15, 1.82, 3.15), (1.2, .05, .07), wood2, line=0)
    for i in range(70):
        x = -5 + i*.145; cone((x, 1.75, 5.0), (x+R.uniform(-.1, .1), 1.55, 4.25+R.uniform(-.2, .2)), .12, .005, thatch, line=.008, verts=6)
    for x in (.45, .7, .95, 1.6):                       # hanging herbs
        stroke([(x, 1.7, 4.5), (x, 1.7, 3.8)], .012, wood2)
        for k in range(7): ball((x+R.uniform(-.09, .09), 1.7, 3.75-R.random()*.35), (.06, .04, .13), herb, line=.01)
    box((1.25, 1.75, 2.35), (1.5, .4, .08), wood2)
    for x, r in ((.75, .2), (1.2, .15), (1.65, .23)): ball((x, 1.75, 2.39+r), (r, r*.8, r), clay); cone((x, 1.75, 2.39+r*1.7), (x, 1.75, 2.39+r*2.3), r*.5, r*.6, clay)
    box((.78, -.25, .9), (.95, .6, .1), wood)             # doll table
    for x in (.4, 1.16):
        for y in (-.48, -.02): box((x, y, .43), (.09, .09, .86), wood2)
    for x, y, h in ((-1.45, .6, .8), (-1.18, .3, .5), (1.4, .5, .65), (1.62, .9, .95)):
        cone((x, y, 0), (x, y, h), .08, .08, wax); ball((x, y, h+.13), (.045, .045, .11), flame, line=0)
        l = bpy.data.lights.new('c', 'POINT'); l.color = (1, .55, .2); l.energy = 26; l.shadow_soft_size = .3
        o = bpy.data.objects.new('c', l); S.collection.objects.link(o); o.location = (x, y-.25, h+.3)
    # ---- yard
    X = 30
    box((X, -3, -.15), (16, 18, .3), ground)
    box((X+.3, 3.0, 1.5), (4.0, .3, 3.0), wall)
    for k in range(9): box((X+.3, 2.84, .2+k*.33), (4.0, .02, .025), trim, line=0)
    cone((X+.3, 3.0, 2.95), (X+.3, 3.0, 4.2), 3.0, .1, thatch, verts=4)
    box((X+1.3, 2.8, 1.75), (.95, .1, .95), trim); box((X+1.3, 2.72, 1.75), (.75, .05, .75), mat('warm', (255, 200, 100), glow=1.0), line=0)
    ball((X-1.5, 6, 5.0), (.6, .1, .6), moon, line=0)
    for i in range(50):
        x, z = X+R.uniform(-6, 6), R.uniform(3.2, 8.5); ball((x, 7, z), (.025,)*3, moon, line=0)
    for bx, by in ((-2.3, 2.0), (2.7, 1.6), (-3.2, 3.5)):   # banana plants
        cone((X+bx, by, 0), (X+bx, by, 2.0), .14, .1, leaf2)
        for a in range(-70, 90, 35):
            t = math.radians(a); o = ball((X+bx+.65*math.sin(t), by, 2.0+.65*math.cos(t)), (.2, .05, .72), leaf if a % 2 else leaf2)
            o.rotation_euler = (0, t, 0)
    box((X+.82, .1, .65), (.75, .5, 1.3), pink); box((X+.82, -.17, 1.0), (.55, .05, .38), screen, line=0)
    for z in (.45,): ball((X+.82, -.17, z), (.24, .04, .24), black)
    box((X-1.02, .7, .55), (.55, .45, 1.1), black)
    for z, r in ((.35, .19), (.8, .11)): ball((X-1.02, .46, z), (r, .04, r), trim)
    pts = [(X-3+i*.3, 1.4, 3.55-.35*math.sin(math.pi*(i % 7)/7)) for i in range(22)]
    stroke(pts, .012, black)
    cols = [mat(f'bulb{i}', c, glow=2.2) for i, c in enumerate(((255, 90, 90), (255, 215, 70), (90, 220, 150), (100, 170, 255)))]
    for i, p in enumerate(pts[1::2]): ball((p[0], p[1], p[2]-.09), (.065, .065, .085), cols[i % 4], line=0)
    l = bpy.data.lights.new('yl', 'POINT'); l.color = (1, .6, .8); l.energy = 90
    o = bpy.data.objects.new('yl', l); S.collection.objects.link(o); o.location = (X, -1.2, 2.6)
