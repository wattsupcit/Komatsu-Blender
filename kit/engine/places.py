"""More sets. Each builds around x = ox, so several places can live in one file and the camera jumps between them."""
import math
from toon import *

def _floor(ox, color, n): box((ox, 8, -.1), (40, 30, .2), mat(n, color), line=0)

def beach(ox):
    _floor(ox, (238,206,142), 'sand')
    sea = mat('sea', (40,150,190)); foam = mat('foam', (235,248,250)); wood = mat('bwood', (150,95,55))
    box((ox, 16, .03), (40, 18, .04), sea, line=0); box((ox, 7.0, .05), (40, .25, .04), foam, line=0)
    ball((ox+1.5, 18, 2.2), (1.5,.2,1.5), mat('sun', (255,170,70), glow=.9), )
    cone((ox-2.3,4.5,0), (ox-1.7,4.5,3.9), .2, .12, wood)
    leaf = mat('pleaf', (60,140,70))
    for k in range(7):
        a = k*2*math.pi/7
        o = ball((ox-1.7+.85*math.cos(a), 4.5, 3.9+.4*math.sin(a)), (.95,.12,.2), leaf); o.rotation_euler = (0, -a, 0)
    hull = mat('hull', (205,70,55))
    box((ox+1.6, 6.0, .35), (2.2,.8,.45), hull); cone((ox+1.6,6,.5), (ox+1.6,6,2.6), .05, .05, wood)
    cone((ox+2.15,6,1.0), (ox+2.15,6,2.4), .55, .02, foam, verts=4)
    for x, y in ((-1.6,1.8), (2.0,2.6), (.3,3.5)): ball((ox+x, y, .08), (.16,.14,.1), mat('shell', (245,150,150)))

def classroom(ox):
    _floor(ox, (168,122,82), 'cfloor')
    wall = mat('cwall', (244,226,180)); frame = mat('cframe', (140,92,52)); board = mat('board', (46,100,76)); chalk = mat('chalk', (240,244,235))
    box((ox, 6.2, 3.0), (12, .2, 6.0), wall, line=0)
    box((ox, 6.0, 2.7), (3.9, .1, 2.0), frame); box((ox, 5.9, 2.7), (3.6, .1, 1.75), board, line=0)
    for z, x0, x1 in ((3.2,-1.4,.6), (2.8,-1.4,1.3), (2.4,-1.4,.1)): stroke([(ox+x0,5.8,z), (ox+x1,5.8,z)], .025, chalk)
    for x in (-1.7, 0, 1.7):
        box((ox+x, 3.6, .8), (1.1,.6,.1), frame)
        for s in (-.45,.45): box((ox+x+s, 3.6, .4), (.08,.08,.8), frame)
    ball((ox+1.7, 3.5, 1.02), (.17,.17,.17), mat('apple', (215,55,55)))
    ball((ox+2.0, 5.9, 4.4), (.45,.08,.45), chalk)

def night_city(ox):
    _floor(ox, (62,62,78), 'road')
    for i, (x, w, h, c) in enumerate(((-2.9,1.9,5.4,(70,80,130)), (-.8,1.7,3.8,(98,70,125)), (1.1,1.6,6.0,(55,95,120)), (3.0,1.8,4.4,(120,70,100)))):
        box((ox+x, 7.5, h/2), (w, 1.0, h), mat(f'bld{i}', c))
        win = mat(f'win{i}', (255,214,110), glow=.9)
        for r in range(int(h/.8)-1):
            for k in (-.4, .1, .5):
                if (r*3 + int((k+.4)*5) + i) % 4: box((ox+x+k*w*.7, 6.95, .9+r*.8), (.22,.04,.34), win, line=0)
    ball((ox+1.6, 14, 8.2), (.8,.1,.8), mat('moon', (250,244,210), glow=1.0))
    pole = mat('pole', (40,40,52)); cone((ox-2.0,3.2,0), (ox-2.0,3.2,3.4), .07, .07, pole)
    ball((ox-2.0,3.2,3.55), (.24,.24,.24), mat('lamp', (255,225,140), glow=1.0))
    for x in (-2.4,-.8,.8,2.4): box((ox+x, 1.9, .01), (.8,.18,.02), mat('lane', (240,210,90)), line=0)
