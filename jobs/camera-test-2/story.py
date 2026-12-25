"""Stage 2 = camera moves + livelier characters (extras.py). Was: Camera test, 8 s (stage 1 of the Ricks-style upgrade): slow pushes, 8-frame whips, punch-in, shake."""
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

def smooth(u): return u*u*u*(u*(u*6-15)+10)
def mix(a, b, u): return tuple(x+(y-x)*u for x, y in zip(a, b))

def held(k, f):
    start, _, a, b, roll = BEATS[k]
    end = BEATS[k+1][0]-BEATS[k+1][1] if k+1 < len(BEATS) else TOTAL
    u = max(0.0, min(1.0, (f-start)/max(1, end-start)))
    return mix(a, b, u), roll

def camera(f):
    """-> (x, distance, height, roll)"""
    k = max(i for i, b in enumerate(BEATS) if f >= b[0]-b[1] or i == 0)
    start, w, a, _, roll = BEATS[k]
    if k and f < start:                        # whip into beat k
        prev, proll = held(k-1, start-w); u = smooth((f-(start-w))/w)
        pos, roll = mix(prev, a, u), proll+(roll-proll)*u
    else: pos, roll = held(k, f)
    x, d, z = pos
    for f0, amp, n in SHAKES:
        if f0 <= f < f0+n:
            r = random.Random(f); k_ = amp*(1-(f-f0)/n)**1.5
            x += r.uniform(-k_, k_); z += r.uniform(-k_, k_)
    return x, d, z, roll

def setup():
    global cam
    from sets import stage
    from places import beach
    from rig import Char
    import extras
    beach(OX); cam = stage()
    a = Char('intern', x=OX-.94, H=2.9); b = Char('nurse', x=OX+.94, y=.05, H=2.9); chars.extend((a, b))
    a.walk(0, OX-1.6, OX-.94, speed=1.0); a.arms(30, 'point').talk(30, 100).blink(105).face(160, 'smug')
    extras.shadows(chars)
    b.face(20, 'deadpan').blink(50).face(96, 'sus').talk(120, 150).arms(120, 'hip')
    b.face(160, 'shock').arms(160, 'cheek').hop(160)
    a.face(200, 'happy').arms(200, 'up').hop(200); b.face(206, 'happy').arms(200, 'hang')

def pose(f):
    import bpy
    from toon import lin
    import extras
    for i, ch in enumerate(chars): ch.pose(f); extras.liven(ch, f, i)
    bgs = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
    bgs[0].inputs['Color'].default_value = lin((255,176,128)); bgs[1].inputs['Strength'].default_value = .7
    bpy.data.lights['sun'].energy = 2.0
    x, d, z, roll = camera(f)
    cam.location = (OX+x, -d, z); cam.rotation_euler = (math.radians(90-TILT), math.radians(roll), 0)
