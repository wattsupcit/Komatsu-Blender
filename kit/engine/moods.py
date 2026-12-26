"""Lighting moods and lightning. In pose(f), after look.apply():
    moods.apply('storm')            or moods.apply('day', 'storm', u) to blend
    moods.lightning(f, 90, 140)     flashes at those frames (call after apply)
Moods: day, gold, storm, night, horror. Cards are unlit, so tint() dims characters and art too.
"""
import math
import bpy
from toon import lin

#          sky            ambient        amb   sun colour     sun   fill colour    fill  card tint
MOODS = {'day':    ((140,200,240), (225,228,240), .75, (255,238,214), 2.4, (170,190,255), 200, 1.0),
         'gold':   ((255,196,140), (240,214,200), .70, (255,170,100), 2.6, (143,166,255), 260, .97),
         'storm':  ((66,78,100),   (120,132,160), .50, (170,188,220), 1.0, (110,130,190), 160, .55),
         'night':  ((18,26,54),    (90,110,170),  .35, (150,170,255), .7,  (80,100,200),  180, .42),
         'horror': ((28,12,26),    (110,80,130),  .30, (190,90,110),  .8,  (80,220,140),  220, .40)}

def _mix(a, b, u): return tuple(x + (y - x)*u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a)*u

def tint(k, rgb=(1, 1, 1)):
    """dim every unlit picture card (characters, effects, props)"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION' and n.inputs['Color'].is_linked: n.inputs['Strength'].default_value = k

def apply(a, b=None, u=0.0):
    A, B = MOODS[a], MOODS[b or a]
    sky, amb, ambs, sc, se, fc, fe, k = (_mix(x, y, max(0, min(1, u))) for x, y in zip(A, B))
    bg = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
    bg[0].inputs['Color'].default_value = lin(sky); bg[0].inputs['Strength'].default_value = 1.0
    bg[1].inputs['Color'].default_value = lin(amb); bg[1].inputs['Strength'].default_value = ambs
    sun = bpy.data.lights['sun']; sun.color = lin(sc)[:3]; sun.energy = se
    if 'fill' in bpy.data.lights: l = bpy.data.lights['fill']; l.color = lin(fc)[:3]; l.energy = fe
    tint(k)

def lightning(f, *starts):
    for s in starts:
        k = {0: 1.0, 1: .9, 2: .25, 3: .2, 4: .7, 5: .5, 6: .2}.get(f - s)
        if k:
            bg = [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND']
            bg[0].inputs['Color'].default_value = lin((225, 235, 255)); bg[0].inputs['Strength'].default_value = 1 + .6*k
            bpy.data.lights['sun'].energy = 3 + 7*k; tint(1 + .7*k)
