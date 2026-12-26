"""Rain, waves, splashes and a pouring stream.

setup():  R = weather.Rain(); W = weather.Waves(centre=(0, 2.0), z=0.0); s = weather.Splash(); p = weather.Stream()
pose(f):  R.pose(f, amount, cx)     amount 0..1
          W.pose(f, height, speed)  height 1 = calm, 2-3 = storm
          s.pose(f, start, pos, size)
          p.pose(f, p0, p1, grow)   grow 0..1, 0 hides it
Call every method every frame so frames render correctly in any order.
"""
import math, random
import bpy
from mathutils import Vector
import fx, toon

def card(name, w, h, tag, anchor=0.0):
    o, _ = fx.rig._card(tag, f'{fx.ART}/{name}.png', 1.0, (300, 300), 0, W=600)
    for i, (x, z) in enumerate(((-.5, 0), (.5, 0), (.5, 1), (-.5, 1))):
        o.data.vertices[i].co = (x*w, 0, (z - anchor)*h)
    o.visible_shadow = False
    return o

class Rain:
    def __init__(self, n=220, seed=2):
        r = random.Random(seed)
        self.d = [(card('drop', .07, .36, f'rain{i}'), r.uniform(-3.5, 3.5), r.uniform(-3, 3), r.uniform(0, 7), r.uniform(.22, .3)) for i in range(n)]
    def pose(self, f, amount=1.0, cx=0.0):
        for i, (o, x, y, z, v) in enumerate(self.d):
            o.hide_render = i >= amount*len(self.d)
            h = (z - f*v) % 7
            o.location = (cx + x + h*.08, y, h - .3); o.rotation_euler = (0, .08, 0)

class Waves:
    def __init__(self, centre=(0, 2.0), z=0.0, layers=3):
        self.c, self.z = centre, z
        self.w = [card('wave', 16, 4.8*.5, f'wave{i}', .5) for i in range(layers)]
    def pose(self, f, height=1.0, speed=1.0):
        for i, o in enumerate(self.w):
            o.hide_render = False; ph = i*2.1
            o.location = (self.c[0] + .6*math.sin(f*.05*speed + ph), self.c[1] + i*.55, self.z + i*.22*height + .07*height*math.sin(f*.11*speed + ph))
            o.scale = (1, 1, .55 + .3*height)

class Splash:
    def __init__(self, tag='splash'): self.o = card('splash', 1.2, 1.0, tag)
    def pose(self, f, start, pos, size=1.0):
        t = f - start; on = 0 <= t < 16; self.o.hide_render = not on
        if on:
            k = size*(.5 + .7*min(1, t/5)); self.o.location = pos; self.o.scale = (k, 1, k*(1 - max(0, t - 9)/10))

class Stream:
    def __init__(self, rgb=(120, 190, 255), tag='stream'):
        c = bpy.data.curves.new(tag, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .035; c.bevel_resolution = 3
        s = c.splines.new('BEZIER'); s.bezier_points.add(1); c.materials.append(toon.mat(tag, rgb, .4, .5))
        self.c, self.p = c, s.bezier_points
        self.o = bpy.data.objects.new(tag, c); bpy.context.scene.collection.objects.link(self.o)
    def pose(self, f, p0, p1, grow=1.0):
        self.o.hide_render = grow <= 0
        p0, p1 = Vector(p0), Vector(p1); d = p1.x - p0.x
        for b, co, l, r in ((self.p[0], p0, p0 - Vector((d*.4, 0, 0)), p0 + Vector((d*.6, 0, .05))),
                            (self.p[1], p1 + Vector((.02*math.sin(f*.8), 0, 0)), p1 + Vector((0, 0, .7)), p1 - Vector((0, 0, .7)))):
            b.co, b.handle_left, b.handle_right = co, l, r
        self.c.bevel_factor_end = max(0, min(1, grow))
