"""Rig test, 8 s: four places, eight characters. 2 s per place."""
import math
import bpy
from sets import village, stage
from places import beach, classroom, night_city
from toon import lin
from rig import Char

TOTAL = 240
chars, cam = [], None
# sky, ambient, sun for each place
LOOK = [((140,200,240), .75, 2.4), ((255,176,128), .7, 2.0), ((200,215,230), .8, 1.6), ((22,26,62), .4, .5)]

def pair(i, left, right):
    ox, t = i*60, i*60
    a = Char(left, x=ox-.8, H=2.9); b = Char(right, x=ox+.8, y=.05, H=2.9)
    chars.extend((a, b)); return ox, t, a, b

def setup():
    global cam
    village(); beach(60); classroom(120); night_city(180); cam = stage()
    ox, t, a, b = pair(0, 'intern', 'nurse')
    a.walk(t, ox-2.6, ox-.8, speed=2.0); a.arms(t+36, 'point').talk(t+36, t+60); b.face(t+44, 'sus')
    ox, t, a, b = pair(1, 'fisherman', 'surfer')
    a.arms(t, 'hip').talk(t+4, t+30); b.face(t+32, 'happy').arms(t+32, 'up').hop(t+32).hop(t+46)
    ox, t, a, b = pair(2, 'librarian', 'student')
    a.arms(t+4, 'point').talk(t+4, t+34); b.blink(t+20).face(t+36, 'shock').arms(t+36, 'cheek').hop(t+36)
    ox, t, a, b = pair(3, 'detective', 'courier')
    b.walk(t, ox+2.6, ox+.8, speed=2.0); a.face(t, 'sus').arms(t+20, 'hip').talk(t+20, t+44)
    b.face(t+44, 'smug').arms(t+44, 'up')

def pose(f):
    for ch in chars: ch.pose(f)
    i = min(3, f//60); sky, amb, sun = LOOK[i]
    nodes = bpy.context.scene.world.node_tree.nodes
    bgs = [n for n in nodes if n.type == 'BACKGROUND']
    bgs[0].inputs['Color'].default_value = lin(sky); bgs[1].inputs['Strength'].default_value = amb
    bpy.data.lights['sun'].energy = sun
    cam.location = (i*60, -(11.4 - .6*(f % 60)/60), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
