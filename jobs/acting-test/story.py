"""Acting test: voice-test lines with squash, camera punch-ins, captions and SFX. 8 s."""
import importlib.util, math, os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('base', os.path.join(HERE, '..', 'talk-test', 'story.py'))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)

TOTAL = 240
SCI = [(0.0, .39), (.70, 1.76), (3.14, 3.84)]
CHEF = [(2.29, 2.76), (4.63, 5.33), (5.72, 6.42)]
CAPS = [(0.0, .55), (.70, 1.20), (1.20, 1.90), (2.29, 3.00), (3.14, 4.10), (4.63, 5.50), (5.72, 6.45)]
caps = []

def caption(i):
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    m = bpy.data.materials.new(f'cap{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(f'{HERE}/caps/c{i}.png'); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    o.parent = base.cam
    return o

def setup():
    base.setup()
    caps.extend(caption(i) for i in range(len(CAPS)))

def act(tag, x, state, f, hop=0, shake=0):
    """Place a character; squash for a few frames whenever its expression changes."""
    base.put(tag, x, state, hop, shake)
    # frames render in separate shards, so the change times are fixed, not remembered
    hits = {'sci': (116, 138, 194), 'chef': (69, 139, 172)}[tag]
    sx = sz = 1
    for h in hits:
        d = f - h
        if 0 <= d < 3: sx, sz = 1.06, .93
        elif 3 <= d < 6: sx, sz = .97, 1.035
    o = base.chars[tag][0]
    o.scale = (base.H*740/1600*sx, base.H*sz, 1)
    o.location.z = base.H*sz*(base.FEET-.5) + hop

def pose(f):
    t = f/30
    says = lambda spans: any(a <= t < b for a, b in spans)
    flap = (f//3) % 2 == 0
    chef = 'talk' if says(CHEF) and flap else 'stand'
    sci = 'talk' if says(SCI) and flap else 'stand'
    if 3.86 <= t < 4.6: sci = 'happy'
    if (63 <= f < 67 or 126 <= f < 130) and not says(CHEF): chef = 'blink'
    hop = shake = 0
    if t >= 6.45:
        sci = 'shock'; u = t - 6.45
        if u < .4: hop = .26*math.sin(math.pi*u/.4)
        elif u < 1.1: shake = .025*(-1 if (f//2) % 2 else 1)
    act('chef', -.75, chef, f)
    act('sci', .8, sci, f, hop, shake)
    for o in base.mark: o.hide_render = t < 6.45

    # wide, then a closer shot on the chef, then a punch-in on the shock
    if t < 4.6:    x, lens, dist = .02, 66, 11.2 - .8*t/4.6
    elif t < 6.45: x, lens, dist = -.6, 90, 10.6 - .3*(t-4.6)/1.85
    else:          x, lens, dist = .75, 100 + 10*max(0, 1 - (t-6.45)/.2), 10.4
    base.cam.data.lens = lens
    base.cam.location = (x, -dist, 2.35); base.cam.rotation_euler = (math.radians(89), 0, 0)
    for i, (o, (a, b)) in enumerate(zip(caps, CAPS)):
        o.hide_render = not a <= t < b
        pop = 1 + .12*max(0, 1 - (t-a)/.12) if t >= a else 1
        s = 2 * 36 / lens * pop                      # fills the frame at 2 units from the camera
        o.location = (0, 0, -2); o.scale = (s*1080/1920, s, 1)
