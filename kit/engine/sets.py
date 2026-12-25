"""Sets, lights and camera."""
import math
from toon import *


def stage():
    # light, sky, camera
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    wo = nt.nodes.new('ShaderNodeOutputWorld'); mixw = nt.nodes.new('ShaderNodeMixShader'); lpw = nt.nodes.new('ShaderNodeLightPath')
    sky = nt.nodes.new('ShaderNodeBackground'); sky.inputs['Color'].default_value = lin((140,200,240))
    amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs['Color'].default_value = lin((225,228,240)); amb.inputs['Strength'].default_value = .75
    nt.links.new(lpw.outputs['Is Camera Ray'], mixw.inputs['Fac']); nt.links.new(amb.outputs[0], mixw.inputs[1])
    nt.links.new(sky.outputs[0], mixw.inputs[2]); nt.links.new(mixw.outputs[0], wo.inputs['Surface'])
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.4; sun.color = (1,.93,.82); sun.angle = .12
    so = bpy.data.objects.new('sun', sun); S.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-32))
    cam = bpy.data.cameras.new('c'); cam.lens = 66; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36
    co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co
    return co
