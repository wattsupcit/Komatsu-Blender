"""Ricks-style character life on top of the shared rig: squash, face pop, idle sway, ground shadow.

import life; life.shadows(chars) once in setup(); in pose(f): ch.pose(f); life.liven(ch, f, i)  (rig.Char characters only).
"""
import math, os
import bpy
import rig

HERE = os.path.dirname(os.path.abspath(__file__))
SQUASH = ((-1, 1, 1), (0, 1.07, .92), (3, .97, 1.04), (6, 1, 1))     # frame offset, width, height
POP = ((-1, 1), (0, 1.09), (3, 1))
BLOBS = {}

def curve(keys, t):
    if t <= keys[0][0] or t >= keys[-1][0]: return keys[-1][1:]
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = (t-a[0])/(b[0]-a[0]); return tuple(p+(q-p)*u for p, q in zip(a[1:], b[1:]))

def shadows(chars):
    m = bpy.data.materials.new('blob'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(os.path.join(HERE, 'blob.png')); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface'])
    for ch in chars:
        bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object
        o.name = 'shadow_' + ch.name; o.data.materials.append(m); o.visible_shadow = False; BLOBS[ch.name] = o

def liven(ch, f, i):
    """call right after ch.pose(f)"""
    sx = sz = head = 1.0
    changes = [g for g, _ in ch.ev['arms'] if g > 0] + [h0 + n for h0, _, n in ch.hops]
    for g in changes:
        if -1 <= f-g < 6: sx, sz = curve(SQUASH, f-g)
    for g, _ in ch.ev['face']:
        if g > 0 and -1 <= f-g < 3: head = curve(POP, f-g)[0]
    walking = any(a <= f < b for a, b, _, _ in ch.walks)
    talking = any(a <= f < b for a, b in ch.talks)
    sway = 0.0 if walking else math.radians(1.3)*math.sin(f*2*math.pi/70 + i*2.1)
    sz *= 1 + .012*math.sin(f*2*math.pi/45 + i)                        # breathing
    tilt = math.radians(2.2)*math.sin(f*2*math.pi/53 + i*1.7) + (math.radians(2.5)*math.sin(f*.55) if talking else 0)
    neck = (rig.PIV[1]-rig.NECK[1])*ch.H/rig.HPX*sz
    heads = {o for o, _ in ch.head.values()}
    cards = [o for d in (ch.legs, ch.arm, ch.head) for o, _ in d.values()] + [ch.body[0]] + [o for o, _ in ch.cycle]
    x = ch.body[0].location.x; bob = ch.body[0].location.z
    for o in cards:
        if o in heads:
            o.scale = (ch.facing*sx*head, 1, sz*head); o.rotation_euler = (0, sway+tilt, 0)
            o.location.x = x + neck*math.sin(sway); o.location.z = bob + neck*math.cos(sway)
        else:
            o.scale = (ch.facing*sx, 1, sz); o.rotation_euler = (0, sway, 0)
    b = BLOBS[ch.name]; k = max(.55, 1-1.6*bob)
    b.location = (x, ch.y, .012); b.scale = (1.15*k*sx, .55*k, 1)
