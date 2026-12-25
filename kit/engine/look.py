"""Warm sun + blue fill, soft glow, vignette and grade (sunset/daytime mood).

import look; look.setup(ox) once in setup() after sets.stage(); look.apply() in pose(f) after the sky is set.
Done inside Blender; no workflow change. Night or horror scenes need their own colours.
"""
import math, os
import bpy
from toon import lin

HERE = os.path.dirname(os.path.abspath(__file__))

def setup(ox):
    S = bpy.context.scene
    fill = bpy.data.lights.new('fill', 'AREA'); fill.color = lin((143,166,255))[:3]; fill.size = 10; fill.energy = 260
    fill.use_shadow = False
    o = bpy.data.objects.new('fill', fill); S.collection.objects.link(o)
    o.location = (ox-3, -6, 5); o.rotation_euler = (math.radians(58), 0, math.radians(-26))
    S.use_nodes = True; nt = S.node_tree; nt.nodes.clear(); N = nt.nodes.new
    rl = N('CompositorNodeRLayers'); out = N('CompositorNodeComposite')
    glow = N('CompositorNodeGlare'); glow.glare_type = 'BLOOM'; glow.quality = 'HIGH'
    glow.inputs['Threshold'].default_value = .9; glow.inputs['Strength'].default_value = .16; glow.inputs['Size'].default_value = .5
    grade = N('CompositorNodeColorBalance'); grade.correction_method = 'LIFT_GAMMA_GAIN'
    grade.lift = (.96, .965, 1.0); grade.gain = (1.03, 1.0, .96)
    img = N('CompositorNodeImage'); img.image = bpy.data.images.load(os.path.join(HERE, 'vignette.png'))
    img.image.colorspace_settings.name = 'Non-Color'
    fit = N('CompositorNodeScale'); fit.space = 'RENDER_SIZE'; fit.frame_method = 'STRETCH'
    mul = N('CompositorNodeMixRGB'); mul.blend_type = 'MULTIPLY'
    L = nt.links.new
    L(rl.outputs['Image'], glow.inputs['Image']); L(glow.outputs['Image'], grade.inputs['Image'])
    L(img.outputs['Image'], fit.inputs['Image']); L(grade.outputs['Image'], mul.inputs[1]); L(fit.outputs['Image'], mul.inputs[2])
    L(mul.outputs['Image'], out.inputs['Image'])

def apply():
    """call after the story sets its sky each frame"""
    sun = bpy.data.lights['sun']; sun.color = (1.0, .62, .38); sun.energy = 2.5
    bpy.data.objects['sun'].rotation_euler = (math.radians(62), 0, math.radians(-48))
