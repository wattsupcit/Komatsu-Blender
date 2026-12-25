"""Rig test, 8 s: three walk-kit characters walk, talk and react using kit/engine/rig.py."""
import math
from sets import village, stage
from rig import Char

TOTAL = 240
chars, cam = [], None

def setup():
    global cam
    village(); cam = stage()
    a = Char('intern', x=-.85, y=0, H=2.9)
    b = Char('nurse', x=.85, y=.05, H=2.9)
    c = Char('oldtimer', x=0, y=.5, H=2.9)
    a.walk(0, -3.0, -.85); b.walk(8, 3.0, .85); c.walk(150, 3.4, .05)
    a.talk(60, 95).arms(60, 'point').arms(96, 'hang')
    b.face(96, 'sus').arms(96, 'hip')
    b.talk(105, 140).face(141, 'happy').arms(141, 'up').hop(141)
    a.face(141, 'smug').arms(141, 'hip')
    for ch in (a, b):
        ch.face(195, 'shock').arms(195, 'cheek').hop(195)
    c.arms(196, 'hip').talk(198, 232)
    for i, ch in enumerate((a, b, c)): ch.blink(50 + i*11).blink(175 + i*7)
    chars.extend((a, b, c))

def pose(f):
    for ch in chars: ch.pose(f)
    cam.location = (0, -(11.4 - .7*f/TOTAL), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
