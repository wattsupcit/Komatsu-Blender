"""Test: two cutout characters walk in, the chef talks, the scientist gets shocked. 8 s."""
import math, os
import bpy
from toon import mat, stroke, ball
from sets import village, stage

TOTAL = 240
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
H, FEET = 3.15, 1580 / 1600
chars, imgs, cam, mark = {}, {}, None, None

def img(n):
    if n not in imgs: imgs[n] = bpy.data.images.load(f'{ART}/{n}.png')
    return imgs[n]

def cutout(tag, y):
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; o.scale = (H*740/1600, H, 1); o.location.y = y
    m = bpy.data.materials.new(tag); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img(f'{tag}_stand'); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    chars[tag] = (o, tex)

def setup():
    global cam, mark
    village(); cam = stage()
    cutout('chef', 0); cutout('sci', .05)
    red = mat('mark', (230, 50, 50), glow=.4)
    mark = [stroke([(1.30, -.1, 3.22), (1.36, -.1, 3.60)], .055, red), ball((1.28, -.1, 3.02), (.07, .07, .07), red, line=0)]

def put(tag, x, state, hop=0, shake=0):
    o, tex = chars[tag]; tex.image = img(f'{tag}_{state}')
    o.location.x = x + shake; o.location.z = H*(FEET-.5) + hop

def pose(f):
    w = min(1, f/66)                                   # both walk in for 2.2 s
    step = f'walk{(f//3) % 8}'
    chef = 'stand' if f >= 66 else step
    sci = 'stand' if f >= 66 else f'walk{(f//3 + 4) % 8}'
    if 78 <= f < 165: chef = 'talk' if (f//4) % 2 == 0 and not 114 <= f < 126 else 'stand'
    if f >= 195: chef = 'happy'
    if 100 <= f < 104 or 150 <= f < 154: sci = 'blink'
    hop = shake = 0
    if f >= 168:
        sci = 'shock'
        if f < 180: hop = .26*math.sin(math.pi*(f-168)/12)
        elif f < 204: shake = .025*(-1 if (f//2) % 2 else 1)
    put('chef', -2.6 + 1.85*w, chef)
    put('sci', 2.6 - 1.8*w, sci, hop, shake)
    for o in mark: o.hide_render = not 168 <= f < 222
    k = f/TOTAL
    cam.location = (.02, -(11.4 - .8*k), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
