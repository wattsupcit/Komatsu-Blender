"""Toon materials, outline shell and shape helpers."""
import bpy, math
from mathutils import Vector, Quaternion
S = bpy.context.scene
def lin(c): return tuple((x/255/12.92 if x/255 <= .04045 else ((x/255+.055)/1.055)**2.4) for x in c) + (1,)
def mat(name, rgb, rough=1.0, glow=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(rgb); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.1
    b.inputs['Emission Color'].default_value = lin(rgb); b.inputs['Emission Strength'].default_value = glow
    return m

# black outline shell (inverted hull), seen by the camera only
ink = bpy.data.materials.new('ink'); ink.use_nodes = True
nt = ink.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
black = nt.nodes.new('ShaderNodeEmission'); black.inputs['Color'].default_value = lin((35,20,15))
clear = nt.nodes.new('ShaderNodeBsdfTransparent')
geo = nt.nodes.new('ShaderNodeNewGeometry'); lp = nt.nodes.new('ShaderNodeLightPath')
inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
nt.links.new(lp.outputs['Is Camera Ray'], inv.inputs[1])
nt.links.new(geo.outputs['Backfacing'], mx.inputs[0]); nt.links.new(inv.outputs[0], mx.inputs[1])
nt.links.new(mx.outputs[0], mix.inputs['Fac'])
nt.links.new(black.outputs[0], mix.inputs[1]); nt.links.new(clear.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs['Surface'])

def finish(o, m, parent=None, line=0.022, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and hasattr(o.data, 'polygons'):
        for f in o.data.polygons: f.use_smooth = True
    if line:
        o.data.materials.append(ink)
        s = o.modifiers.new('line', 'SOLIDIFY'); s.thickness = line; s.offset = 1
        s.use_flip_normals = True; s.material_offset = 1; s.use_rim = False
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def ball(loc, scale, m, parent=None, line=0.022):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=loc)
    o = bpy.context.object; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, parent, line)

def cone(a_, b_, r1, r2, m, parent=None, line=0.022, verts=40):
    a_, b_ = Vector(a_), Vector(b_); d = b_ - a_
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a_+b_)/2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    finish(o, m, parent, line, smooth=False)
    for f in o.data.polygons: f.use_smooth = len(f.vertices) == 4
    return o

def box(loc, size, m, parent=None, line=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, m, parent, line, smooth=False)

def stroke(pts, r, m, parent=None):
    c = bpy.data.curves.new('s', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.use_fill_caps = True
    sp = c.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
    o = bpy.data.objects.new('s', c); S.collection.objects.link(o); c.materials.append(m)
    if parent:
        bpy.context.view_layer.update(); o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def pivot(loc, parent=None):
    e = bpy.data.objects.new('p', None); S.collection.objects.link(e); e.location = loc
    if parent:
        bpy.context.view_layer.update(); e.parent = parent; e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e

skin = mat('skin', (226,148,82)); hair = mat('hair', (30,22,28), .7); shirt = mat('shirt', (250,190,20))
skirt = mat('skirt', (35,110,170)); white = mat('white', (255,255,255), glow=.15); dark = mat('dark', (25,15,15))
red = mat('red', (190,50,60)); blush = mat('blush', (232,112,88)); feet = mat('feet', (150,60,110))

