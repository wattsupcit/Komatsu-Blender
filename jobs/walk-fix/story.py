"""Walk fix test, 6 s: intern walks in, talks, gets shocked, then happy."""
from sets import village, stage
from rig import Char

TOTAL = 180
c, cam = None, None

def setup():
    global c, cam
    village(); cam = stage()
    c = Char('intern', x=-.4)
    c.walk(0, -3.0, -.4, speed=1.1)
    c.talk(78, 114).face(120, 'shock').hop(120).face(150, 'happy').blink(72)

def pose(f):
    c.pose(f)
    cam.location = (.02, -(11.4 - .8*f/TOTAL), 2.35); cam.rotation_euler = (1.5533, 0, 0)
