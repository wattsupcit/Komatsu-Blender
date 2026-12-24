"""Test: a 2D cutout character walks into the 3D village, stops and reacts. 5 s."""
import math, os
import bpy
from toon import mat, stroke, ball
from sets import village, stage

TOTAL = 150
ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')
H, FEET = 3.6, 1580 / 1600          # card height in units, where the soles are in the picture
card = cam = mark = tex = None
imgs = []

def setup():
    global card, cam, mark, tex
    village(); cam = stage()
    imgs.extend(bpy.data.images.load(f'{ART}/baker_walk{i}.png') for i in range(8))
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi/2, 0, 0))
    card = bpy.context.object; card.scale = (H*740/1600, H, 1)
    m = bpy.data.materials.new('card'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = imgs[0]; tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); card.data.materials.append(m)
    red = mat('mark', (230, 50, 50), glow=.4)
    mark = bpy.data.objects.new('mark', None); bpy.context.scene.collection.objects.link(mark)
    for p in (stroke([(.95, 0, 3.55), (1.02, 0, 3.98)], .06, red), ball((.93, 0, 3.34), (.08, .08, .08), red, line=0)):
        p.parent = mark

def pose(f):
    walk = min(1, f/84)                                    # walk for 2.8 s
    x = -2.5 + 2.5*walk
    i = (f//3) % 8 if f < 84 else (5 if f in range(126, 130) else 0)   # frame 5 is the blink
    tex.image = imgs[i]
    hop = 0
    if 96 <= f < 108: hop = .28*math.sin(math.pi*(f-96)/12)
    card.location = (x, 0, H*(FEET-.5) + hop)
    mark.hide_render = not 96 <= f < 135
    for p in mark.children: p.hide_render = mark.hide_render
    k = f/TOTAL
    cam.location = (.05, -(11.4 - .7*k), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
