"""Background blur, motion blur on fast camera moves, distance haze and surface textures.

import heavy; in setup(), after sets.stage() and look.setup(ox): heavy.setup(cam). In pose(f), last: heavy.apply(cam, C, f)
(C = camera.Camera; heavy.apply also places the camera). TEXTURED is keyed by material name (beach set so far):
add entries for a new set. Haze colour suits sunset/daytime. This is the slowest stage.
"""
import bpy
from toon import lin

TEXTURED = {'sand': (9, .80, 1.10, .5), 'sea': (3, .75, 1.25, .35), 'bwood': (14, .65, 1.15, .4), 'hull': (10, .80, 1.10, .25), 'pleaf': (8, .70, 1.20, .3)}

def texture(m, scale, dark, light, bump):
    nt = m.node_tree; N = nt.nodes.new
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); c = b.inputs['Base Color'].default_value
    co = N('ShaderNodeNewGeometry'); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[1].position = .35, .68
    e[0].color = (c[0]*dark, c[1]*dark, c[2]*dark, 1); e[1].color = (min(1, c[0]*light), min(1, c[1]*light), min(1, c[2]*light), 1)
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .04
    L = nt.links.new
    L(co.outputs['Position'], nz.inputs['Vector']); L(nz.outputs[0], r.inputs[0]); L(r.outputs['Color'], b.inputs['Base Color'])
    L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])

def setup(cam):
    S = bpy.context.scene
    for name, cfg in TEXTURED.items():
        if name in bpy.data.materials: texture(bpy.data.materials[name], *cfg)
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .7
    # haze: mist pass mixed in before the glow
    bpy.context.view_layer.use_pass_mist = True
    S.world.mist_settings.start = 13; S.world.mist_settings.depth = 22; S.world.mist_settings.falloff = 'LINEAR'
    nt = S.node_tree; N = nt.nodes.new
    rl = next(n for n in nt.nodes if n.type == 'R_LAYERS'); glow = next(n for n in nt.nodes if n.type == 'GLARE')
    amt = N('CompositorNodeMath'); amt.operation = 'MULTIPLY'; amt.inputs[1].default_value = .4
    mix = N('CompositorNodeMixRGB'); mix.inputs[2].default_value = lin((255, 214, 180))
    L = nt.links.new
    L(rl.outputs['Mist'], amt.inputs[0]); L(amt.outputs[0], mix.inputs[0]); L(rl.outputs['Image'], mix.inputs[1]); L(mix.outputs['Image'], glow.inputs['Image'])

def apply(cam, C, f):
    """camera for this frame, with focus and (only on fast moves) motion blur"""
    S = bpy.context.scene
    cam.animation_data_clear()
    for i, g in enumerate((max(0, f-1), f, min(C.total-1, f+1))):
        C.apply(cam, g); cam.keyframe_insert('location', frame=i); cam.keyframe_insert('rotation_euler', frame=i)
    a, b = C.state(max(0, f-1)), C.state(min(C.total-1, f+1))
    fast = abs(a[0]-b[0]) + abs(a[1]-b[1]) + abs(a[2]-b[2]) > .12
    S.frame_set(1)
    S.render.use_motion_blur = fast; S.render.motion_blur_shutter = .5
    cam.data.dof.focus_distance = C.state(f)[1]
