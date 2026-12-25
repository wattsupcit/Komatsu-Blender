"""Stage 4 = stage 3 + background blur, motion blur on whips, haze, textures (heavy.py)."""
import math, random
TOTAL = 240
OX, FPX, TILT = 60, 3520.0, 1.0          # set centre, focal length in px at 66 mm, degrees looking down
chars, cam = [], None
# start, whip frames, (x, distance, height) at start -> at end of the beat, roll
BEATS = [(0,   0, (0, 12.0, 1.65),    (0, 11.5, 1.62),     0),
         (60,  8, (-.94, 8.4, 1.20),  (-.94, 7.9, 1.18),  -1.5),
         (112, 8, (.94, 8.4, 1.20),   (.94, 7.9, 1.18),    1.5),
         (160, 4, (.94, 7.6, 1.16),   (.94, 7.45, 1.16),  -2.0),   # punch-in
         (196, 8, (0, 11.5, 1.62),    (0, 12.2, 1.66),     0)]
SHAKES = ((160, .06, 14), (172, .03, 8))

from camera import Camera
C = Camera(BEATS, SHAKES, total=TOTAL, ox=OX)

def setup():
    global cam
    from sets import stage
    from places import beach
    from rig import Char
    import life, look, heavy
    beach(OX); cam = stage()
    a = Char('intern', x=OX-.94, H=2.9); b = Char('nurse', x=OX+.94, y=.05, H=2.9); chars.extend((a, b))
    a.walk(0, OX-1.6, OX-.94, speed=1.0); a.arms(30, 'point').talk(30, 100).blink(105).face(160, 'smug')
    life.shadows(chars); look.setup(OX); heavy.setup(cam)
    b.face(20, 'deadpan').blink(50).face(96, 'sus').talk(120, 150).arms(120, 'hip')
    b.face(160, 'shock').arms(160, 'cheek').hop(160)
    a.face(200, 'happy').arms(200, 'up').hop(200); b.face(206, 'happy').arms(200, 'hang')

def pose(f):
    import bpy
    from toon import lin
    import life, look, heavy
    for i, ch in enumerate(chars): ch.pose(f); life.liven(ch, f, i)
    bgs = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
    bgs[0].inputs['Color'].default_value = lin((255,176,128)); bgs[1].inputs['Strength'].default_value = .7
    bpy.data.lights['sun'].energy = 2.0
    look.apply()
    heavy.apply(cam, C, f)
