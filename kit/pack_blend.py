"""python kit/pack_blend.py <job> <first> <last> <out.blend>
Bakes story.pose(f) into keyframes and packs all pictures, for render farms."""
import importlib, os, sys
import bpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
job, first, last, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), os.path.abspath(sys.argv[4])
sys.path.append(os.path.join(ROOT, 'tools')); import check_art; check_art.require(job)
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path[:0] = [os.path.join(ROOT, 'jobs', job), os.path.join(ROOT, 'kit', 'engine')]
story = importlib.import_module('story'); story.setup()
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = 16; S.cycles.use_denoising = True
S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 32
S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, 100
S.render.fps = 30; S.render.image_settings.file_format = 'PNG'; S.render.filepath = '//frames/f'
cam = S.camera

def val(v): return v if isinstance(v, (bool, int, float, str)) else tuple(v)

def props():
    """(owner, attribute, key) of everything a story may change per frame"""
    for o in S.objects:
        for a in ('location', 'rotation_euler', 'rotation_quaternion', 'scale', 'hide_render'): yield o, a
    for l in bpy.data.lights:
        yield l, 'energy'; yield l, 'color'
    trees = [m.node_tree for m in bpy.data.materials if m.use_nodes] + [S.world.node_tree, S.node_tree]
    for t in trees:
        for n in t.nodes:
            for s in n.inputs:
                if not s.is_linked and hasattr(s, 'default_value'): yield s, 'default_value'
            if n.type == 'COLORBALANCE':
                yield n, 'lift'; yield n, 'gain'
    yield cam.data.dof, 'focus_distance'
    yield S.render, 'use_motion_blur'

snaps = []
for f in range(first - 1, last + 2):
    story.pose(f)
    snaps.append((f, [val(getattr(o, a)) for o, a in props()]))
targets = list(props())
cam.animation_data_clear()
keyed = 0
for i, (o, a) in enumerate(targets):
    seq = [s[i] for _, s in snaps]
    if isinstance(seq[0], str): continue
    if a == 'use_motion_blur':   # Blender can't keyframe it: one setting for the whole clip
        print('motion blur frames:', sum(seq[1:-1]), 'of', len(seq) - 2); o.use_motion_blur = 2*sum(seq[1:-1]) > len(seq) - 2; continue
    if all(v == seq[0] for v in seq) and o != cam:
        setattr(o, a, seq[0]); continue
    for (f, _), v in zip(snaps, seq):
        setattr(o, a, v); o.keyframe_insert(a, frame=f)
    keyed += 1
S.frame_start, S.frame_end = first, last
S.frame_set(first)
bpy.ops.file.pack_all()
missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('keyed', keyed, 'unpacked images', missing, 'MB', round(os.path.getsize(out)/1e6, 1))
