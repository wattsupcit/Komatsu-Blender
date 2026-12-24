"""Sets, lights and camera."""
import math
from toon import *

def village():
    # set: ground, hut, fence, plants
    ground = mat('ground', (188,132,82)); wood = mat('wood', (168,108,55)); thatch = mat('thatch', (214,160,60))
    door = mat('door', (80,48,28)); leaf = mat('leaf', (70,150,60)); trunk = mat('trunk', (125,90,55)); clay = mat('clay', (172,80,48))
    box((0,8,-.1), (40,30,.2), ground, line=0)
    box((-2.6,5,1.3), (3.0,2.0,2.6), wood)
    box((-2.2,3.98,.9), (.8,.1,1.8), door)
    cone((-2.6,5,2.55), (-2.6,5,4.4), 2.6, .05, thatch, verts=4).rotation_quaternion @= Quaternion((0,0,1), math.pi/4)
    for i in range(12):
        x = .2+i*.42; cone((x,3.6,0), (x,3.6,1.0), .07, .06, wood, line=.015)
    box((2.5,3.6,.75), (4.9,.08,.12), wood)
    for bx, by, h in ((2.9,6.5,4.6), (-5.2,7,5.0)):
        cone((bx,by,0), (bx-.3,by,h), .2, .13, trunk)
        for k in range(7):
            an = k*2*math.pi/7
            o = ball((bx-.3+.9*math.cos(an), by+.25*math.sin(an*2), h+.45*math.sin(an)), (1.0,.12,.22), leaf)
            o.rotation_euler = (0, -an, 0)
    for x, y, r in ((-1.7,1.6,.28), (1.9,2.4,.36), (2.5,2.9,.25)):
        ball((x,y,r*.8), (r,r,r*.9), clay); cone((x,y,r*1.5), (x,y,r*1.9), r*.4, r*.55, clay)
    for x, y in ((-2.3,2.6), (1.4,3.2), (3.1,1.8), (-.9,3.4)):
        for k in range(3): ball((x+(k-1)*.22, y, .14+(.08 if k == 1 else 0)), (.22,.2,.18), leaf)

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
