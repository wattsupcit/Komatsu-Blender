"""Test: three walk-kit characters walk into the 3D village and stop. 5 s."""
import math, os
import bpy
from sets import village, stage

TOTAL = 150
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit', 'walk')
H, FEET = 2.9, 1580 / 1600
# name, folder, stop x, depth y, start frame
CREW = [('nurse', 'random', 1.05, 0.3, 0), ('developer', 'office', 0.0, 0.0, 12), ('skater', 'random', -1.05, -0.3, 24)]
actors = []
cam = None

def card(name, folder):
    imgs = [bpy.data.images.load(f'{KIT}/{folder}/{name}_walk{i}.png') for i in range(8)]
    bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; w, h = imgs[0].size; o.scale = (H*w/h, H, 1)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = imgs[0]; tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    return o, tex, imgs

def setup():
    global cam
    village(); cam = stage()
    for name, folder, x, y, start in CREW:
        actors.append((*card(name, folder), x, y, start))

def pose(f):
    for o, tex, imgs, x, y, start in actors:
        t = min(1, max(0, (f - start)/84))
        walking = 0 < t < 1
        tex.image = imgs[((f - start)//3) % 8 if walking else 0]
        o.location = (x - 3.2*(1 - t), y, H*(FEET - .5))
    cam.location = (0, -(11.4 - .7*f/TOTAL), 2.35); cam.rotation_euler = (math.radians(89), 0, 0)
