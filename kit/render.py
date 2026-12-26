"""python kit/render.py <job> [--frames 0-119 | 0,30,60] [--scale 100] [--samples 16] [--out frames]"""
import argparse, importlib, os, sys
import bpy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = argparse.ArgumentParser()
p.add_argument('job'); p.add_argument('--frames'); p.add_argument('--scale', type=int, default=100)
p.add_argument('--engine', default='cycles', choices=['cycles', 'eevee'])
p.add_argument('--samples', type=int, default=16); p.add_argument('--out', default='frames')
a = p.parse_args()
sys.path.append(os.path.join(ROOT, 'tools')); import check_art; check_art.require(a.job)
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path[:0] = [os.path.join(ROOT, 'jobs', a.job), os.path.join(ROOT, 'kit', 'engine')]
story = importlib.import_module('story'); story.setup()
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = a.samples
if a.engine == 'eevee':
    S.render.engine = 'BLENDER_EEVEE_NEXT'; S.eevee.taa_render_samples = a.samples
S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.transparent_max_bounces = 32
S.view_settings.view_transform = 'Standard'; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1080, 1920, a.scale
todo = []
for part in (a.frames or f'0-{story.TOTAL-1}').split(','):
    x, _, y = part.partition('-'); todo += range(int(x), int(y or x) + 1)
for f in todo:
    story.pose(f); S.render.filepath = os.path.abspath(f'{a.out}/f{f:04d}.png'); bpy.ops.render.render(write_still=True)
if a.engine == 'eevee':
    import gpu
    print('RENDERER:', gpu.platform.renderer_get())
