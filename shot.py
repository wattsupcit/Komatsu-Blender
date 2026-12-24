# Blender test shot: villager waving and smiling, 4s, 1080x1920, 30fps
import bpy, math, sys, argparse
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--start', type=int, default=0); p.add_argument('--end', type=int, default=120)
p.add_argument('--step', type=int, default=1); p.add_argument('--scale', type=int, default=100)
p.add_argument('--samples', type=int, default=16); p.add_argument('--out', default='frames')
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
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

# character (faces -Y)
root = pivot((0,0,0)); body = pivot((0,0,0.9), root); head = pivot((0,0,2.1), body)
for x in (-.22, .22):
    cone((x,0,.12), (x,0,.6), .11, .12, skin, root)
    ball((x,-.08,.1), (.18,.26,.1), feet, root)
cone((0,0,.45), (0,0,1.35), .62, .34, skirt, root)
cone((0,0,1.28), (0,0,2.05), .40, .30, shirt, body)
ball((0,0,2.02), (.31,.27,.13), shirt, body)
cone((0,0,2.0), (0,0,2.3), .12, .12, skin, body, 0)

HZ = 2.88
ball((0,0,HZ), (.74,.66,.70), skin, head, .028)
ball((0,.12,HZ+.14), (.79,.70,.68), hair, head)          # back hair
ball((0,-.10,HZ+.50), (.62,.52,.28), hair, head, .018)   # fringe
ball((.80,.10,HZ-.05), (.19,.19,.40), hair, head)        # side ponytail
ball((.70,-.02,HZ+.27), (.10,.10,.10), red, head, .014)  # tie
ball((-.73,0,HZ-.08), (.10,.08,.15), skin, head)

eyes = []
for x in (-.25, .25):
    e = pivot((x,-.62,HZ+.03), head); eyes.append(e)
    ball((x,-.615,HZ+.03), (.17,.07,.20), white, e, .016)
    ball((x,-.685,HZ+.02), (.075,.035,.095), dark, e, 0)
    ball((x-.025,-.718,HZ+.06), (.024,.012,.028), white, e, 0)
    stroke([(x-.13+.26*i/8, -.64-.01*math.sin(math.pi*i/8), HZ+.29+.05*math.sin(math.pi*i/8)) for i in range(9)], .022, dark, head)
for x in (-.43, .43):
    ball((x,-.535,HZ-.21), (.11,.035,.065), blush, head, 0)

def face_y(x, z):  # front surface of the head
    return -.66*math.sqrt(max(0, 1-(x/.74)**2-((z-HZ)/.70)**2))
mouth = []
for i in range(13):
    x = -.23+.46*i/12; z = HZ-.34+.13*(x/.23)**2
    mouth.append((x, face_y(x,z)-.022, z))
stroke(mouth, .030, dark, head)
for q in (mouth[0], mouth[-1]): ball(q, (.033,.033,.033), dark, head, 0)

# left arm rests, right arm waves
cone((-.34,0,1.92), (-.64,-.03,1.50), .13, .10, shirt, body)
cone((-.63,-.03,1.52), (-.70,-.08,1.10), .085, .075, skin, body)
ball((-.71,-.09,1.02), (.11,.10,.13), skin, body)
shoulder = pivot((.34,0,1.92), body)
cone((.34,0,1.92), (.82,-.08,1.86), .13, .10, shirt, shoulder)
elbow = pivot((.82,-.08,1.86), shoulder)
ball((.82,-.08,1.86), (.095,.095,.095), skin, elbow)
cone((.82,-.08,1.86), (1.00,-.16,2.38), .085, .072, skin, elbow)
ball((1.03,-.18,2.52), (.15,.09,.17), skin, elbow)
for dx in (-.09,0,.09):
    cone((1.03+dx*.8,-.18,2.62), (1.03+dx*1.5,-.18,2.79), .040, .038, skin, elbow, .014)
    ball((1.03+dx*1.5,-.18,2.79), (.038,.038,.038), skin, elbow, .014)
cone((.93,-.19,2.47), (.82,-.20,2.58), .045, .040, skin, elbow, .014)

# set: ground, hut, fence, plants
ground = mat('ground', (188,132,82)); wood = mat('wood', (168,108,55)); thatch = mat('thatch', (214,160,60))
door = mat('door', (80,48,28)); leaf = mat('leaf', (70,150,60)); trunk = mat('trunk', (125,90,55)); clay = mat('clay', (172,80,48))
box((0,8,-.1), (40,30,.2), ground, line=0)
box((-2.6,5,1.3), (3.0,2.0,2.6), wood)
box((-2.2,3.98,.9), (.8,.1,1.8), door)
cone((-2.6,5,2.55), (-2.6,5,4.4), 2.6, .05, thatch, verts=4).rotation_quaternion @= __import__('mathutils').Quaternion((0,0,1), math.pi/4)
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

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = a.samples
S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 32
S.view_settings.view_transform = 'Standard'
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, a.scale
S.render.use_persistent_data = True

def pose(f):
    t = f/30
    up = min(1, t/.45); up = up*up*(3-2*up)                       # arm lifts, then waves
    wave = math.sin(2*math.pi*1.7*max(0, t-.4))
    shoulder.rotation_euler = (0, (1-up)*math.radians(75) - up*math.radians(6), 0)
    elbow.rotation_euler = (0, (1-up)*math.radians(60) + up*math.radians(22)*wave, 0)
    body.location.z = .9 + .018*math.sin(2*math.pi*1.1*t)
    head.rotation_euler = (0, math.radians(-4 + 3*math.sin(2*math.pi*.6*t)), 0)
    blink = .12 if f in (50,51,98,99) else 1
    for e in eyes: e.scale = (1,1,blink)
    k = t/4; dist = 11.4 - .9*k
    co.location = (.05, -dist, 2.35); co.rotation_euler = (math.radians(89.0), 0, 0)

for f in range(a.start, a.end, a.step):
    pose(f); S.render.filepath = f'{a.out}/f{f:04d}.png'; bpy.ops.render.render(write_still=True)
