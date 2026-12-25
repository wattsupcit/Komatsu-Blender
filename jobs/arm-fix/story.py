"""Arm gesture test, 5 s: point, hip, hands up, hands on cheeks."""
from sets import village, stage
from rig import Char

TOTAL = 150
c, cam = None, None

def setup():
    global c, cam
    village(); cam = stage()
    c = Char('intern', x=0)
    c.arms(15, 'point').talk(18, 42).arms(48, 'hip').arms(78, 'up').face(78, 'happy').hop(81)
    c.arms(108, 'cheek').face(108, 'shock').arms(135, 'hang').face(135, 'deadpan')

def pose(f):
    c.pose(f)
    cam.location = (0, -10.8, 2.35); cam.rotation_euler = (1.5533, 0, 0)
