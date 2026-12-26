"""Layered 2D character rig for Blender, ported from the Ricks Clips Char class (kit/ricks/c_class.py).

c = Char('intern', x=0); c.walk(0, -3, -1); c.talk(60, 100); c.face(100, 'shock'); c.arms(100, 'cheek'); c.hop(100)
Call c.pose(f) for every frame. Frames may be rendered in any order (shards).
"""
import math, os
import bpy

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chars')
W, HPX, PIV, NECK = 740, 1600, (370, 1563), (370, 716)

def _card(tag, path, H, pivot, depth, W=W):
    s = H / HPX
    x0, x1 = -pivot[0]*s, (W - pivot[0])*s
    z0, z1 = -(HPX - pivot[1])*s, pivot[1]*s
    me = bpy.data.meshes.new(tag)
    me.from_pydata([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    m = bpy.data.materials.new(tag); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    clear = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path); tex.extension = 'CLIP'
    nt.links.new(tex.outputs['Color'], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mix.inputs['Fac'])
    nt.links.new(clear.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface']); me.materials.append(m)
    o = bpy.data.objects.new(tag, me); bpy.context.scene.collection.objects.link(o)
    return o, depth

class Char:
    def __init__(self, name, x, y=0.0, H=3.15, facing=1):
        self.name, self.x, self.y, self.H, self.facing = name, x, y, H, facing
        P = f'{ROOT}/poses'
        self.legs = {k: _card(f'{name}_l_{k}', f'{P}/legs_{k}.png', H, PIV, .006) for k in ('stand', 'a', 'b', 'wide')}
        self.body = _card(f'{name}_body', f'{ROOT}/{name}/body.png', H, PIV, 0.0)
        self.arm = {k: _card(f'{name}_g_{k}', f'{P}/g_{k}.png', H, (770, PIV[1]), -.008 if k.startswith('hip') else -.022, W=1540)
                    for g in ('hip', 'up', 'cheek', 'point', 'row', 'rowpull', 'pour') for k in (g, g + '_mid')
                    if os.path.exists(f'{P}/g_{k}.png')}
        self.head = {k: _card(f'{name}_h_{k}', f'{ROOT}/{name}/h_{k}.png', H, NECK, -.016) for k in ('deadpan', 'blink', 'sus', 'smug', 'shock', 'happy', 'talk', 'panic')
                     if os.path.exists(f'{ROOT}/{name}/h_{k}.png')}
        W_ = os.path.join(ROOT, '..', 'walk')
        d = next(g for g in ('office', 'random') if os.path.exists(f'{W_}/{g}/{name}_walk0.png'))
        self.cycle = [_card(f'{name}_w_{i}', f'{W_}/{d}/{name}_walk{i}.png', H, PIV, .002) for i in range(8)]
        self.ev = {'arms': [(0, 'hang')], 'face': [(0, 'deadpan')]}
        self.walks, self.talks, self.blinks, self.hops = [], [], [], []

    # ---- timeline
    def arms(self, f, name): self.ev['arms'].append((f, name)); return self
    def face(self, f, name): self.ev['face'].append((f, name)); return self
    def walk(self, f0, x0, x1, speed=.9):
        n = max(24, round(abs(x1 - x0)/speed*30/24)*24)   # one 8-drawing cycle per 24 frames
        self.walks.append((f0, f0 + n, x0, x1)); return f0 + n
    def talk(self, f0, f1): self.talks.append((f0, f1)); return self
    def blink(self, f): self.blinks.append(f); return self
    def hop(self, f, h=.25, n=10): self.hops.append((f, h, n)); return self

    def _now(self, kind, f):
        best = max((e for e in enumerate(self.ev[kind]) if e[1][0] <= f), key=lambda e: (e[1][0], e[0]))[1]
        return best

    def pose(self, f):
        since_a, arms = self._now('arms', f); since_f, face = self._now('face', f)
        x, walking, bob, lean = self.x, None, 0.0, 0.0
        for f0, f1, x0, x1 in sorted(self.walks):
            if f >= f1: x = x1
            elif f >= f0:
                x = x0 + (x1 - x0)*(f - f0)/(f1 - f0); i = (f - f0)//4
                walking = (f - f0)//3 % 8
            elif f < sorted(self.walks)[0][0]: x = x0
        if any(a <= f < b for a, b in self.talks) and (f//4) % 2 == 0: face = 'talk'
        if any(b <= f < b + 3 for b in self.blinks): face = 'blink'
        for h0, h, n in self.hops:
            if h0 <= f < h0 + n: bob += h*math.sin(math.pi*(f - h0)/n)
        # Original full drawings for walking and standing; layered parts only for arm gestures.
        parts = [c for d in (self.legs, self.arm, self.head) for c in d.values()] + [self.body] + self.cycle
        if walking is not None: show = [self.cycle[walking]]
        elif arms == 'hang' and not (since_a > 0 and f - since_a < 3): show = [self.cycle[0]] + ([] if face == 'deadpan' else [self.head[face]])
        else:
            pose = arms
            if since_a > 0 and f - since_a < 3:      # 3-frame in-between on every arm change
                before = max((e for e in self.ev['arms'] if e[0] < since_a), key=lambda e: e[0])[1]
                pose = (arms if arms != 'hang' else before) + '_mid'
            show = [self.legs['stand'], self.body, self.arm[pose], self.head[face]] if pose in self.arm else [self.cycle[0], self.head[face]]
        visible = {o for o, _ in show}
        neck = (PIV[1] - NECK[1])*self.H/HPX
        heads = {o for o, _ in self.head.values()}
        for o, depth in parts:
            o.hide_render = o not in visible
            o.scale = (self.facing, 1, 1); o.location = (x, self.y + depth, bob + (neck if o in heads else 0))
