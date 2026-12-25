"""New world for this video: probinsya, rice field, sampalok tree, punso. Plain data: Blender and preview both read it."""
import math, random
C = dict(grass=(112,176,72), path=(196,154,104), water=(128,188,190), rice=(160,204,76), rice2=(126,176,60), mount=(96,140,150),
         mount2=(130,170,176), trunk=(118,82,52), leaf=(62,138,66), leaf2=(84,160,70), pod=(150,96,48), soil=(164,104,62), soil2=(188,128,76),
         hole=(60,36,28), nipa=(208,166,82), wall=(176,128,76), bamboo=(204,180,96), rock=(150,146,150), white=(250,250,255),
         pink=(244,130,160), yellow=(255,206,60), hill=(92,156,76))
SET = []
def ball(loc, scale, c, line=.022): SET.append(('ball', loc, scale, c, line))
def cone(a, b, r1, r2, c, line=.022, verts=40): SET.append(('cone', a, b, r1, r2, c, line, verts))
def box(loc, size, c, line=.02): SET.append(('box', loc, size, c, line))
r = random.Random(11)
box((0, 24, -.1), (60, 72, .2), 'grass', 0)
box((-.2, -2, .005), (1.9, 11, .01), 'path', 0)
box((0, 14, .02), (30, 15, .02), 'water', 0)
for i in range(11):
    y = 7.2 + i*1.3; box((0, y, .06), (30, .55, .08), 'rice' if i % 2 else 'rice2', 0)
cone((-6, 34, 0), (-6, 34, 7.5), 9, .8, 'mount2', 0); cone((5, 32, 0), (5, 32, 5.2), 8, .6, 'mount', 0)
for x in (-9, -3, 3, 9): ball((x+r.random(), 24, 0), (4.2, 1.0, 1.3), 'hill', 0)
for x, y, z in ((-3.5, 26, 8.6), (2.8, 28, 9.6), (.2, 30, 7.4)):
    for k, s in ((-1, .7), (0, 1.0), (1, .65)): ball((x+k*.9, y, z+(.2 if k == 0 else 0)), (s, .3, s*.6), 'white', 0)
# sampalok tree
cone((-2.0, 4.2, 0), (-1.75, 4.2, 2.6), .26, .17, 'trunk'); cone((-1.75, 4.2, 2.3), (-.9, 4.2, 3.4), .12, .07, 'trunk')
for x, z, s in ((-2.7, 3.3, .95), (-1.6, 3.9, 1.15), (-.6, 3.6, .8), (-2.1, 4.4, .8), (-1.0, 4.4, .7)):
    ball((x, 3.95+r.random()*.1, z), (s, .5, s*.72), 'leaf' if r.random() < .5 else 'leaf2')
for x, z in ((-2.5, 2.85), (-1.35, 3.05), (-.6, 3.15)):
    for k in range(4): ball((x+k*.045, 3.4, z-k*.09+(k*k)*.012), (.055, .04, .065), 'pod', .012)
# nipa hut
box((3.0, 10, .9), (1.8, 1.4, 1.2), 'wall'); box((2.7, 9.27, .75), (.45, .06, .85), 'hole', 0)
cone((3.0, 10, 1.45), (3.0, 10, 2.85), 1.65, .06, 'nipa')
for x in (2.25, 3.75): cone((x, 9.4, 0), (x, 9.4, .35), .08, .08, 'trunk')
# bamboo fence
for i in range(9):
    x = 1.55 + i*.34; cone((x, 3.2, 0), (x, 3.2, .85), .055, .05, 'bamboo', .012)
box((2.9, 3.14, .6), (2.9, .07, .09), 'bamboo', .012)
# punso (the nuno's mound), right of centre
PX, PY = .78, .55
cone((PX, PY, 0), (PX-.03, PY, .72), .46, .11, 'soil'); ball((PX-.03, PY, .72), (.14, .12, .12), 'soil')
cone((PX-.22, PY-.08, 0), (PX-.24, PY-.08, .42), .2, .06, 'soil2'); cone((PX+.24, PY-.06, 0), (PX+.26, PY-.06, .32), .17, .05, 'soil2')
ball((PX+.03, PY-.38, .17), (.1, .05, .13), 'hole', 0)
for x, y in ((-1.7, 1.4), (1.85, 1.7), (-2.3, 2.6), (1.5, 3.0), (-1.2, 3.1)):
    for k in range(3): ball((x+(k-1)*.17, y, .1+(.07 if k == 1 else 0)), (.17, .14, .14), 'leaf2', .012)
    ball((x, y-.15, .28), (.05, .04, .05), r.choice(['pink', 'yellow', 'white']), .01)
for x, y in ((-1.0, .9), (1.35, -.2), (-1.5, -.4)): ball((x, y, .04), (.13, .1, .08), 'rock', .012)
