"""Test: villager waving and smiling, 4 s."""
import math
from cast import villager
from sets import village, stage

TOTAL = 120
c = cam = None

def setup():
    global c, cam
    c = villager(); village(); cam = stage()

def pose(f):
    t = f/30
    up = min(1, t/.45); up = up*up*(3-2*up)                       # arm lifts, then waves
    wave = math.sin(2*math.pi*1.7*max(0, t-.4))
    c['shoulder'].rotation_euler = (0, (1-up)*math.radians(75) - up*math.radians(6), 0)
    c['elbow'].rotation_euler = (0, (1-up)*math.radians(60) + up*math.radians(14)*wave, 0)
    c['body'].location.z = .9 + .018*math.sin(2*math.pi*1.1*t)
    c['head'].rotation_euler = (0, math.radians(-4 + 3*math.sin(2*math.pi*.6*t)), 0)
    blink = .12 if f in (50,51,98,99) else 1
    for e in c['eyes']: e.scale = (1,1,blink)
    k = t/4; dist = 11.4 - .9*k
    cam.location = (.05, -dist, 2.35); cam.rotation_euler = (math.radians(89.0), 0, 0)
