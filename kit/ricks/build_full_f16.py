# Ricks-style Short "The Tower Built Loose" (~37 s, 12 shots). Everything is built by this script.
# Run:  blender -b --factory-startup -y -P build_full.py -- stills <tag> 1:20,2:60,...
#       blender -b --factory-startup -y -P build_full.py -- anim   <tag> 1,2,3
import bpy, bmesh, math, os, sys, random, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "stills"
TAG = argv[1] if len(argv) > 1 else "f1"
ARG = argv[2] if len(argv) > 2 else ""
BASE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(BASE, "assets")
OUT = os.path.join(BASE, "render"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, f"log_{MODE}_{TAG}_{ARG.replace(':','-').replace(',','_')[:40]}.txt"), "w")
def log(*a):
    LOG.write(" ".join(str(x) for x in a) + "\n"); LOG.flush()

LEN = {1: 1150}
MARGIN = 6
def G(s, f):
    return s * 1000 + 100 + int(round(f))
RND = random.Random(3)
INKW = 1.7          # set outlines thicker, like the reference ink sets
S = 0.0013          # metres per character pixel
HEADS = 1.2         # heads bigger than drawn (Mabel/Gus proportions)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 100
sc.render.engine = "BLENDER_EEVEE"
ee = sc.eevee
def tryset(obj, attr, val):
    try:
        setattr(obj, attr, val)
    except Exception as e:
        log("skip", attr, e)
tryset(ee, "taa_render_samples", 32)
tryset(ee, "use_raytracing", True)
tryset(ee, "use_shadows", True)
tryset(ee, "shadow_ray_count", 2)
tryset(ee, "shadow_step_count", 8)
tryset(ee, "fast_gi_method", "GLOBAL_ILLUMINATION")
tryset(ee, "use_fast_gi", True)
tryset(sc.render, "use_motion_blur", True)
tryset(sc.render, "motion_blur_shutter", 0.25)
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"

# ================================================================ animation helpers
def fcurves_of(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        pass
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception as e:
        log("fcurves fail", e)
        return []

def set_interp(idblock, path=None, interp="BEZIER"):
    for fc in fcurves_of(idblock):
        if path is None or fc.data_path == path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp

def add_noise(idblock, path, index, strength, scale):
    for fc in fcurves_of(idblock):
        if fc.data_path == path and fc.array_index == index:
            m = fc.modifiers.new("NOISE")
            m.strength, m.scale = strength, scale
            m.phase = RND.uniform(0, 100)
            return True
    log("noise: no fcurve", idblock.name, path, index)
    return False

def key(obj, path, g, val, idx=None):
    if idx is None:
        setattr(obj, path, val)
        obj.keyframe_insert(path, frame=g)
    else:
        getattr(obj, path)[idx] = val
        obj.keyframe_insert(path, index=idx, frame=g)

def jkey(obj, path, s, val, idx=None):
    """hold the previous value until just before scene s, then jump to val"""
    g = G(s, -40)
    if idx is None:
        obj.keyframe_insert(path, frame=g - 1)
    else:
        obj.keyframe_insert(path, index=idx, frame=g - 1)
    key(obj, path, g, val, idx)

VIS = {}
def vis(obj, g0, g1):
    VIS.setdefault(obj.name, (obj, []))[1].append((g0, g1))
def span(s, f0=None, f1=None):
    return (G(s, -45 if f0 is None else f0), G(s, LEN[s] + 45 if f1 is None else f1))
def vis_scene(obj, s, f0=None, f1=None):
    vis(obj, *span(s, f0, f1))
def vis_finalize():
    for name, (obj, ranges) in VIS.items():
        frames = sorted({0} | {r[0] for r in ranges} | {r[1] for r in ranges})
        for f in frames:
            on = any(a <= f < b for a, b in ranges)
            obj.hide_render = not on; obj.hide_viewport = not on
            obj.keyframe_insert("hide_render", frame=f); obj.keyframe_insert("hide_viewport", frame=f)
        set_interp(obj, "hide_render", "CONSTANT"); set_interp(obj, "hide_viewport", "CONSTANT")

# ================================================================ mesh + material helpers
IMG = {}
def img(rel):
    if rel not in IMG:
        IMG[rel] = bpy.data.images.load(os.path.join(A, rel), check_existing=True)
    return IMG[rel]
def link(o):
    sc.collection.objects.link(o); return o
def mesh_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me))
def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def no_shadow(o):
    tryset(o, "visible_shadow", False); return o

def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")
def _mat_ink():
    m, nt, out = new_mat("ink")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.0262, 0.0137, 0.0284, 1)
    nt.links.new(em.outputs[0], out.inputs[0]); m.use_backface_culling = True
    tryset(m, "use_backface_culling_shadow", True)
    return m
INK = _mat_ink()
def outline(o, w):
    o.data.materials.append(INK)
    md = o.modifiers.new("ink", "SOLIDIFY")
    md.thickness = w * INKW; md.offset = 1.0; md.use_flip_normals = True; md.use_rim = False
    md.material_offset = len(o.data.materials) - 1; md.material_offset_rim = len(o.data.materials) - 1

def box(name, x0, x1, y0, y1, z0, z1, mat, ink=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = (x0 + x1) / 2 + v.co.x * (x1 - x0); v.co.y = (y0 + y1) / 2 + v.co.y * (y1 - y0); v.co.z = (z0 + z1) / 2 + v.co.z * (z1 - z0)
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def rbox(name, x0, x1, y0, y1, z0, z1, mat, r=0.03, ink=0.0, seg=4):
    """box with rounded, smooth edges (bevel + weighted normals), then the ink hull"""
    o = box(name, x0, x1, y0, y1, z0, z1, mat)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = min(r, 0.49 * min(x1 - x0, y1 - y0, z1 - z0)); bv.segments = seg
    for p in o.data.polygons: p.use_smooth = True
    try:
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    except Exception as e:
        log("wn", e)
    if ink: outline(o, ink)
    return o
def lbox(name, sx, sy, sz, mat, ink=0.0):
    """box centred on its own origin (for animated props)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def cyl(name, x, y, z0, z1, r, mat, verts=24, r_top=None, ink=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r_top is None else r_top, depth=z1 - z0)
    for v in bm.verts:
        v.co += Vector((x, y, (z0 + z1) / 2))
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    if ink: outline(o, ink)
    return o
def ball(name, r, mat, ink=0.0, sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    o = mesh_obj(name, bm); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    if ink: outline(o, ink)
    return o
def quad(name, loc, w, h, mat, rot=(0, 0, 0)):
    """quad in its local XZ plane, centred on its origin, facing -Y"""
    bm = bmesh.new()
    vs = [bm.verts.new((-w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, -h / 2)), bm.verts.new((w / 2, 0, h / 2)), bm.verts.new((-w / 2, 0, h / 2))]
    f = bm.faces.new(vs); lay = bm.loops.layers.uv.new("UVMap")
    for lp, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[lay].uv = c
    o = mesh_obj(name, bm); o.data.materials.append(mat); o.location = loc; o.rotation_euler = rot
    return o

REF = bpy.data.objects.new("TexRef", None); link(REF)
def mat_tex(name, rel, scale=1.0, tint=(1, 1, 1), rough=0.85, emit=0.0, box_proj=True, alpha=False):
    m, nt, out = new_mat(name)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough
    tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.15)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.interpolation = "Cubic"
    if box_proj:
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = REF
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], ti.inputs[0])
        ti.projection = "BOX"; ti.projection_blend = 0.1
    else:
        ti.extension = "CLIP"
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], bsdf.inputs["Base Color"])
    if emit:
        nt.links.new(mul.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(ti.outputs["Alpha"], bsdf.inputs["Alpha"]); tryset(m, "use_transparent_shadow", True)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m
def mat_flat(name, rgb, rough=0.8, emit=0.0, emit_rgb=None, alpha=1.0, metal=0.0):
    m, nt, out = new_mat(name)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1); bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.15)
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*(emit_rgb or rgb), 1); bsdf.inputs["Emission Strength"].default_value = emit
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m
def mat_emit_img(name, rel, strength=1.0, tint=(1, 1, 1), alpha=True):
    m, nt, out = new_mat(name)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.extension = "CLIP"
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs["Color"])
    if alpha: nt.links.new(ti.outputs["Alpha"], mix.inputs[0])
    else: mix.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    tryset(m, "use_transparent_shadow", True)
    return m
def mat_char(name, rel, tint):
    """self-lit toon card: emission 0.86 * tex * tint + lit base at 18%; alpha-clipped so it casts a silhouette shadow"""
    m, nt, out = new_mat(name)
    ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = img(rel); ti.extension = "CLIP"
    rgb = nt.nodes.new("ShaderNodeRGB"); rgb.name = "TINT"; rgb.outputs[0].default_value = (*tint, 1)
    mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    nt.links.new(ti.outputs["Color"], mul.inputs[0]); nt.links.new(rgb.outputs[0], mul.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 0.86
    nt.links.new(mul.outputs[0], em.inputs["Color"])
    dim = nt.nodes.new("ShaderNodeVectorMath"); dim.operation = "SCALE"; dim.inputs["Scale"].default_value = 0.18
    nt.links.new(ti.outputs["Color"], dim.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(dim.outputs[0], bsdf.inputs["Color"])
    add = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(bsdf.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ti.outputs["Alpha"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0]); tryset(m, "use_transparent_shadow", True)
    return m
def mat_gradient_emit(name, top, bottom, a_top=1.0, a_bot=1.0, strength=1.0):
    m, nt, out = new_mat(name)
    uv = nt.nodes.new("ShaderNodeUVMap"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*bottom, a_bot); ramp.color_ramp.elements[1].color = (*top, a_top)
    nt.links.new(sep.outputs["Y"], ramp.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Alpha"], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


try:

    # ================================================================ procedural materials (sharp at any distance)
    def _rgb(c):
        return srgb(c) if isinstance(c, str) else c
    def mat_proc(name, c1, c2, scale=3.0, stretch=(1, 1, 1), bump=0.25, rough=0.8, detail=6.0, emit=0.0, c3=None, metal=0.0):
        m, nt, out = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = detail
        tryset(nz.inputs["Roughness"], "default_value", 0.62)
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.34; ramp.color_ramp.elements[1].position = 0.68
        ramp.color_ramp.elements[0].color = (*_rgb(c1), 1); ramp.color_ramp.elements[1].color = (*_rgb(c2), 1)
        if c3:
            e = ramp.color_ramp.elements.new(0.52); e.color = (*_rgb(c3), 1)
        nt.links.new(nz.outputs[0], ramp.inputs[0])
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metal
        tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.25)
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
            nt.links.new(nz.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        if emit:
            nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emit
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        return m
    def mat_stripes(name, c1, c2, scale=6.0, axis=2, bump=0.5, rough=0.6):
        """bands along one axis of the object (roof tiles, planks)"""
        m, nt, out = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        wv = nt.nodes.new("ShaderNodeMath"); wv.operation = "MULTIPLY"; wv.inputs[1].default_value = scale
        nt.links.new(sep.outputs[axis], wv.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(wv.outputs[0], fr.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*_rgb(c1), 1); ramp.color_ramp.elements[1].color = (*_rgb(c2), 1)
        ramp.color_ramp.elements[0].position = 0.08; ramp.color_ramp.elements[1].position = 0.75
        nt.links.new(fr.outputs[0], ramp.inputs[0])
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.04
        nt.links.new(fr.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        return m

    M_WOOD = mat_proc("wood", "#8A5A2E", "#C98F52", 2.2, (1, 1, 14), 0.35, 0.6, c3="#A8733C")
    M_WOODD = mat_proc("woodDark", "#4A2C1A", "#7A4A28", 2.2, (1, 1, 14), 0.35, 0.6)
    M_WOODR = mat_proc("woodRed", "#7A261E", "#B8452F", 2.0, (1, 1, 10), 0.25, 0.5)
    M_WOODP = mat_proc("woodPale", "#C9A070", "#F0D3A0", 2.4, (14, 1, 1), 0.3, 0.6, c3="#DDB888")
    M_PLAST = mat_proc("plaster", "#E9DEC6", "#FBF4E2", 1.2, bump=0.08, rough=0.9)
    M_STONE = mat_proc("stone", "#7C7A78", "#C6BFB2", 1.6, bump=0.55, rough=0.85, c3="#A39C92")
    M_STONED = mat_proc("stoneDark", "#55524E", "#8E877C", 2.0, bump=0.6, rough=0.9)
    M_DIRT = mat_proc("dirt", "#8C6A44", "#C9A26C", 0.55, bump=0.5, rough=0.95, c3="#AA8456", detail=9)
    M_PATH = mat_proc("path", "#B89468", "#E2C592", 0.9, bump=0.35, rough=0.95)
    M_GRASSG = mat_proc("grassGround", "#4C7A34", "#8DB04A", 0.35, bump=0.3, rough=1.0, c3="#6A9A3E")
    M_TILE = mat_stripes("tile", "#23364A", "#4A7088", 26.0, 0, 0.8, 0.45)
    M_TILE2 = mat_stripes("tile2", "#4A2530", "#8A4450", 22.0, 0, 0.8, 0.5)
    M_GOLD = mat_flat("gold", srgb("#F2C24A"), 0.3, emit=0.25, metal=0.9)
    M_RED = mat_flat("redcloth", srgb("#C8322C"), 0.75, emit=0.12)
    M_REDD = mat_flat("redDark", srgb("#7E1C22"), 0.8)
    M_INDIGO = mat_flat("indigo", srgb("#2C3E9A"), 0.75, emit=0.12)
    M_CREAM = mat_flat("cream", srgb("#F4E9CF"), 0.8, emit=0.1)
    M_PAPER = mat_flat("paper", srgb("#FFE2A0"), 0.6, emit=3.2, emit_rgb=srgb("#FFB85A"))
    M_PAPERW = mat_flat("paperW", srgb("#FFF3D6"), 0.6, emit=0.9, emit_rgb=srgb("#FFD9A0"))
    M_DARK = mat_flat("darkwin", srgb("#2A2030"), 0.6)
    M_BAMBOO = mat_stripes("bamboo", "#6E8A30", "#C2CC6A", 9.0, 2, 0.5, 0.4)
    M_ROPE = mat_proc("rope", "#B08A4A", "#E2C07A", 30, bump=0.6, rough=0.9)
    M_PINE = mat_proc("pine", "#1F5A3A", "#4C9A52", 5.0, bump=0.5, rough=0.95, emit=0.05)
    M_CHERRY = mat_proc("cherry", "#F08AB0", "#FFD6E6", 6.0, bump=0.4, rough=0.9, emit=0.22)
    M_BARK = mat_proc("bark", "#3A2620", "#6A4A38", 6, (1, 1, 0.2), 0.7, 0.9)
    M_HILL = mat_proc("hill", "#3E6E50", "#7FA86A", 0.05, bump=0.0, rough=1.0, emit=0.12)
    M_HILLF = mat_proc("hillFar", "#5A78B0", "#8FA8D8", 0.03, bump=0.0, rough=1.0, emit=0.35)
    M_IRON = mat_flat("iron", srgb("#3A3A48"), 0.4, metal=0.8)
    M_SNOW = mat_flat("snowcap", srgb("#F4F6FF"), 0.8, emit=0.5)

    # ================================================================ sky dome (gradient + drifting clouds), keyed per look
    def _sky():
        m, nt, out = new_mat("skyM")
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.5; mr.inputs[2].default_value = 0.85
        nt.links.new(sep.outputs["Z"], mr.inputs[0])
        hor = nt.nodes.new("ShaderNodeRGB"); hor.name = "HOR"; zen = nt.nodes.new("ShaderNodeRGB"); zen.name = "ZEN"; cl = nt.nodes.new("ShaderNodeRGB"); cl.name = "CLOUD"
        mix = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(mr.outputs[0], mix.inputs[0]); nt.links.new(hor.outputs[0], mix.inputs[1]); nt.links.new(zen.outputs[0], mix.inputs[2])
        mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "CLMAP"; mp.inputs["Scale"].default_value = (2.2, 2.2, 9.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 9
        tryset(nz.inputs["Roughness"], "default_value", 0.62)
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.name = "CLRAMP"; cr.color_ramp.elements[0].position = 0.5; cr.color_ramp.elements[1].position = 0.68
        nt.links.new(nz.outputs[0], cr.inputs[0])
        mix2 = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(cr.outputs[0], mix2.inputs[0]); nt.links.new(mix.outputs[0], mix2.inputs[1]); nt.links.new(cl.outputs[0], mix2.inputs[2])
        em = nt.nodes.new("ShaderNodeEmission"); em.name = "EM"; nt.links.new(mix2.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=190)
        for f in bm.faces: f.normal_flip()
        o = no_shadow(mesh_obj("skydome", bm)); o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True
        return nt
    SKY = _sky()
    key(SKY.nodes["CLMAP"].inputs["Location"], "default_value", 1, (0, 0, 0)); key(SKY.nodes["CLMAP"].inputs["Location"], "default_value", 13000, (1.6, 0.5, 0))
    sun_disk = no_shadow(ball("sundisk", 7.0, mat_flat("sunM", (1, 0.9, 0.6), 0.5, emit=9.0, emit_rgb=(1.0, 0.82, 0.5)), sub=3))

    # ================================================================ small builders
    def P(name, loc=(0, 0, 0)):
        e = link(bpy.data.objects.new(name, None)); e.location = loc; return e
    def par(o, p):
        o.parent = p; return o
    def smooth(o):
        for p in o.data.polygons: p.use_smooth = True
        return o
    def beam(name, p0, p1, r, mat, verts=10):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=d.length)
        o = smooth(mesh_obj(name, bm)); o.data.materials.append(mat)
        o.location = (p0 + p1) / 2; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
        return o

    def lantern_post(nm, x, y, h=2.5, lit=True, side=1):
        rbox(nm + "_p", x - 0.06, x + 0.06, y - 0.06, y + 0.06, 0, h, M_WOODD, r=0.015)
        rbox(nm + "_arm", min(x, x + side * 0.6) - 0.02, max(x, x + side * 0.6) + 0.02, y - 0.035, y + 0.035, h - 0.2, h - 0.12, M_WOODD, r=0.01)
        sw = P(nm + "_sw", (x + side * 0.5, y, h - 0.2))
        par(beam(nm + "_str", (0, 0, 0), (0, 0, -0.25), 0.008, M_IRON, 6), sw)
        par(smooth(cyl(nm + "_cap", 0, 0, -0.3, -0.25, 0.1, M_DARK, verts=16)), sw)
        lb = par(ball(nm + "_ball", 0.2, M_PAPER, sub=3), sw); lb.location = (0, 0, -0.5); lb.scale = (0.85, 0.85, 1.2)
        par(smooth(cyl(nm + "_bot", 0, 0, -0.76, -0.72, 0.09, M_DARK, verts=16)), sw)
        for k in range(4):
            rg = par(smooth(cyl(nm + f"_rib{k}", 0, 0, -0.66 + k * 0.1, -0.652 + k * 0.1, 0.175 - abs(k - 1.5) * 0.02, M_REDD, verts=16)), sw)
        ld = bpy.data.lights.new(nm + "_L", "POINT"); ld.color = srgb("#FFB060"); ld.energy = 0; ld.shadow_soft_size = 0.25
        tryset(ld, "shadow_maximum_resolution", 0.006); ld.use_shadow = False
        lo = link(bpy.data.objects.new(nm + "_L", ld)); lo.parent = sw; lo.location = (0, -0.05, -0.5)
        LAMPS.append(ld); SWINGS.append(sw)
        return sw
    LAMPS = []; SWINGS = []

    def barrel(nm, x, y, s_=1.0):
        e = P(nm, (x, y, 0)); e.scale = (s_,) * 3
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0)
        for v in bm.verts:
            v.co.z = max(-0.72, min(0.72, v.co.z)); v.co.x *= 0.33; v.co.y *= 0.33; v.co.z = v.co.z * 0.6 + 0.44
        o = par(smooth(mesh_obj(nm + "_b", bm)), e); o.data.materials.append(M_WOOD)
        for z in (0.16, 0.44, 0.72):
            par(smooth(cyl(f"{nm}_h{z}", 0, 0, z - 0.02, z + 0.02, 0.335 if z == 0.44 else 0.3, M_ROPE, verts=20)), e)
        return e
    def crate(nm, x, y, s_=0.6, rot=0.0, z=0.0):
        e = P(nm, (x, y, z)); e.rotation_euler = (0, 0, rot)
        par(rbox(nm + "_c", -s_ / 2, s_ / 2, -s_ / 2, s_ / 2, 0, s_, M_WOODP, r=0.015), e)
        for a in (-1, 1):
            par(rbox(f"{nm}_e{a}", -s_ / 2 - 0.012, s_ / 2 + 0.012, a * s_ / 2 - 0.02, a * s_ / 2 + 0.02, 0, s_ + 0.012, M_WOOD, r=0.008), e)
            par(rbox(f"{nm}_f{a}", a * s_ / 2 - 0.02, a * s_ / 2 + 0.02, -s_ / 2 - 0.012, s_ / 2 + 0.012, 0, s_ + 0.012, M_WOOD, r=0.008), e)
        return e

    # ================================================================ lights
    sun_d = bpy.data.lights.new("sun", "SUN"); sun_d.angle = math.radians(5)
    tryset(sun_d, "shadow_maximum_resolution", 0.012)
    sun = link(bpy.data.objects.new("sun", sun_d)); sun.rotation_mode = "QUATERNION"
    fill_d = bpy.data.lights.new("fill", "AREA"); fill_d.color = srgb("#8FA6FF"); fill_d.size = 14; fill_d.use_shadow = False
    fo = link(bpy.data.objects.new("fill", fill_d)); fo.location = (0, -7, 6); fo.rotation_euler = (math.radians(62), 0, 0)
    w = bpy.data.worlds.new("world"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    # haze box (never a world volume)
    def _fog():
        m = bpy.data.materials.new("fogM"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.name = "VOL"
        v.inputs["Density"].default_value = 0.006; v.inputs["Color"].default_value = (*srgb("#FFE2C0"), 1)
        nt.links.new(v.outputs[0], out.inputs["Volume"])
        o = box("fogbox", -90, 90, -30, 130, 0, 30, m); tryset(o, "visible_shadow", False)
        tryset(ee, "volumetric_end", 150.0); tryset(ee, "volumetric_tile_size", "8"); tryset(ee, "volumetric_samples", 32)
        return v
    try:
        FOG = _fog()
    except Exception as e:
        FOG = None; log("fog fail", e)


    # ================================================================ SHIP DECK IN A STORM (everything on SHIP so the whole deck rolls)
    SHIP = P("SHIP", (0, 0, 0)); SHIP.rotation_mode = "XYZ"
    def S_(o):
        o.parent = SHIP; return o
    M_DECK = mat_proc("deck", "#6E4426", "#B07A44", 2.4, (1, 14, 1), 0.35, 0.32, c3="#8E5C32")      # wet: low roughness
    M_DECKD = mat_proc("deckDark", "#3A2416", "#6A4228", 2.4, (1, 14, 1), 0.35, 0.4)
    M_HULL = mat_proc("hull", "#3A2218", "#6E3E26", 2.0, (1, 12, 1), 0.4, 0.5, c3="#52301E")
    M_HULLR = mat_proc("hullRed", "#6A1C18", "#A8382A", 2.0, (1, 10, 1), 0.3, 0.45)
    M_SAIL = mat_proc("sail", "#CDBE9C", "#F2E6C8", 1.4, (1, 1, 4), 0.25, 0.85, c3="#E0D2B0")
    M_BRASS = mat_flat("brass", srgb("#C8923A"), 0.25, emit=0.08, metal=0.85)
    M_BLACKI = mat_flat("blackIron", srgb("#24222C"), 0.35, metal=0.7)
    M_ROPE2 = mat_proc("rope2", "#8E6A38", "#D2AE6C", 40, bump=0.8, rough=0.9)
    M_ROCK = mat_proc("rock", "#2E3040", "#5A5C70", 0.8, bump=0.6, rough=0.9)
    M_LH = mat_stripes("lhouse", "#E8E2D6", "#B8302A", 5.0, 2, 0.2, 0.6)

    DECK_X, Y0, Y1 = 3.4, -7.0, 15.0
    # planks with tiny gaps and random length offsets
    k = 0; x = -DECK_X
    while x < DECK_X - 0.01:
        w_ = 0.21; y = Y0 + RND.uniform(-0.6, 0)
        while y < Y1:
            L_ = RND.uniform(2.2, 4.0); y2 = min(Y1, y + L_)
            S_(rbox(f"plank{k}", x + 0.008, x + w_ - 0.008, y + 0.01, y2 - 0.01, -0.06, 0.0, M_DECK if k % 4 else M_DECKD, r=0.006)); k += 1
            y = y2
        x += w_
    S_(box("deckbase", -DECK_X - 0.05, DECK_X + 0.05, Y0, Y1, -0.3, -0.06, M_DECKD))
    # bulwarks (hull sides rising above deck), with a red strake, posts and a top rail
    for sx in (-1, 1):
        xo = sx * (DECK_X + 0.12)
        S_(box(f"hullside{sx}", xo - 0.12, xo + 0.12, Y0, Y1, -3.0, 0.55, M_HULL))
        S_(box(f"strake{sx}", xo + sx * 0.12 - 0.02, xo + sx * 0.12 + 0.02, Y0, Y1, -0.55, -0.25, M_HULLR))
        S_(rbox(f"toprail{sx}", xo - 0.16, xo + 0.16, Y0, Y1, 0.55, 0.66, M_DECKD, r=0.03))
        yy = Y0 + 0.4
        while yy < Y1:
            S_(rbox(f"post{sx}_{yy:.1f}", xo - sx * 0.2 - 0.06, xo - sx * 0.2 + 0.06, yy - 0.06, yy + 0.06, 0, 0.62, M_DECKD, r=0.015)); yy += 1.1
        # rope coils hanging on belaying pins
        for yy in (0.6, 6.5, 11.0):
            for j in range(3):
                pin = S_(beam(f"pin{sx}{yy}{j}", (xo - sx * 0.2, yy + j * 0.25, 0.5), (xo - sx * 0.2, yy + j * 0.25, 1.05), 0.022, M_WOODP, 8))
    # stern wall with a door + lanterns, bow rising
    S_(box("sternwall", -DECK_X, DECK_X, Y0 - 0.25, Y0, 0, 2.6, M_HULL))
    S_(rbox("sterndoor", -0.55, 0.55, Y0 + 0.01, Y0 + 0.05, 0, 1.9, M_HULLR, r=0.03))
    S_(box("bowdeck", -DECK_X, DECK_X, Y1 - 3.0, Y1, 0, 0.9, M_DECK))
    # main mast, yard, furled sail, crow's nest
    MAST = Vector((0.0, 5.0, 0))
    S_(smooth(cyl("mast", MAST.x, MAST.y, -0.2, 16.0, 0.24, M_WOODD, verts=20, r_top=0.15)))
    for z in (1.0, 1.3, 6.0, 10.0):
        S_(smooth(cyl(f"mastband{z}", MAST.x, MAST.y, z, z + 0.08, 0.25, M_BLACKI, verts=20)))
    S_(beam("yard", (-5.0, MAST.y, 8.2), (5.0, MAST.y, 8.2), 0.11, M_WOODD))
    S_(beam("yard2", (-3.8, MAST.y, 12.6), (3.8, MAST.y, 12.6), 0.08, M_WOODD))
    for i in range(9):
        sb = S_(ball(f"sailfurl{i}", 0.32, M_SAIL, sub=2)); sb.location = (-4.2 + i * 1.05, MAST.y + 0.05, 7.95); sb.scale = (1.9, 0.8, 0.75)
    S_(smooth(cyl("nest", MAST.x, MAST.y, 13.4, 14.0, 0.75, M_WOODD, verts=20)))
    # shrouds (rigging) from the mast to both rails, with ratlines
    for sx in (-1, 1):
        for j in range(4):
            y_ = MAST.y - 1.4 + j * 0.6
            S_(beam(f"shroud{sx}{j}", (sx * (DECK_X + 0.1), y_, 0.8), (MAST.x + sx * 0.25, MAST.y, 13.2), 0.018, M_ROPE2, 6))
        for z in [1.4 + 0.55 * i for i in range(14)]:
            t = (z - 0.8) / 12.4; xa = sx * (DECK_X + 0.1) * (1 - t) + sx * 0.25 * t
            S_(beam(f"ratline{sx}{z:.1f}", (xa, MAST.y - 1.4 * (1 - t), z), (xa, MAST.y + 0.4 * (1 - t), z), 0.012, M_ROPE2, 5))
    S_(beam("stay_fore", (0, MAST.y, 13.8), (0, Y1 + 2.5, 1.5), 0.025, M_ROPE2, 6))
    S_(beam("stay_aft", (0, MAST.y, 13.0), (0, Y0, 2.6), 0.025, M_ROPE2, 6))
    # the clinging rope the sailor holds (mast to deck)
    S_(beam("cling", (0.95, 4.7, 0.05), (0.15, MAST.y - 0.15, 4.5), 0.035, M_ROPE2, 8))
    # cannons along the port rail
    def cannon(nm, x, y, side):
        e = S_(P(nm, (x, y, 0)))
        par(rbox(nm + "_car", -0.38, 0.38, -0.32, 0.32, 0.1, 0.42, M_WOODD, r=0.03), e)
        for wy in (-0.24, 0.24):
            for wx in (-0.42, 0.42):
                wh = par(smooth(cyl(f"{nm}_w{wx}{wy}", 0, 0, -0.05, 0.05, 0.16, M_WOODD, verts=16)), e); wh.rotation_euler = (0, math.radians(90), 0); wh.location = (wx, wy, 0.16)
        br = par(smooth(cyl(nm + "_barrel", 0, 0, -0.55, 0.75, 0.15, M_BLACKI, verts=20, r_top=0.12)), e)
        br.rotation_euler = (0, math.radians(90 * side), 0); br.location = (0.05 * side, 0, 0.55)
        return e
    for i, y in enumerate((-3.5, 1.0, 9.0)):
        cannon(f"cannonP{i}", -DECK_X + 0.7, y, -1)
    cannon("cannonS", DECK_X - 0.7, 9.0, 1)
    # barrels, crates, a cargo stack, coiled rope, bucket, bell, ship's wheel, hatch grating
    def bar(nm, x, y, s_=1.0, z=0.0):
        e = barrel(nm, x, y, s_); e.location.z = z; return S_(e)
    for nm, x, y, s_ in (("b1", -2.5, 3.2, 1.0), ("b2", -2.0, 3.6, 0.9), ("b3", -2.75, 4.1, 1.0), ("b4", 2.3, 6.9, 1.0), ("b5", 2.7, 7.5, 0.85), ("b6", -1.5, -2.5, 0.95)):
        bar(nm, x, y, s_)
    bar("b7", -2.35, 3.7, 0.9, 0.9)
    for nm, x, y, s_, r_, z in (("c1", -2.4, 6.2, 0.7, 0.2, 0), ("c2", -1.6, 6.6, 0.6, -0.1, 0), ("c3", -2.1, 6.4, 0.55, 0.5, 0.7), ("c4", 1.6, -1.6, 0.6, 0.3, 0)):
        S_(crate(nm, x, y, s_, r_, z))
    def coil(nm, x, y, n=5, r0=0.42):
        for i in range(n):
            cu = bpy.data.curves.new(f"{nm}{i}", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("NURBS"); pts = 16
            sp.points.add(pts - 1)
            for j in range(pts):
                a = j / pts * 6.283; rr = r0 - i * 0.065
                sp.points[j].co = (x + rr * math.cos(a), y + rr * math.sin(a), 0.05 + i * 0.065, 1)
            sp.use_cyclic_u = True; cu.bevel_depth = 0.035; cu.bevel_resolution = 3
            o = S_(link(bpy.data.objects.new(f"{nm}{i}", cu))); o.data.materials.append(M_ROPE2)
    coil("coilA", 1.3, 3.4); coil("coilB", -2.6, -1.2, 4, 0.36); coil("coilC", 2.7, 9.9, 4, 0.34)
    bk = S_(P("bucket", (1.9, 2.6, 0)))
    par(smooth(cyl("bucket_b", 0, 0, 0, 0.36, 0.2, M_WOOD, verts=20, r_top=0.24)), bk)
    for z in (0.06, 0.3): par(smooth(cyl(f"bucket_h{z}", 0, 0, z, z + 0.03, 0.235, M_BLACKI, verts=20)), bk)
    S_(rbox("hatch", -1.2, 1.2, 1.6, 3.0, 0, 0.22, M_DECKD, r=0.03))
    for i in range(9): S_(rbox(f"grate{i}", -1.1 + i * 0.27, -1.0 + i * 0.27, 1.65, 2.95, 0.22, 0.26, M_WOODP, r=0.01))
    bell = S_(P("bell", (-0.6, Y0 + 0.9, 0)))
    par(beam("bell_post", (0, 0, 0), (0, 0, 2.2), 0.06, M_WOODD), bell)
    par(smooth(cyl("bell_bell", 0, 0.0, 1.6, 2.0, 0.2, M_BRASS, verts=20, r_top=0.1)), bell)
    wh = S_(P("wheel", (0.9, Y0 + 1.2, 0)))
    par(rbox("wheel_ped", -0.12, 0.12, -0.12, 0.12, 0, 1.1, M_WOODD, r=0.03), wh)
    for i in range(8):
        a = i / 8 * 6.283
        par(beam(f"spoke{i}", (0, -0.15, 1.35), (0.62 * math.cos(a), -0.15, 1.35 + 0.62 * math.sin(a)), 0.025, M_WOODP, 6), wh)
    par(smooth(cyl("wheel_rim", 0, 0, -0.03, 0.03, 0.48, M_WOOD, verts=28)), wh).rotation_euler = (math.radians(90), 0, 0)
    wh.children[-1].location = (0, -0.15, 1.35)
    # lanterns on posts along both rails (warm pools on the wet deck)
    for i, (x, y, sd) in enumerate(((2.95, -0.8, -1), (-2.95, 2.0, 1), (2.95, 8.4, -1), (-2.95, 10.5, 1), (0.6, Y0 + 0.4, 1))):
        sw = lantern_post(f"lan{i}", x, y, 2.3, side=sd)
    for o in list(bpy.data.objects):
        if o.name.startswith("lan") and o.parent is None: o.parent = SHIP
    for o in list(bpy.data.objects):
        if (o.name.startswith("b") and o.name[1:2].isdigit() or o.name.startswith(("c1", "c2", "c3", "c4"))) and o.parent is None and o.type == "EMPTY":
            o.parent = SHIP
    # hanging net with floats and a flag at the stern
    S_(quad("flag", (0, Y0 - 0.2, 4.6), 1.3, 0.8, mat_flat("flagM", srgb("#B8302A"), 0.8, emit=0.15), rot=(0, 0, math.radians(90))))
    S_(beam("flagpole", (0, Y0 - 0.2, 2.6), (0, Y0 - 0.2, 5.2), 0.03, M_WOODD, 6))

    # ================================================================ THE SEA (ocean modifier) + an oil slick that rides the same waves
    def ocean_obj(name, mat, z):
        me = bpy.data.meshes.new(name); o = link(bpy.data.objects.new(name, me)); o.location = (0, 10, z)
        md = o.modifiers.new("Ocean", "OCEAN")
        for a, v in (("geometry_mode", "GENERATE"), ("resolution", 14), ("spatial_size", 60), ("repeat_x", 4), ("repeat_y", 4), ("size", 1.0),
                     ("wave_scale", 1.6), ("choppiness", 1.4), ("wind_velocity", 22.0), ("wave_alignment", 0.35), ("wave_direction", 0.6), ("depth", 200.0),
                     ("random_seed", 7), ("use_normals", True)):
            tryset(md, a, v)
        o.data.materials.append(mat)
        for p in o.data.polygons: p.use_smooth = True
        return o, md
    def _sea_mat():
        m, nt, out = new_mat("seaM")
        geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.6; mr.inputs[2].default_value = 1.6
        nt.links.new(sep.outputs["Z"], mr.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*srgb("#1C6680"), 1); el[1].position = 0.75; el[1].color = (*srgb("#4ABCCB"), 1)
        e = el.new(0.9); e.color = (*srgb("#BFE4E8"), 1)
        nt.links.new(mr.outputs[0], ramp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8
        nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        fr = nt.nodes.new("ShaderNodeValToRGB"); fr.color_ramp.elements[0].position = 0.58; fr.color_ramp.elements[1].position = 0.7
        nt.links.new(nz.outputs[0], fr.inputs[0])
        fm = nt.nodes.new("ShaderNodeMath"); fm.operation = "MULTIPLY"; nt.links.new(fr.outputs[0], fm.inputs[0]); nt.links.new(mr.outputs[0], fm.inputs[1])
        mix = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(fm.outputs[0], mix.inputs[0]); nt.links.new(ramp.outputs[0], mix.inputs[1]); mix.inputs[2].default_value = (*srgb("#E8F4F6"), 1)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.08
        tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.6)
        nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
        em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY_ADD"; em.inputs[1].default_value = 0.6; em.inputs[2].default_value = 0.32; nt.links.new(fm.outputs[0], em.inputs[0])
        nt.links.new(mix.outputs[0], bsdf.inputs["Emission Color"]); nt.links.new(em.outputs[0], bsdf.inputs["Emission Strength"])
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        return m
    SEA, SEA_MD = ocean_obj("sea", _sea_mat(), -1.7)
    SLICK_C = Vector((5.4, 1.9))          # where the oil lands (world xy)
    def _slick_mat():
        m, nt, out = new_mat("slickM")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (SLICK_C.x, SLICK_C.y, 0)
        flat = nt.nodes.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; flat.inputs[1].default_value = (1, 1, 0)
        nt.links.new(geo.outputs["Position"], flat.inputs[0]); nt.links.new(flat.outputs[0], d.inputs[0])
        rad = nt.nodes.new("ShaderNodeValue"); rad.name = "RAD"; rad.outputs[0].default_value = 0.0
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nt.links.new(geo.outputs["Position"], nz.inputs["Vector"])
        wob = nt.nodes.new("ShaderNodeMath"); wob.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs[0], wob.inputs[0]); wob.inputs[1].default_value = 1.2; wob.inputs[2].default_value = -0.6
        dd = nt.nodes.new("ShaderNodeMath"); dd.operation = "ADD"; nt.links.new(d.outputs["Value"], dd.inputs[0]); nt.links.new(wob.outputs[0], dd.inputs[1])
        edge = nt.nodes.new("ShaderNodeMath"); edge.operation = "SUBTRACT"; nt.links.new(rad.outputs[0], edge.inputs[0]); nt.links.new(dd.outputs[0], edge.inputs[1])
        a = nt.nodes.new("ShaderNodeMapRange"); a.inputs[1].default_value = 0.0; a.inputs[2].default_value = 0.6; a.inputs[3].default_value = 0.0; a.inputs[4].default_value = 0.28
        nt.links.new(edge.outputs[0], a.inputs[0])
        # oily sheen: bands of gold / amber / green-violet interference
        bands = nt.nodes.new("ShaderNodeTexNoise"); bands.inputs["Scale"].default_value = 0.35; bands.inputs["Detail"].default_value = 3.0
        nt.links.new(geo.outputs["Position"], bands.inputs["Vector"])
        br = nt.nodes.new("ShaderNodeValToRGB"); el = br.color_ramp.elements
        el[0].position = 0.3; el[0].color = (*srgb("#E8A838"), 1); el[1].position = 0.75; el[1].color = (*srgb("#FFE27A"), 1); e = el.new(0.55); e.color = (*srgb("#F6C860"), 1)
        nt.links.new(bands.outputs[0], br.inputs[0])
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.04; bsdf.inputs["Metallic"].default_value = 0.3
        nt.links.new(br.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(br.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.9
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(a.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(bsdf.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
        tryset(m, "surface_render_method", "BLENDED")
        return m, rad
    SLICK_M, SLICK_RAD = _slick_mat()
    SLICK, SLICK_MD = ocean_obj("slick", SLICK_M, -1.66)
    no_shadow(SLICK)
    def sea_time():
        for md in (SEA_MD, SLICK_MD):
            o = SEA if md is SEA_MD else SLICK
            o.keyframe_insert('modifiers["Ocean"].time', frame=0) if False else None
        for o in (SEA, SLICK):
            o.modifiers["Ocean"].time = 0.0; o.keyframe_insert('modifiers["Ocean"].time', frame=0)
            o.modifiers["Ocean"].time = 13500 / 30 * 0.9; o.keyframe_insert('modifiers["Ocean"].time', frame=13500)
            for fc in fcurves_of(o):
                if "time" in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    sea_time()
    def waves(s, f, scale, chop=None):
        for o in (SEA, SLICK):
            o.modifiers["Ocean"].wave_scale = scale; o.keyframe_insert('modifiers["Ocean"].wave_scale', frame=G(s, f))
            if chop is not None:
                o.modifiers["Ocean"].choppiness = chop; o.keyframe_insert('modifiers["Ocean"].choppiness', frame=G(s, f))
    def slick(s, f, r):
        SLICK_RAD.outputs[0].default_value = r; SLICK_RAD.outputs[0].keyframe_insert("default_value", frame=G(s, f))

    # ================================================================ horizon: lighthouse on a rock, a far ship, storm rocks
    for i, (x, y, r) in enumerate(((46, 78, 7), (52, 74, 5), (40, 82, 4.5))):
        rk = ball(f"rock{i}", r, M_ROCK, sub=2); rk.location = (x, y, -2.5); rk.scale = (1.3, 1.0, 0.9)
    LH = Vector((47, 78, 3.4))
    cyl("lh_tower", LH.x, LH.y, 3.0, 13.0, 1.4, M_LH, verts=24, r_top=1.0)
    cyl("lh_top", LH.x, LH.y, 13.0, 14.4, 1.15, mat_flat("lhglass", srgb("#FFE2A0"), 0.3, emit=12.0, emit_rgb=srgb("#FFD27A")), verts=16)
    cyl("lh_roof", LH.x, LH.y, 14.4, 15.6, 1.3, M_REDD, verts=16, r_top=0.1)
    lhl = bpy.data.lights.new("lhL", "POINT"); lhl.energy = 30000; lhl.color = srgb("#FFD08A"); lhl.shadow_soft_size = 1.0
    link(bpy.data.objects.new("lhL", lhl)).location = (LH.x, LH.y, 13.7)
    fs = P("farship", (-38, 64, -1.7)); fs.rotation_euler = (0, 0.06, 0.5)
    par(box("fs_hull", -1.4, 1.4, -6, 6, -1, 1.6, M_HULL), fs)
    par(beam("fs_mast", (0, 0, 1.6), (0, 0, 12), 0.15, M_WOODD), fs)
    for z in (5, 8.5):
        q_ = par(quad(f"fs_sail{z}", (0, 0.2, z), 4.5, 3.0, M_SAIL), fs); q_.rotation_euler = (0, 0, math.radians(90))

    # ================================================================ rain: looped streaks around the deck
    def rain(n=1500):
        bm = bmesh.new()
        for i in range(n):
            c0 = Vector((RND.uniform(-9, 12), RND.uniform(-6, 18), RND.uniform(-1.5, 9)))
            for dz in (0, 10):
                c = c0 + Vector((0, 0, dz)); ln = RND.uniform(0.25, 0.5); w_ = 0.005
                v = [bm.verts.new(c + Vector(p)) for p in ((-w_, 0, 0), (w_, 0, 0), (w_ + 0.12, 0, ln), (-w_ + 0.12, 0, ln))]
                bm.faces.new(v)
                v = [bm.verts.new(c + Vector(p)) for p in ((0, -w_, 0), (0, w_, 0), (0.12, w_, ln), (0.12, -w_, ln))]
                bm.faces.new(v)
        o = no_shadow(mesh_obj("rain", bm))
        m, nt, out = new_mat("rainM")
        em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*srgb("#C8DAFF"), 1); em.inputs["Strength"].default_value = 1.6
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mix = nt.nodes.new("ShaderNodeMixShader"); mix.inputs[0].default_value = 0.26
        nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
        tryset(m, "surface_render_method", "BLENDED"); m.use_backface_culling = False
        o.data.materials.append(m)
        key(o, "location", 0, 0.0, 2); key(o, "location", 30, -10.0, 2); key(o, "location", 0, 0.0, 0); key(o, "location", 30, -1.2, 0)
        set_interp(o, "location", "LINEAR")
        for fc in fcurves_of(o):
            if fc.data_path == "location": fc.modifiers.new("CYCLES")
        return o
    RAIN = rain()

    # ================================================================ the oil stream: bezier from the jug spout to the sea
    SC = bpy.data.curves.new("stream", "CURVE"); SC.dimensions = "3D"; SC.bevel_depth = 0.05; SC.bevel_resolution = 4; SC.resolution_u = 24
    SSP = SC.splines.new("BEZIER"); SSP.bezier_points.add(1)
    for bp in SSP.bezier_points: bp.handle_left_type = bp.handle_right_type = "FREE"
    STREAM = no_shadow(link(bpy.data.objects.new("stream", SC)))
    SP_ = SSP.bezier_points
    SC.taper_radius_mode = "OVERRIDE" if hasattr(SC, "taper_radius_mode") else None
    SP_[0].radius = 1.0; SP_[1].radius = 0.55
    STREAM.data.materials.append(mat_flat("oilM", srgb("#F2B840"), 0.05, emit=2.2, emit_rgb=srgb("#FFB840"), metal=0.3))
    def stream_set(s, f, p0, p3, grow=None):
        p0, p3 = Vector(p0), Vector(p3)
        h0 = p0 + Vector((0.35, 0.05, 0.12)); h1 = p3 + Vector((-0.25, 0, 0.9))
        for bp, co, hl, hr in ((SP_[0], p0, p0 - (h0 - p0), h0), (SP_[1], p3, h1, p3 + (p3 - h1))):
            bp.co = co; bp.handle_left = hl; bp.handle_right = hr
            for a in ("co", "handle_left", "handle_right"): bp.keyframe_insert(a, frame=G(s, f))
        if grow is not None:
            SC.bevel_factor_end = grow; SC.keyframe_insert("bevel_factor_end", frame=G(s, f))


    # ================================================================ RIVAL SHIP v2: lofted hull, carved stern castle, lit deck
    RS0 = Vector((-14.0, 28.0, 0.0))
    M_WIN = mat_flat("winLit", srgb("#FFD890"), 0.4, emit=4.0, emit_rgb=srgb("#FFC060"))
    RPAR = P("RPAR", tuple(RS0)); RPAR.rotation_mode = "XYZ"
    RSHIP = P("RSHIP"); RSHIP.parent = RPAR
    def R_(o):
        o.parent = RSHIP; return o
    def mat_planks(name, c1, c2, bands, axis=2, gen=True, rough=0.5, emit=0.0, c3=None):
        """painted planks: horizontal bands with seams + grain noise + bump"""
        m, nt, out = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated" if gen else "Object"], sep.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = bands; nt.links.new(sep.outputs[axis], mul.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(mul.outputs[0], fr.inputs[0])
        seam = nt.nodes.new("ShaderNodeMapRange"); seam.inputs[1].default_value = 0.0; seam.inputs[2].default_value = 0.08; nt.links.new(fr.outputs[0], seam.inputs[0])
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 24.0, 2.0) if axis == 2 else (24.0, 2.0, 2.0)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 8; nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
        el[0].position = 0.3; el[0].color = (*srgb(c1), 1); el[1].position = 0.7; el[1].color = (*srgb(c2), 1)
        if c3: e = el.new(0.5); e.color = (*srgb(c3), 1)
        nt.links.new(nz.outputs[0], ramp.inputs[0])
        dark = nt.nodes.new("ShaderNodeMixRGB"); dark.blend_type = "MULTIPLY"; dark.inputs[0].default_value = 1.0
        nt.links.new(ramp.outputs[0], dark.inputs[1])
        sc_ = nt.nodes.new("ShaderNodeValToRGB"); sc_.color_ramp.elements[0].color = (0.25, 0.22, 0.2, 1); sc_.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(seam.outputs[0], sc_.inputs[0]); nt.links.new(sc_.outputs[0], dark.inputs[2])
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = rough
        tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.4)
        nt.links.new(dark.outputs[0], bsdf.inputs["Base Color"])
        if emit:
            nt.links.new(dark.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = emit
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.03
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; nt.links.new(seam.outputs[0], add.inputs[0]); nt.links.new(nz.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs[0], out.inputs[0])
        return m
    M_RHULL = mat_planks("rHullPaint", "#2E7088", "#4A98B0", 14, c3="#3A8098", rough=0.4, emit=0.1)
    M_RWOOD = mat_planks("rHullWood", "#8A4E26", "#C88040", 6, c3="#A8682E", rough=0.35, emit=0.08)
    M_RBOT = mat_planks("rHullBottom", "#6A1E1A", "#9A322A", 6, rough=0.5)
    M_RDECK = mat_planks("rDeck", "#A06A3A", "#DCA468", 26, axis=0, c3="#BC844E", rough=0.4, emit=0.1)
    YS, YB = -7.2, 9.8
    def hw_at(y):
        t = (y - YS) / (YB - YS)
        if t > 0.68: return max(0.04, 2.75 * math.cos((t - 0.68) / 0.32 * math.pi / 2) ** 0.75)
        if t < 0.1: return 2.75 * (0.86 + 0.14 * t / 0.1)
        return 2.75
    def top_at(y):
        t = (y - YS) / (YB - YS); return 1.25 + 0.9 * (2 * t - 1) ** 2 * (1.0 if t > 0.5 else 0.7)
    def keel_at(y):
        t = (y - YS) / (YB - YS); return -2.6 + 2.6 * max(0.0, (t - 0.78) / 0.22) ** 2
    PROF_H = [(-1.0, 1.0), (-1.0, 0.55), (-0.99, 0.0), (-0.95, -0.35), (-0.84, -0.6), (-0.62, -0.82), (-0.34, -0.95), (0.0, -1.0)]
    def loft(name, zlo, zhi, mat, ns=46):
        bm = bmesh.new(); rings = []
        for i in range(ns + 1):
            y = YS + (YB - YS) * i / ns; hw = hw_at(y); tz = top_at(y); kz = keel_at(y)
            pts = []
            for (px, pz) in PROF_H + [(-a, b) for a, b in reversed(PROF_H[:-1])]:
                z = (pz + 1) / 2 * (tz - kz) + kz if pz < 0.55 else tz - (1.0 - pz) / 0.45 * (tz - 0.5) * 0.0 - (1 - pz) * 0.0
                if pz >= 0.55: z = 0.5 + (pz - 0.55) / 0.45 * (tz - 0.5)
                else: z = kz + (pz + 1) / 1.55 * (0.5 - kz)
                z = min(max(z, zlo), zhi)
                pts.append(bm.verts.new((px * hw, y, z)))
            rings.append(pts)
        n = len(rings[0])
        for i in range(ns):
            for j in range(n - 1):
                a, b, c, d = rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]
                if len({v.co.to_tuple(4) for v in (a, b, c, d)}) >= 3:
                    try: bm.faces.new([a, b, c, d])
                    except Exception: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
        o = smooth(mesh_obj(name, bm)); o.data.materials.append(mat); return o
    R_(loft("r_hullBot", -3.0, -1.55, M_RBOT))
    R_(loft("r_hullMid", -1.55, 0.45, M_RHULL))
    R_(loft("r_hullTop", 0.45, 3.0, M_RWOOD))
    # deck surface following the hull plan
    bm = bmesh.new(); L_, R2 = [], []
    for i in range(41):
        y = YS + 0.1 + (YB - 0.3 - YS) * i / 40; hw = hw_at(y) - 0.12
        L_.append(bm.verts.new((-hw, y, 0.52))); R2.append(bm.verts.new((hw, y, 0.52)))
    for i in range(40):
        try: bm.faces.new([L_[i], R2[i], R2[i + 1], L_[i + 1]])
        except Exception: pass
    R_(mesh_obj("r_deck", bm)).data.materials.append(M_RDECK)
    # gold rail along the sheer line + gold wale
    def sheer_curve(name, inset, dz, depth, mat):
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; n = 40
        for sx in (-1, 1):
            sp = cu.splines.new("POLY"); sp.points.add(n - 1)
            for i in range(n):
                y = YS + (YB - YS) * i / (n - 1); sp.points[i].co = (sx * (hw_at(y) - inset), y, top_at(y) + dz, 1)
        cu.bevel_depth = depth; cu.bevel_resolution = 2
        o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(mat); return R_(o)
    sheer_curve("r_goldrail", 0.02, 0.0, 0.07, M_GOLD)
    sheer_curve("r_innerrail", 0.25, -0.02, 0.06, M_WOODD)
    cu = bpy.data.curves.new("r_wale", "CURVE"); cu.dimensions = "3D"
    for sx in (-1, 1):
        sp = cu.splines.new("POLY"); sp.points.add(39)
        for i in range(40):
            y = YS + (YB - YS) * i / 39; sp.points[i].co = (sx * (hw_at(y) + 0.03), y, 0.45, 1)
    cu.bevel_depth = 0.06; R_(link(bpy.data.objects.new("r_wale", cu))).data.materials.append(M_GOLD)
    # ---------------- carved stern castle (poop deck) with framed windows, gallery, name board
    SC0, SC1 = YS, -3.4
    R_(rbox("r_poop", -2.45, 2.45, SC0 + 0.05, SC1, 0.5, 2.55, M_RHULL, r=0.05))
    R_(rbox("r_poopTop", -2.55, 2.55, SC0 - 0.05, SC1 + 0.1, 2.55, 2.7, M_RWOOD, r=0.03))
    R_(rbox("r_poopRail", -2.5, 2.5, SC1 + 0.02, SC1 + 0.1, 2.7, 3.3, M_RWOOD, r=0.02))
    for k in range(11):
        x = -2.3 + k * 0.46; R_(smooth(cyl(f"r_bal{k}", x, SC1 + 0.06, 2.7, 3.25, 0.04, M_GOLD, verts=8)))
    R_(rbox("r_transom", -2.5, 2.5, SC0 - 0.12, SC0 + 0.02, -1.2, 2.75, M_RWOOD, r=0.04))
    for k in range(5):
        x = -1.9 + k * 0.95
        R_(rbox(f"r_wf{k}", x - 0.36, x + 0.36, SC0 - 0.2, SC0 - 0.1, 1.35, 2.35, M_GOLD, r=0.04))
        R_(box(f"r_wg{k}", x - 0.28, x + 0.28, SC0 - 0.23, SC0 - 0.2, 1.43, 2.27, M_WIN))
        R_(box(f"r_wm{k}", x - 0.02, x + 0.02, SC0 - 0.26, SC0 - 0.22, 1.43, 2.27, M_WOODD))
        R_(box(f"r_wn{k}", x - 0.28, x + 0.28, SC0 - 0.26, SC0 - 0.22, 1.83, 1.87, M_WOODD))
        R_(ball(f"r_arch{k}", 0.2, M_GOLD, sub=2)).location = (x, SC0 - 0.16, 2.45)
    R_(rbox("r_gallery", -2.4, 2.4, SC0 - 0.9, SC0 - 0.1, 1.08, 1.16, M_RWOOD, r=0.02))
    R_(rbox("r_galRail", -2.4, 2.4, SC0 - 0.92, SC0 - 0.84, 1.62, 1.68, M_GOLD, r=0.02))
    for k in range(17):
        x = -2.3 + k * 0.29; R_(smooth(cyl(f"r_gb{k}", x, SC0 - 0.88, 1.16, 1.62, 0.025, M_GOLD, verts=6)))
    R_(rbox("r_nameboard", -1.5, 1.5, SC0 - 0.16, SC0 - 0.1, 0.35, 0.85, M_DARK, r=0.02))
    R_(rbox("r_namegold", -1.3, 1.3, SC0 - 0.18, SC0 - 0.15, 0.55, 0.65, M_GOLD, r=0.01))
    for sx in (-1, 1):
        R_(beam(f"r_carve{sx}", (sx * 2.5, SC0 - 0.15, -1.1), (sx * 2.5, SC0 - 0.15, 2.7), 0.09, M_GOLD))
        R_(ball(f"r_finial{sx}", 0.16, M_GOLD, sub=2)).location = (sx * 2.5, SC0 - 0.12, 2.9)
    R_(beam("r_carveTop", (-2.5, SC0 - 0.15, 2.72), (2.5, SC0 - 0.15, 2.72), 0.09, M_GOLD))
    # forecastle
    R_(rbox("r_fcastle", -1.9, 1.9, 5.6, 8.6, 0.5, 1.6, M_RHULL, r=0.05))
    R_(rbox("r_fcTop", -2.0, 2.0, 5.5, 8.7, 1.6, 1.72, M_RWOOD, r=0.03))
    # masts, yards, sails (canvas with seams), rigging
    R_(smooth(cyl("r_mast", 0, 1.0, 0.5, 15.0, 0.22, M_WOODD, verts=18, r_top=0.14)))
    R_(smooth(cyl("r_mast2", 0, -4.6, 2.7, 11.0, 0.16, M_WOODD, verts=16, r_top=0.1)))
    for z in (1.4, 5.0, 9.0):
        R_(smooth(cyl(f"r_band{z}", 0, 1.0, z, z + 0.08, 0.24, M_BLACKI, verts=18)))
    for z, w in ((6.0, 4.4), (11.0, 3.4)):
        R_(beam(f"r_yard{z}", (-w, 1.0, z), (w, 1.0, z), 0.09, M_WOODD))
        for sx in (-1, 1): R_(ball(f"r_yblk{z}{sx}", 0.1, M_WOODD, sub=2)).location = (sx * (w - 0.3), 1.0, z - 0.15)
    R_(beam("r_yard3", (-3.0, -4.6, 6.6), (3.0, -4.6, 6.6), 0.08, M_WOODD))
    for sx in (-1, 1):
        for j in range(4):
            R_(beam(f"r_shroud{sx}{j}", (sx * 2.55, -0.6 + j * 0.55, 1.25), (sx * 0.2, 1.0, 13.8), 0.016, M_ROPE2, 5))
        for z in [1.8 + 0.6 * i for i in range(18)]:
            t = (z - 1.25) / 12.55; xa = sx * (2.55 * (1 - t) + 0.2 * t)
            R_(beam(f"r_rat{sx}{z:.1f}", (xa, -0.6 * (1 - t) + 1.0 * t, z), (xa, 1.05 * (1 - t) + 1.0 * t, z), 0.01, M_ROPE2, 4))
        R_(beam(f"r_brace{sx}", (sx * 4.1, 1.0, 5.8), (sx * 2.5, -6.5, 2.7), 0.012, M_ROPE2, 4))
        R_(beam(f"r_brace2{sx}", (sx * 3.1, 1.0, 10.8), (sx * 2.5, -6.0, 2.7), 0.012, M_ROPE2, 4))
    R_(beam("r_stay", (0, 1.0, 14.5), (0, 14.5, 3.0), 0.022, M_ROPE2, 5))
    R_(beam("r_stay2", (0, -4.6, 10.8), (0, 1.0, 9.0), 0.018, M_ROPE2, 5))
    M_SAILR = mat_planks("sailR", "#E6D8B4", "#FFF6E0", 9, axis=0, rough=0.85, emit=0.12, c3="#F2E6C6")
    M_SAILR.use_backface_culling = False
    def sail_mesh(name, w, h, bulge):
        bm = bmesh.new(); nx, nz = 16, 14; vs = []
        for j in range(nz + 1):
            row = []
            for i in range(nx + 1):
                u, v = i / nx, j / nz
                x = (u - 0.5) * w * (1 - 0.12 * v); z = -v * h
                y = bulge * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + 0.85 * v)) + 0.05 * math.sin(u * 19 + v * 7)
                row.append(bm.verts.new((x, y, z)))
            vs.append(row)
        for j in range(nz):
            for i in range(nx):
                bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
        o = smooth(mesh_obj(name, bm)); o.data.materials.append(M_SAILR); return o
    SAILS = []
    for nm, (x, y, z, w, h, b) in (("sa1", (0, 1.15, 10.9, 6.2, 4.4, 1.4)), ("sa2", (0, 1.15, 5.9, 8.0, 2.4, 1.5)), ("sa3", (0, -4.45, 6.5, 5.4, 2.4, 1.0))):
        e = R_(P(nm + "_e", (x, y, z))); par(sail_mesh(nm, w, h, b), e); SAILS.append(e)
        for j in range(3):   # reef bands
            rb = par(beam(f"{nm}_reef{j}", (-w / 2 * 0.95, 0.06, -0.5 - j * 0.35), (w / 2 * 0.95, 0.06, -0.5 - j * 0.35), 0.015, M_ROPE2, 4), e)
        if nm == "sa2":
            par(quad("crest", (0, 1.8, -2.2), 1.6, 1.6, mat_flat("crestM", srgb("#A8283A"), 0.7, emit=0.2)), e)
    R_(quad("r_flag", (0, 1.0, 15.6), 1.2, 0.7, mat_flat("rflag", srgb("#A8283A"), 0.8, emit=0.2), rot=(0, 0, math.radians(90))))
    # oars
    OARS = []
    for sx in (-1, 1):
        for k, y in enumerate((-3.4, -1.6, 0.2, 2.0, 3.8, 5.6)):
            pv = R_(P(f"oarpv{sx}{k}", (sx * 2.75, y, 0.95)))
            par(beam(f"oar{sx}{k}", (-sx * 0.6, 0, 0.35), (sx * 6.4, 0.0, -3.3), 0.07, M_WOODP, 8), pv)
            bl = par(rbox(f"oarb{sx}{k}", -0.06, 0.06, -0.32, 0.32, -0.9, 0.0, M_RHULL, r=0.03), pv); bl.location = (sx * 6.3, 0, -3.0); bl.rotation_euler = (0, sx * 0.45, 0)
            OARS.append((pv, sx, k))
    for k in range(3):
        lb = R_(barrel(f"rb{k}", -1.4 + k * 0.5, 4.6, 0.85)); lb.location.z = 0.52
    R_(crate("rc1", 1.4, 4.7, 0.7, 0.3, 0.52))
    R_(crate("rc2", 1.2, 3.9, 0.55, -0.2, 0.52))
    # lanterns on the rival deck (warm pools of light)
    for k, (x, y, sd) in enumerate(((2.2, -2.0, -1), (-2.2, 2.6, 1), (0.9, 5.0, -1))):
        lantern_post(f"rlan{k}", x, y, 2.0, side=sd)
        for o in list(bpy.data.objects):
            if o.name.startswith(f"rlan{k}_") and o.parent is None:
                o.parent = RSHIP; o.location.z += 0.52
    for f, r, p, z in ((0, 0.05, 0.02, 0.1), (40, -0.05, -0.02, -0.1), (80, 0.05, 0.02, 0.1)):
        key(RSHIP, "rotation_euler", f, r, 1); key(RSHIP, "rotation_euler", f, p, 0); key(RSHIP, "location", f, z, 2)
    for fc in fcurves_of(RSHIP):
        if fc.data_path in ("rotation_euler", "location"): fc.modifiers.new("CYCLES")
    fs = bpy.data.objects["farship"]; fs.location = (28, 55, -4.2); fs.rotation_euler = (0.42, -0.55, -0.4)

    # ================================================================ THE MONSTER WAVE v2: smooth curl, glowing translucent body, foam streaks
    PROF0 = [(16, 0), (10, 1.2), (6, 2.8), (3, 4.6), (1, 6.0), (-0.6, 6.8), (-2.0, 7.0), (-3.2, 6.4), (-3.6, 5.3), (-2.8, 4.6), (-1.9, 3.4), (-1.5, 2.0), (-1.6, 0.6), (-2.0, -0.6)]
    def _crs(pts, n=4):
        out_ = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = (Vector((*pts[max(0, min(len(pts) - 1, j))], 0)) for j in (i - 1, i, i + 1, i + 2))
            for k in range(n):
                t = k / n; v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
                out_.append((v.x, v.y))
        out_.append(pts[-1]); return out_
    PROF = _crs(PROF0, 4)
    def mat_wave():
        m, nt, out = new_mat("waveM")
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.6; mr.inputs[2].default_value = 7.0; nt.links.new(sep.outputs["Z"], mr.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
        el[0].position = 0.0; el[0].color = (*srgb("#0A3442"), 1); el[1].position = 1.0; el[1].color = (*srgb("#E8FAF6"), 1)
        for pos, c in ((0.35, "#17606C"), (0.62, "#2FA8A4"), (0.8, "#7EE0D2"), (0.9, "#CFF6EE")):
            e = el.new(pos); e.color = (*srgb(c), 1)
        nt.links.new(mr.outputs[0], ramp.inputs[0])
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 1.6, 0.25); nt.links.new(tc.outputs["Object"], mp.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 10; nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        st = nt.nodes.new("ShaderNodeValToRGB"); st.color_ramp.elements[0].position = 0.56; st.color_ramp.elements[1].position = 0.66
        nt.links.new(nz.outputs[0], st.inputs[0])
        w = nt.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"; nt.links.new(st.outputs[0], w.inputs[0]); nt.links.new(mr.outputs[0], w.inputs[1])
        mix = nt.nodes.new("ShaderNodeMixRGB"); nt.links.new(w.outputs[0], mix.inputs[0]); nt.links.new(ramp.outputs[0], mix.inputs[1]); mix.inputs[2].default_value = (*srgb("#F4FFFC"), 1)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.08
        tryset(bsdf.inputs["Specular IOR Level"], "default_value", 0.6)
        nt.links.new(mix.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(mix.outputs[0], bsdf.inputs["Emission Color"])
        gl = nt.nodes.new("ShaderNodeMath"); gl.operation = "MULTIPLY_ADD"; gl.inputs[1].default_value = 0.55; gl.inputs[2].default_value = 0.08
        nt.links.new(mr.outputs[0], gl.inputs[0]); nt.links.new(gl.outputs[0], bsdf.inputs["Emission Strength"])
        nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 9.0; nz2.inputs["Detail"].default_value = 6; nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.08
        nt.links.new(nz2.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs[0], out.inputs[0]); return m
    M_WAVE = mat_wave()
    def wave_mesh(name, x0, x1, nx=150):
        bm = bmesh.new(); grid = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; u = i / nx
            taper = min(1.0, u / 0.22, (1 - u) / 0.22); taper = taper * taper * (3 - 2 * taper)
            wob = 1 + 0.12 * math.sin(x * 0.45) + 0.07 * math.sin(x * 1.3 + 1)
            lean = 0.6 * math.sin(x * 0.21)
            grid.append([bm.verts.new((x, y + lean * max(0, z) / 7, max(-0.6, z * taper * wob) if z > 0 else z)) for y, z in PROF])
        for i in range(nx):
            for j in range(len(PROF) - 1):
                bm.faces.new([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
        o = smooth(mesh_obj(name, bm)); o.data.materials.append(M_WAVE)
        tex = bpy.data.textures.new(name + "_tx", "CLOUDS"); tex.noise_scale = 1.4
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = 0.35; d.texture_coords = "LOCAL"
        s_ = o.modifiers.new("sub", "SUBSURF"); s_.levels = 1; s_.render_levels = 1
        return o
    WAVES = []
    CREST = {}
    for nm, cx, x0, x1 in (("waveL", -21.0, -19.0, 19.0), ("waveR", 15.0, -25.0, 25.0)):
        e = P(nm, (cx, 75.0, -1.7)); par(wave_mesh(nm + "_m", x0, x1), e); WAVES.append(e)
        CREST[nm] = [(x0 + (x1 - x0) * (k + 0.5) / 12) for k in range(12)]
    WAVE_L, WAVE_R = WAVES
    WAVE_R.children[0].data.materials[0] = bpy.data.materials["seaM"]


    # ================================================================ DETAIL PASS: planking, fittings, rigging hardware, harbour, wreckage
    M_HULLD = mat_proc("hullD", "#2A1810", "#4E2E1C", 2.0, (1, 12, 1), 0.4, 0.5)
    M_HULLL = mat_proc("hullL", "#5A3420", "#8A5634", 2.0, (1, 12, 1), 0.4, 0.5, c3="#6E4228")
    M_BLKP = mat_proc("hullBP", "#22222E", "#3E3E52", 2.0, (1, 12, 1), 0.4, 0.5)
    M_BLKL = mat_proc("hullBL", "#3A3A4E", "#5A5A74", 2.0, (1, 12, 1), 0.4, 0.5)
    M_WHITE = mat_flat("whitePaint", srgb("#F2EEE4"), 0.6, emit=0.05)
    M_REDP = mat_flat("redPaint", srgb("#C8342C"), 0.55, emit=0.05)
    M_GLASS = mat_flat("lampGlass", srgb("#FFD27A"), 0.3, emit=6.0, emit_rgb=srgb("#FFB850"))
    M_WIN = mat_flat("winLit", srgb("#FFD890"), 0.4, emit=4.0, emit_rgb=srgb("#FFC060"))
    M_ROOF = mat_proc("roofT", "#6A2A22", "#A8483A", 3.0, (1, 1, 6), 0.4, 0.7)
    M_WALL = mat_proc("wallW", "#D8CCB4", "#F2E8D2", 1.4, bump=0.1, rough=0.9)

    def ring(name, r, thick, mat, loc, rot=(0, 0, 0), seg=24):
        cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(seg - 1)
        for j in range(seg):
            a = j / seg * 6.283; sp.points[j].co = (r * math.cos(a), r * math.sin(a), 0, 1)
        sp.use_cyclic_u = True; cu.bevel_depth = thick; cu.bevel_resolution = 3
        o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(mat); o.location = loc; o.rotation_euler = rot; return o
    def tri_sail(name, p0, p1, p2, bulge, mat):
        bm = bmesh.new(); n = 10; rows = []
        p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2); nrm = (p1 - p0).cross(p2 - p0).normalized()
        for j in range(n + 1):
            row = []
            for i in range(n + 1 - j):
                u, v = i / n, j / n; p = p0 + (p1 - p0) * u + (p2 - p0) * v
                w = 1 - u - v; p += nrm * bulge * 4 * u * v * w * 3
                row.append(bm.verts.new(p))
            rows.append(row)
        for j in range(n):
            for i in range(n - j):
                bm.faces.new([rows[j][i], rows[j][i + 1], rows[j + 1][i]])
                if i < n - j - 1: bm.faces.new([rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]])
        o = smooth(mesh_obj(name, bm)); o.data.materials.append(mat); return o
    def planking(pref, parfn, x_out, y0, y1, z0, z1, mats, side):
        z = z0; k = 0
        while z < z1 - 0.05:
            h = 0.26
            parfn(box(f"{pref}pl{side}_{k}", x_out - 0.02 if side > 0 else x_out - 0.035, x_out + 0.035 if side > 0 else x_out + 0.02, y0, y1, z + 0.012, z + h - 0.012, mats[k % len(mats)]))
            z += h; k += 1
    def gunports(pref, parfn, x_out, ys, z, side, lid_mat):
        for k, y in enumerate(ys):
            parfn(box(f"{pref}gp{side}_{k}", x_out - 0.02, x_out + 0.05, y - 0.32, y + 0.32, z - 0.28, z + 0.28, M_DARK) if side > 0 else box(f"{pref}gp{side}_{k}", x_out - 0.05, x_out + 0.02, y - 0.32, y + 0.32, z - 0.28, z + 0.28, M_DARK))
            lid = parfn(quad(f"{pref}lid{side}_{k}", (x_out + side * 0.18, y, z + 0.45), 0.66, 0.5, lid_mat, rot=(math.radians(-60) * side, 0, math.radians(90))))
            mz = parfn(smooth(cyl(f"{pref}mz{side}_{k}", 0, 0, 0, 0.42, 0.11, M_BLACKI, verts=16, r_top=0.12)))
            mz.location = (x_out, y, z); mz.rotation_euler = (0, math.radians(90 * side), 0)
            parfn(ring(f"{pref}mzr{side}_{k}", 0.12, 0.025, M_BLACKI, (x_out + side * 0.42, y, z), (0, math.radians(90), 0), 16))
    def portholes(pref, parfn, x_out, ys, z, side):
        for k, y in enumerate(ys):
            parfn(ring(f"{pref}ph{side}_{k}", 0.16, 0.035, M_BRASS, (x_out + side * 0.04, y, z), (0, math.radians(90), 0), 20))
            parfn(cyl(f"{pref}phg{side}_{k}", 0, 0, -0.01, 0.01, 0.15, M_GLASS if k % 3 == 0 else M_DARK, verts=16)).rotation_euler = (0, math.radians(90), 0)
            bpy.data.objects[f"{pref}phg{side}_{k}"].location = (x_out + side * 0.03, y, z)

    # ---------------- our ship
    for sx in (-1, 1):
        xo = sx * (DECK_X + 0.24)
        planking("o", S_, xo, Y0, Y1, -2.9, 0.55, (M_HULL, M_HULLL, M_HULLD, M_HULL), sx)
        S_(box(f"o_gold{sx}", xo - 0.05, xo + 0.05, Y0, Y1, 0.47, 0.52, M_GOLD))
        S_(box(f"o_gold2{sx}", xo - 0.05, xo + 0.05, Y0, Y1, -1.62, -1.57, M_GOLD))
        gunports("o", S_, xo, (-4.6, -1.8, 1.0, 3.8, 6.6, 9.4, 12.2), -0.95, sx, M_HULLR)
        portholes("o", S_, xo, (-5.8, -3.2, -0.4, 2.4, 5.2, 8.0, 10.8, 13.4), -2.2, sx)
        for k, y in enumerate((-3.4, 2.8, 7.6, 11.6)):      # rope fenders
            fd = S_(smooth(cyl(f"o_fend{sx}{k}", xo + sx * 0.18, y, -1.2, -0.5, 0.16, M_ROPE2, verts=16))); fd.scale = (1, 1, 1)
            S_(beam(f"o_fendr{sx}{k}", (xo + sx * 0.18, y, -0.5), (xo - sx * 0.1, y, 0.62), 0.015, M_ROPE2, 5))
        # deadeyes where the shrouds meet the rail
        for j in range(4):
            y_ = MAST.y - 1.4 + j * 0.6
            S_(smooth(cyl(f"o_dead{sx}{j}", sx * (DECK_X + 0.1), y_, 0.62, 0.82, 0.1, M_WOODD, verts=14)))
            S_(beam(f"o_chain{sx}{j}", (sx * (DECK_X + 0.3), y_, -0.4), (sx * (DECK_X + 0.1), y_, 0.62), 0.02, M_BLACKI, 5))
        # pin rails with hanging rope coils
        S_(rbox(f"o_pinrail{sx}", sx * (DECK_X - 0.28) - 0.07, sx * (DECK_X - 0.28) + 0.07, 3.2, 6.6, 0.4, 0.48, M_WOODD, r=0.015))
        for j in range(5):
            S_(beam(f"o_pin{sx}{j}", (sx * (DECK_X - 0.28), 3.5 + j * 0.7, 0.3), (sx * (DECK_X - 0.28), 3.5 + j * 0.7, 0.72), 0.02, M_WOODP, 6))
            S_(ring(f"o_coil{sx}{j}", 0.16, 0.02, M_ROPE2, (sx * (DECK_X - 0.2), 3.5 + j * 0.7, 0.35), (0, math.radians(90), 0), 16)).scale = (1, 1, 1.6)
    # lifebuoys on the inside of the rails
    for k, (x, y) in enumerate(((DECK_X - 0.1, -2.6), (-DECK_X + 0.1, 7.9))):
        sg = 1 if x > 0 else -1
        S_(ring(f"o_buoy{k}", 0.3, 0.075, M_REDP, (x - sg * 0.02, y, 0.55), (0, math.radians(90), 0), 28))
        for j in range(4):
            a = j * 1.571 + 0.78
            S_(rbox(f"o_buoyw{k}{j}", -0.05, 0.05, -0.06, 0.06, -0.1, 0.1, M_WHITE, r=0.02)).location = (x - sg * 0.02, y + 0.3 * math.cos(a), 0.55 + 0.3 * math.sin(a))
    # cannonball stacks
    for k, (x, y) in enumerate(((-DECK_X + 1.4, -2.6), (-DECK_X + 1.4, 1.9), (-DECK_X + 1.4, 9.9))):
        i = 0
        for lay, n in enumerate((3, 2, 1)):
            for a in range(n):
                for b in range(n):
                    bb = S_(ball(f"o_cb{k}_{i}", 0.085, M_BLACKI, sub=2)); bb.location = (x + (a - (n - 1) / 2) * 0.17, y + (b - (n - 1) / 2) * 0.17, 0.085 + lay * 0.14); i += 1
    # bowsprit, jib, figurehead, anchor
    S_(beam("o_bowsprit", (0, Y1 - 0.5, 1.0), (0, Y1 + 6.5, 3.2), 0.13, M_WOODD))
    S_(beam("o_jibstay", (0, Y1 + 6.3, 3.15), (0, MAST.y, 13.2), 0.02, M_ROPE2, 5))
    S_(tri_sail("o_jib", (0, Y1 + 5.6, 3.0), (0, MAST.y + 3.2, 10.0), (0, Y1 + 0.4, 1.6), 0.35, M_SAIL)).data.materials[0].use_backface_culling = False
    fh = S_(P("o_fig", (0, Y1 + 0.2, 0.4)))
    par(ball("o_fig_b", 0.35, M_GOLD, sub=3), fh).scale = (0.7, 1.4, 1.0)
    par(ball("o_fig_h", 0.22, M_GOLD, sub=3), fh).location = (0, 0.55, 0.35)
    for sx in (-1, 1):
        an = S_(P(f"o_anchor{sx}", (sx * (DECK_X + 0.42), Y1 - 2.0, -0.6)))
        par(beam(f"o_an_sh{sx}", (0, 0, 0.7), (0, 0, -0.9), 0.05, M_BLACKI, 8), an)
        par(beam(f"o_an_st{sx}", (0, -0.5, 0.6), (0, 0.5, 0.6), 0.04, M_WOODD, 8), an)
        for s2 in (-1, 1):
            par(beam(f"o_an_a{sx}{s2}", (0, 0, -0.9), (0, s2 * 0.45, -0.45), 0.05, M_BLACKI, 8), an)
            par(ball(f"o_an_f{sx}{s2}", 0.08, M_BLACKI), an).location = (0, s2 * 0.47, -0.42)
        par(ring(f"o_an_r{sx}", 0.12, 0.025, M_BLACKI, (0, 0, 0.85), (0, math.radians(90), 0), 16), an)
    # mizzen mast with a gaff sail catching the storm
    MZ = Vector((0, -3.6, 0))
    S_(smooth(cyl("o_mizzen", MZ.x, MZ.y, -0.2, 10.5, 0.17, M_WOODD, verts=18, r_top=0.11)))
    S_(beam("o_gaff", (0, MZ.y - 0.1, 7.6), (0, MZ.y - 4.0, 8.6), 0.07, M_WOODD))
    S_(beam("o_boom", (0, MZ.y - 0.1, 2.4), (0, MZ.y - 4.4, 2.6), 0.08, M_WOODD))
    for i_ in range(6):
        fb_ = S_(ball(f'o_furl{i_}', 0.22, M_SAIL, sub=2)); fb_.location = (0, MZ.y - 0.5 - i_ * 0.7, 2.78); fb_.scale = (1.0, 1.6, 0.8)
    S_(smooth(cyl("o_mtop", MAST.x, MAST.y, 16.0, 16.3, 0.2, M_WOODD, verts=16)))
    S_(tri_sail("o_pennant", (0, MAST.y, 16.6), (0, MAST.y - 3.0, 16.4), (0, MAST.y, 16.2), 0.15, mat_flat("pennM", srgb("#2E58B8"), 0.7, emit=0.2)))
    for z in (8.2, 12.6):
        for sx in (-1, 1):
            S_(ball(f"o_block{z}{sx}", 0.09, M_WOODD, sub=2)).location = (sx * 3.0, MAST.y, z - 0.15)
            S_(beam(f"o_brace{z}{sx}", (sx * 3.0, MAST.y, z - 0.2), (sx * DECK_X, MAST.y - 11.5, 0.7), 0.012, M_ROPE2, 4))
    # cargo net over the hatch, compass binnacle, stairs to the forecastle, water cask with tap, mop
    for i in range(9):
        S_(beam(f"o_netx{i}", (-1.15 + i * 0.29, 1.58, 0.3), (-1.15 + i * 0.29, 3.02, 0.3), 0.01, M_ROPE2, 4))
    for j in range(6):
        S_(beam(f"o_nety{j}", (-1.2, 1.62 + j * 0.27, 0.3), (1.2, 1.62 + j * 0.27, 0.3), 0.01, M_ROPE2, 4))
    bn = S_(P("o_binnacle", (-0.6, Y0 + 1.6, 0)))
    par(smooth(cyl("o_bin_c", 0, 0, 0, 1.0, 0.2, M_WOODD, verts=16)), bn)
    par(ball("o_bin_d", 0.2, M_BRASS, sub=3), bn).location = (0, 0, 1.08)
    for k in range(5):
        S_(rbox(f"o_step{k}", -0.8, 0.8, Y1 - 3.0 - (5 - k) * 0.28, Y1 - 3.0 - (4 - k) * 0.28, 0, 0.18 * (k + 1), M_WOODP, r=0.01))
    S_(beam("o_mop", (2.2, 8.4, 0.05), (2.6, 8.9, 1.6), 0.025, M_WOODP, 6))
    mh = S_(ball("o_moph", 0.15, M_SAIL, sub=2)); mh.location = (2.2, 8.4, 0.12); mh.scale = (1.2, 1.2, 0.6)
    S_(smooth(cyl("o_tap", -2.75, 4.1, 0.52, 0.58, 0.03, M_BRASS, verts=8)))

    # ---------------- rival ship fittings (positions follow the lofted hull)
    for sx in (-1, 1):
        xo = sx * 2.75
        gunports("r", R_, xo, (-2.4, 0.2, 2.8), -0.45, sx, M_GOLD)
        portholes("r", R_, xo, (-5.4, -2.9, -0.4, 2.1), -1.25, sx)
        for j in range(4):
            R_(smooth(cyl(f"r_dead{sx}{j}", sx * 2.55, -0.6 + j * 0.55, 1.25, 1.42, 0.08, M_WOODD, verts=12)))
        for y in [-3.0 + i * 0.85 for i in range(9)]:
            R_(rbox(f"r_post{sx}{y:.1f}", sx * 2.5 - 0.05, sx * 2.5 + 0.05, y - 0.05, y + 0.05, 0.52, 1.25, M_WOODD, r=0.01))
    R_(beam("r_bowsprit", (0, 8.6, 1.9), (0, 15.0, 3.7), 0.12, M_WOODD))
    R_(tri_sail("r_jib", (0, 14.4, 3.55), (0, 3.2, 12.5), (0, 9.6, 2.3), 0.6, M_SAILR))
    rf = R_(P("r_fig", (0, 9.9, 1.0)))
    par(ball("r_fig_b", 0.32, M_GOLD, sub=3), rf).scale = (0.7, 1.5, 1.0)
    par(ball("r_fig_h", 0.2, M_GOLD, sub=3), rf).location = (0, 0.6, 0.35)
    R_(smooth(cyl("r_nest", 0, 1.0, 12.4, 12.9, 0.6, M_WOODD, verts=18)))
    for k, x in enumerate((-2.0, 2.0)):
        lp = R_(P(f"r_lamp{k}", (x, -7.3, 3.3)))
        par(smooth(cyl(f"r_lampc{k}", 0, 0, -0.25, 0.25, 0.16, M_GLASS, verts=12)), lp)
        par(smooth(cyl(f"r_lampt{k}", 0, 0, 0.25, 0.38, 0.12, M_BLACKI, verts=12, r_top=0.03)), lp)
        ld = bpy.data.lights.new(f"r_lampL{k}", "POINT"); ld.energy = 220; ld.color = srgb("#FFB060"); ld.use_shadow = False; ld.shadow_soft_size = 0.3
        lo = link(bpy.data.objects.new(f"r_lampL{k}", ld)); lo.parent = lp
    R_(tri_sail("r_pennant", (0, 1.0, 15.9), (0, -2.0, 15.7), (0, 1.0, 15.5), 0.15, mat_flat("rpennM", srgb("#A8283A"), 0.7, emit=0.2)))
    for k, (x, y) in enumerate(((-1.8, -2.8), (1.8, -2.8))):
        c_ = cannon(f"r_can{k}", x, y, -1 if x < 0 else 1); c_.parent = RSHIP; c_.location.z = 0.52

    # ---------------- the King's gold: a glowing chest on the pier, with banners
    M_GOLDGLOW = mat_flat("goldGlow", srgb("#FFD040"), 0.25, emit=3.5, emit_rgb=srgb("#FFC030"), metal=0.8)
    ch_ = P("kingsgold", (40.0, 74.6, 0.95)); ch_.rotation_euler = (0, 0, 0.5); ch_.scale = (2.6, 2.6, 2.6)
    par(rbox("kg_box", -1.1, 1.1, -0.7, 0.7, 0.0, 1.0, M_RWOOD if "M_RWOOD" in globals() else M_WOODD, r=0.06), ch_)
    for x in (-1.0, 1.0):
        par(box(f"kg_band{x}", x - 0.08, x + 0.08, -0.72, 0.72, 0.0, 1.02, M_GOLD), ch_)
    lid = par(rbox("kg_lid", -1.12, 1.12, -0.72, 0.72, 0.0, 0.22, M_RWOOD if "M_RWOOD" in globals() else M_WOODD, r=0.08), ch_)
    lid.location = (0, 0.7, 1.0); lid.rotation_euler = (math.radians(-110), 0, 0)
    for k in range(26):
        cb = par(cyl(f"kg_coin{k}", 0, 0, 0, 0.04, 0.13, M_GOLDGLOW, verts=12), ch_)
        cb.location = (RND.uniform(-0.9, 0.9), RND.uniform(-0.5, 0.5), 1.0 + RND.uniform(0, 0.35)); cb.rotation_euler = (RND.uniform(-0.5, 0.5), RND.uniform(-0.5, 0.5), 0)
    heap = par(ball("kg_heap", 0.8, M_GOLDGLOW, sub=3), ch_); heap.location = (0, 0, 0.95); heap.scale = (1.3, 0.85, 0.4)
    gl = bpy.data.lights.new("kg_light", "POINT"); gl.energy = 60000; gl.color = srgb("#FFC040"); gl.shadow_soft_size = 0.5
    glo = link(bpy.data.objects.new("kg_light", gl)); glo.parent = ch_; glo.location = (0, 0, 2.0)
    for k, (x, y) in enumerate(((36.5, 74.8), (43.5, 74.8))):
        beam(f"kg_pole{k}", (x, y, 0.95), (x, y, 6.6), 0.07, M_WOODD)
        quad(f"kg_flag{k}", (x, y + 0.9, 5.9), 1.6, 1.1, mat_flat("kgFlag", srgb("#2E58B8"), 0.7, emit=0.3), rot=(0, 0, math.radians(90)))


    # ================================================================ SINKING SHIP (bow up, going down by the stern) + flotsam
    bpy.data.objects["farship"].location = (0, 0, -60)
    M_WHULL = mat_planks("wHull", "#3A2A20", "#6A4A30", 12, c3="#4E3826", rough=0.5, emit=0.04)
    M_WHULL2 = mat_planks("wHull2", "#2A4A52", "#3E6A72", 12, rough=0.5, emit=0.04)
    M_WSAIL = mat_planks("wSail", "#B8AA88", "#E0D4B4", 7, axis=0, rough=0.9, emit=0.06)
    M_WSAIL.use_backface_culling = False
    M_FOAMW = mat_flat("foamW", srgb("#EAF6F8"), 0.8, emit=0.35)
    WR = P("WRECK", (14.0, 50.0, -1.7)); WR.rotation_mode = "XYZ"; WR.rotation_euler = (0.62, -0.28, -0.7); WR.scale = (0.8, 0.8, 0.8)
    for nm, zlo, zhi, m in (("wr_bot", -3.0, -1.55, M_WHULL), ("wr_mid", -1.55, 0.45, M_WHULL2), ("wr_top", 0.45, 3.0, M_WHULL)):
        o = loft(nm, zlo, zhi, m); o.parent = WR
    for k in range(4):   # smashed planks / holes in the side
        hole = par(rbox(f"wr_hole{k}", -0.05, 0.05, -0.4, 0.4, -0.3, 0.3, M_DARK, r=0.05), WR); hole.location = (2.78, -3.0 + k * 1.7, -0.6 + (k % 2) * 0.5)
        for j in range(3):
            sp = par(rbox(f"wr_spl{k}{j}", -0.04, 0.04, -0.03, 0.03, 0, 0.7, M_WOOD, r=0.01), WR); sp.location = (2.85, -3.2 + k * 1.7 + j * 0.2, -0.3); sp.rotation_euler = (0.4 * (j - 1), 0.5, 0)
    par(beam("wr_mast_stump", (0, 1.0, 0.5), (0, 1.0, 4.0), 0.2, M_WOODD), WR)
    par(beam("wr_mast_broken", (0, 1.0, 4.0), (3.2, 4.5, 8.5), 0.17, M_WOODD), WR)
    par(beam("wr_yard", (1.0, 2.0, 5.5), (5.0, 4.0, 4.0), 0.09, M_WOODD), WR)
    par(beam("wr_mast2", (0, -4.0, 0.5), (0.4, -4.3, 7.5), 0.15, M_WOODD), WR)
    par(beam("wr_yard2", (-2.6, -4.2, 6.0), (2.8, -4.3, 6.4), 0.08, M_WOODD), WR)
    ts = par(sail_mesh("wr_sail", 4.4, 3.4, 0.6), WR); ts.location = (0.2, -4.0, 6.2); ts.data.materials[0] = M_WSAIL
    ts2 = par(sail_mesh("wr_sail2", 3.6, 2.8, -0.4), WR); ts2.location = (3.0, 3.2, 5.2); ts2.rotation_euler = (0.3, 0.6, 0.9); ts2.data.materials[0] = M_WSAIL
    for k in range(6):
        par(beam(f"wr_rope{k}", (0.2 * k - 0.5, 1.0, 3.6 + 0.2 * k), (-2.4 + k * 0.9, -2.0 + k * 0.6, 0.6), 0.015, M_ROPE2, 4), WR)
    par(quad("wr_flag", (0.4, -4.3, 7.8), 0.9, 0.5, mat_flat("wrFlag", srgb("#6A2A2A"), 0.8)), WR)
    # foam where the hull meets the sea, and a ring of churned water
    for k in range(9):
        a = k / 9 * 6.283
        fm = ball(f"wr_foam{k}", 1.0, M_FOAMW, sub=2); fm.location = (14 + 3.6 * math.cos(a), 50 + 5.2 * math.sin(a), -1.55); fm.scale = (1.6, 1.1, 0.12)
    # a lost lifeboat and floating cargo
    lb = P("lifeboat", (19.5, 44.0, -1.62)); lb.rotation_euler = (0.08, 0.15, 1.2); lb.scale = (0.24, 0.24, 0.24)
    for nm, zlo, zhi, m in (("lb_bot", -3.0, -1.55, M_REDP), ("lb_mid", -1.55, 0.45, M_WHITE), ("lb_top", 0.45, 3.0, M_WOOD)):
        o = loft(nm, zlo, zhi, m); o.parent = lb
    par(beam("lb_oar", (-2, -6, 1.5), (6, 2, 0.8), 0.25, M_WOODP), lb)
    RF = random.Random(17)
    for k in range(16):
        a = RF.uniform(0, 6.283); r_ = RF.uniform(5, 13)
        x, y = 14 + r_ * math.cos(a), 50 + r_ * math.sin(a)
        kind = k % 4
        if kind == 0:
            o = barrel(f"fl_b{k}", 0, 0, 0.9); o.location = (x, y, -1.95); o.rotation_euler = (1.4, RF.uniform(0, 3), a)
        elif kind == 1:
            o = crate(f"fl_c{k}", 0, 0, 0.8, a, 0); o.location = (x, y, -2.0); o.rotation_euler = (0.2, 0.15, a)
        elif kind == 2:
            o = rbox(f"fl_p{k}", -1.4, 1.4, -0.16, 0.16, -0.05, 0.05, M_WOOD, r=0.02); o.location = (x, y, -1.62); o.rotation_euler = (0, 0.05, a * 2)
        else:
            o = quad(f"fl_s{k}", (x, y, -1.6), 1.6, 1.2, M_WSAIL, rot=(math.radians(88), 0, a))

    # ================================================================ HARBOUR TOWN (the prize): quay, houses up the hill, warehouse, crane, boats, lanterns, bunting
    M_STONE = mat_proc("stoneQ", "#6E6A62", "#ABA394", 3.0, bump=0.7, rough=0.85, c3="#8C867A")
    M_COBB = mat_proc("cobble", "#7A7268", "#A89E8C", 9.0, bump=0.8, rough=0.9)
    WALLS = ["#F2E6CC", "#CFE2EE", "#F2C894", "#F4CCCC", "#E6EED0", "#FFF4E0", "#D8C8F0"]
    ROOFS = ["#B8402E", "#2E5A9A", "#8A4E2A", "#A83A3A", "#4A6E3A"]
    M_WALLS = [mat_proc(f"hw{k}", c, c, 1.6, bump=0.15, rough=0.9) for k, c in enumerate(WALLS)]
    M_ROOFS = [mat_proc(f"hr{k}", c, c, 3.0, (1, 1, 6), 0.4, 0.7) for k, c in enumerate(ROOFS)]
    M_DOOR = mat_flat("doorW", srgb("#5A3A22"), 0.7)
    box("quay", 33.0, 75.0, 72.0, 76.0, -3.0, 0.8, M_STONE)
    box("quayTop", 33.0, 75.0, 72.0, 100.0, 0.8, 0.95, M_COBB)
    for k in range(12):
        cyl(f"bollard{k}", 34.0 + k * 3.6, 72.4, 0.95, 1.5, 0.18, M_BLACKI, verts=12, r_top=0.22)
    RH = random.Random(23)
    def house(nm, x, y, z, w, d, h, rot, wall, roof, lit=0.7):
        e = P(nm, (x, y, z)); e.rotation_euler = (0, 0, rot)
        par(box(nm + "_w", -w / 2, w / 2, -d / 2, d / 2, 0, h, wall), e)
        rf = bmesh.new(); hh = 1.6 + w * 0.15
        v = [rf.verts.new(p) for p in ((-w / 2 - 0.35, -d / 2 - 0.35, h), (w / 2 + 0.35, -d / 2 - 0.35, h), (w / 2 + 0.35, d / 2 + 0.35, h), (-w / 2 - 0.35, d / 2 + 0.35, h), (0, -d / 2 - 0.35, h + hh), (0, d / 2 + 0.35, h + hh))]
        rf.faces.new([v[0], v[1], v[4]]); rf.faces.new([v[3], v[5], v[2]]); rf.faces.new([v[0], v[4], v[5], v[3]]); rf.faces.new([v[1], v[2], v[5], v[4]])
        ro = par(mesh_obj(nm + "_r", rf), e); ro.data.materials.append(roof)
        par(box(nm + "_ch", w / 4 - 0.3, w / 4 + 0.3, -0.3, 0.3, h + hh * 0.4, h + hh + 0.8, M_STONE), e)
        par(box(nm + "_door", -0.45, 0.45, -d / 2 - 0.06, -d / 2 + 0.01, 0, 1.9, M_DOOR), e)
        floors = max(1, int(h // 2.6))
        for fl in range(floors):
            for j in (-1, 1):
                zz = 0.9 + fl * 2.6 + (0.6 if fl == 0 else 0)
                m = M_WIN if RH.random() < lit else M_DARK
                par(box(f"{nm}_win{fl}{j}", j * w / 4 - 0.4, j * w / 4 + 0.4, -d / 2 - 0.06, -d / 2 + 0.01, zz, zz + 1.0, m), e)
                par(box(f"{nm}_sh{fl}{j}a", j * w / 4 - 0.75, j * w / 4 - 0.45, -d / 2 - 0.09, -d / 2 - 0.05, zz, zz + 1.0, roof), e)
                par(box(f"{nm}_sh{fl}{j}b", j * w / 4 + 0.45, j * w / 4 + 0.75, -d / 2 - 0.09, -d / 2 - 0.05, zz, zz + 1.0, roof), e)
        return e
    k = 0
    for row in range(4):
        for col in range(6):
            x = 35.0 + col * 6.2 + RH.uniform(-1, 1) + row * 1.5; y = 78.0 + row * 6.0 + RH.uniform(-0.8, 0.8); z = 0.95 + row * 2.6
            if x > 66 and row < 1: continue
            w = RH.uniform(4.0, 5.6); h = RH.choice((3.4, 4.6, 6.0)); rot = RH.uniform(-0.12, 0.12)
            house(f"house{k}", x, y, z, w, RH.uniform(3.8, 4.6), h, rot, M_WALLS[k % len(M_WALLS)], M_ROOFS[(k * 3) % len(M_ROOFS)]); k += 1
    hill = ball("hillT", 1.0, mat_proc("hillG", "#4E7A3A", "#7AA04E", 2.0, bump=0.4, rough=0.9), sub=3); hill.location = (52, 100, -4); hill.scale = (34, 22, 14)
    # warehouse + crane + cargo on the quay
    wh = P("warehouse", (68.0, 80.0, 0.95)); par(box("wh_w", -5, 5, -4, 4, 0, 6, M_RWOOD if "M_RWOOD" in globals() else M_WOOD), wh)
    par(box("wh_door", -2.0, 2.0, -4.06, -3.98, 0, 4.0, M_DARK), wh); par(box("wh_roof", -5.4, 5.4, -4.4, 4.4, 6, 6.5, M_ROOFS[0]), wh)
    cr = P("crane", (46.0, 73.5, 0.95))
    par(beam("cr_post", (0, 0, 0), (0, 0, 7.0), 0.22, M_WOODD), cr); par(beam("cr_jib", (0, 0, 6.5), (0, -4.5, 7.6), 0.16, M_WOODD), cr)
    par(beam("cr_brace", (0, 0, 3.5), (0, -3.0, 7.2), 0.1, M_WOODD), cr); par(beam("cr_rope", (0, -4.4, 7.5), (0, -4.4, 3.0), 0.03, M_ROPE2, 5), cr)
    cc = crate("cr_load", 0, 0, 0.9, 0.3, 0); cc.parent = cr; cc.location = (0, -4.4, 2.2)
    for k in range(8):
        o = barrel(f"qb{k}", 0, 0, 0.9); o.location = (52 + (k % 4) * 0.85, 73.4 + (k // 4) * 0.85, 0.95)
    for k in range(5):
        o = crate(f"qc{k}", 0, 0, 0.9, 0.2 * k, 0); o.location = (58 + (k % 3) * 1.0, 73.6 + (k // 3) * 1.0, 0.95 + (0.9 if k == 4 else 0))
    # lanterns along the quay
    for k in range(7):
        x = 35.5 + k * 5.6
        beam(f"ql_post{k}", (x, 73.0, 0.95), (x, 73.0, 4.2), 0.07, M_BLACKI)
        cyl(f"ql_lamp{k}", x, 73.0, 4.0, 4.6, 0.22, M_GLASS, verts=10)
        ld = bpy.data.lights.new(f"ql_L{k}", "POINT"); ld.energy = 900; ld.color = srgb("#FFB860"); ld.shadow_soft_size = 0.3
        link(bpy.data.objects.new(f"ql_L{k}", ld)).location = (x, 72.6, 4.3)
    # bunting across the quay
    cu = bpy.data.curves.new("bunting", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(19)
    for k in range(20):
        t = k / 19; sp.points[k].co = (36 + 30 * t, 74.0, 6.0 - 1.4 * math.sin(math.pi * t), 1)
    cu.bevel_depth = 0.02; link(bpy.data.objects.new("bunting", cu)).data.materials.append(M_ROPE2)
    for k in range(19):
        t = (k + 0.5) / 19; x = 36 + 30 * t; z = 6.0 - 1.4 * math.sin(math.pi * t)
        tri = bmesh.new(); v = [tri.verts.new(p) for p in ((x - 0.35, 74.0, z), (x + 0.35, 74.0, z), (x, 74.0, z - 0.75))]; tri.faces.new(v)
        o = mesh_obj(f"flagB{k}", tri); o.data.materials.append(M_ROOFS[k % len(M_ROOFS)] if k % 2 else M_WALLS[1])
    # small boats moored at the pier, bobbing
    for k, (x, y, r) in enumerate(((34.5, 72.0, 0.2), (40.5, 74.5, -0.3), (34.2, 79.5, 0.15))):
        b = P(f"skiff{k}", (x, y, -1.6)); b.rotation_euler = (0, 0, r + 1.57); b.scale = (0.3, 0.3, 0.3)
        for nm, zlo, zhi, m in ((f"sk{k}_bot", -3.0, -1.55, M_REDP), (f"sk{k}_mid", -1.55, 0.45, M_WALLS[k + 1]), (f"sk{k}_top", 0.45, 3.0, M_WOOD)):
            o = loft(nm, zlo, zhi, m); o.parent = b
        par(beam(f"sk{k}_mast", (0, 1, 0.5), (0, 1, 14), 0.3, M_WOODD), b)
        for f, z in ((0, -1.6), (35, -1.45), (70, -1.6)):
            key(b, "location", f, z, 2)
        for fc in fcurves_of(b):
            if fc.data_path == "location": fc.modifiers.new("CYCLES")

    # ================================================================ HARBOUR v3: a real port. No boulders; stone quay wall in courses, wooden jetties on piles,
    # moored ships, a breakwater with the lighthouse on its tip, market stalls, nets, church tower.
    for i in range(3):
        bpy.data.objects[f"rock{i}"].location = (0, 0, -90)
    bpy.data.objects["quay"].location = (0, 0, -90)
    def mat_brick(name, c1, c2, mortar, scale=1.0):
        m, nt, out = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["Object"], mp.inputs[0])
        # bricks laid on the vertical face: use (x+y, z)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(mp.outputs[0], sep.inputs[0])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sep.outputs[0], ad.inputs[0]); nt.links.new(sep.outputs[1], ad.inputs[1])
        cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cmb.inputs[0]); nt.links.new(sep.outputs[2], cmb.inputs[1])
        nt.links.new(cmb.outputs[0], br.inputs["Vector"])
        br.inputs["Color1"].default_value = (*srgb(c1), 1); br.inputs["Color2"].default_value = (*srgb(c2), 1); br.inputs["Mortar"].default_value = (*srgb(mortar), 1)
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = 0.03; br.inputs["Brick Width"].default_value = 1.1; br.inputs["Row Height"].default_value = 0.45
        br.offset = 0.5
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.35
        nt.links.new(br.outputs["Color"], mx.inputs[1]); nt.links.new(nz.outputs["Color"], mx.inputs[2])
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.85
        nt.links.new(mx.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(mx.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.06
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs[0], out.inputs[0]); return m
    M_QWALL = mat_brick("quayWall", "#9A9282", "#BDB29C", "#4E4840", 1.0)
    M_CAP = mat_proc("capStone", "#B8AE98", "#D8CCB0", 4.0, bump=0.4, rough=0.8)
    M_WEED = mat_proc("weed", "#1E3A2A", "#3A5A30", 5.0, bump=0.5, rough=0.6)
    M_JETTY = mat_planks("jetty", "#7A5432", "#B07A48", 18, axis=0, c3="#946238", rough=0.6, emit=0.06)
    M_PILE = mat_proc("pile", "#3A2A1E", "#5E4430", 6.0, (1, 1, 5), 0.5, 0.8)
    # quay wall in stone courses, with a capstone lip, weed at the waterline, iron rings and steps down to the water
    box("quayW", 18.0, 76.0, 71.6, 76.0, -3.0, 0.8, M_QWALL)
    box("quayT2", 18.0, 33.0, 72.0, 100.0, 0.8, 0.95, M_COBB)
    rbox("quayCap", 17.8, 76.2, 71.4, 72.4, 0.8, 1.08, M_CAP, r=0.04)
    box("quayWeed", 18.0, 76.0, 71.55, 71.62, -2.2, -1.25, M_WEED)
    for k in range(9):
        ring(f"qring{k}", 0.22, 0.04, M_BLACKI, (21 + k * 6.3, 71.5, 0.2), rot=(math.radians(90), 0, 0))
    for j in range(7):   # stone steps descending along the wall
        rbox(f"qstep{j}", 40.5 + j * 0.55, 41.1 + j * 0.55, 70.6, 71.6, 0.8 - j * 0.42 - 0.42, 0.8 - j * 0.42, M_CAP, r=0.03)
    # wooden jetties on piles
    def jetty(nm, x, y0, y1, w=2.4):
        rbox(nm + "_deck", x - w / 2, x + w / 2, y0, y1, 0.42, 0.62, M_JETTY, r=0.02)
        n = int((y1 - y0) / 2.0) + 1
        for k in range(n):
            y = y0 + k * (y1 - y0) / (n - 1)
            for sx in (-1, 1):
                cyl(f"{nm}_pile{k}{sx}", x + sx * (w / 2 - 0.1), y, -4.0, 1.3 if k % 2 == 0 else 0.42, 0.16, M_PILE, verts=10)
            beam(f"{nm}_xb{k}", (x - w / 2, y, -0.3), (x + w / 2, y, 0.3), 0.06, M_PILE, 6)
        for sx in (-1, 1): cyl(f"{nm}_boll{sx}", x + sx * 0.8, y0 + 0.6, 0.62, 1.1, 0.14, M_BLACKI, verts=10, r_top=0.17)
        lantern_post(nm + "_lan", x + 0.9, y0 + 0.5, 2.6, side=-1)
        for o in list(bpy.data.objects):
            if o.name.startswith(nm + "_lan_") and o.parent is None: o.location.z += 0.62
    jetty("jettyW", 26.0, 61.0, 71.6); jetty("jettyE", 58.0, 60.0, 71.6)
    # moored ships: lofted hull (same lines as the rival, smaller), two masts with furled sails, mooring lines
    M_FURL = mat_proc("furl", "#D8CCAA", "#F2E8CC", 3.0, bump=0.3, rough=0.9)
    def moored(nm, x, y, rotz, hull, sc=0.42, ph=0):
        e = P(nm, (x, y, -1.7)); e.rotation_euler = (0, 0, rotz); e.scale = (sc, sc, sc)
        for n2, zlo, zhi, m in ((nm + "_bot", -3.0, -1.55, M_RBOT), (nm + "_mid", -1.55, 0.45, hull), (nm + "_top", 0.45, 3.0, M_RWOOD)):
            par(loft(n2, zlo, zhi, m), e)
        par(rbox(nm + "_deck", -2.5, 2.5, -6.8, 9.0, 0.45, 0.55, M_RDECK, r=0.02), e)
        par(rbox(nm + "_poop", -2.4, 2.4, -7.1, -4.2, 0.5, 2.3, hull, r=0.05), e)
        for my, h in ((1.0, 16.0), (-4.5, 12.0)):
            par(smooth(cyl(nm + f"_m{my}", 0, my, 0.5, h, 0.22, M_WOODD, verts=12, r_top=0.12)), e)
            for z, w in ((h * 0.45, 4.2), (h * 0.78, 3.2)):
                par(beam(nm + f"_y{my}{z:.0f}", (-w, my, z), (w, my, z), 0.09, M_WOODD), e)
                par(beam(nm + f"_f{my}{z:.0f}", (-w * 0.9, my + 0.1, z - 0.25), (w * 0.9, my + 0.1, z - 0.25), 0.26, M_FURL, 10), e)
            for sx in (-1, 1): par(beam(nm + f"_sh{my}{sx}", (sx * 2.5, my - 1.0, 1.2), (0, my, h - 0.5), 0.03, M_ROPE2, 4), e)
        par(beam(nm + "_bsp", (0, 8.6, 1.9), (0, 14.0, 3.6), 0.12, M_WOODD), e)
        par(beam(nm + "_stay", (0, 1.0, 15.5), (0, 14.0, 3.6), 0.03, M_ROPE2, 4), e)
        par(quad(nm + "_flag", (0, 1.0, 16.6), 1.4, 0.8, mat_flat(nm + "flagM", srgb("#2E5A9A" if ph else "#B8402E"), 0.8, emit=0.2), rot=(0, 0, math.radians(90))), e)
        for f, r_ in ((0, 0.02), (50, -0.02), (100, 0.02)):
            key(e, "rotation_euler", f + ph, r_, 1)
        for fc in fcurves_of(e):
            if fc.data_path == "rotation_euler": fc.modifiers.new("CYCLES")
        return e
    M_HULLB = mat_planks("hullBlue", "#2E4E8A", "#4A6EB0", 14, rough=0.4, emit=0.08)
    M_HULLG = mat_planks("hullGreen", "#2E6A4A", "#4A9068", 14, rough=0.4, emit=0.08)
    moored("mshipW", 22.6, 66.0, 0.0, M_HULLB)
    moored("mshipE", 61.6, 65.5, 0.0, M_HULLG, ph=30)
    for k, (a, b) in enumerate((((22.6, 69.5, -0.3), (25.2, 71.0, 1.0)), ((23.4, 62.5, -0.3), (25.2, 62.0, 1.0)), ((61.0, 69.0, -0.3), (58.8, 70.8, 1.0)), ((60.8, 62.0, -0.3), (58.8, 61.2, 1.0)))):
        beam(f"mline{k}", a, b, 0.03, M_ROPE2, 4)
    # skiffs move to sit beside the jetties
    for k, (x, y) in enumerate(((29.0, 67.0), (55.0, 66.0), (29.0, 62.5))):
        bpy.data.objects[f"skiff{k}"].location.x = x; bpy.data.objects[f"skiff{k}"].location.y = y
    # breakwater: a curved arm of big squared stones, lighthouse on the tip
    RB_ = random.Random(31)
    pts = [(76.0, 73.0), (75.0, 68.0), (73.0, 63.5), (70.0, 59.5), (66.5, 57.0)]
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for k in range(6):
            t = k / 6; x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t; a = math.atan2(y1 - y0, x1 - x0)
            for row, (dz, s_) in enumerate(((-2.6, 1.25), (-1.4, 1.1), (-0.2, 1.0))):
                o = rbox(f"bw{i}{k}{row}", -s_, s_, -1.6 + row * 0.15, 1.6 - row * 0.15, -0.7, 0.7, M_CAP if row == 2 else M_STONE, r=0.12)
                o.location = (x + RB_.uniform(-0.2, 0.2), y + RB_.uniform(-0.2, 0.2), dz + 0.7); o.rotation_euler = (RB_.uniform(-0.05, 0.05), RB_.uniform(-0.05, 0.05), a + RB_.uniform(-0.08, 0.08))
    LHN = Vector((65.5, 56.4, 1.3)); d_ = LHN - Vector((47, 78, 3.0))
    for nm in ("lh_tower", "lh_top", "lh_roof", "lhL"):
        bpy.data.objects[nm].location += d_
    cyl("lh_base", LHN.x, LHN.y, -2.0, 1.4, 2.4, M_CAP, verts=24)
    for k in range(5):   # red/white bands on the tower
        cyl(f"lh_band{k}", LHN.x, LHN.y, 1.4 + 0.6 + k * 2.2, 1.4 + 1.5 + k * 2.2, 1.38 - k * 0.075, M_REDD, verts=24)
    cyl("lh_gal", LHN.x, LHN.y, 11.2, 11.4, 1.6, M_BLACKI, verts=24)
    # market stalls with striped awnings, nets drying, lobster pots
    M_AWN = [mat_stripes(f"awn{k}", c, "#FFF4E0", 8.0, axis=0) for k, c in enumerate(("#C8402E", "#2E6AB0", "#E0A030"))]
    for k, x in enumerate((24.0, 28.5, 63.0)):
        e = P(f"stall{k}", (x, 75.2, 0.95))
        for sx in (-1, 1):
            for sy in (-1, 1): par(beam(f"stall{k}p{sx}{sy}", (sx * 1.6, sy * 0.9, 0), (sx * 1.6, sy * 0.9, 2.4 + (0.4 if sy > 0 else 0)), 0.06, M_WOODD), e)
        par(rbox(f"stall{k}t", -1.7, 1.7, -0.95, 0.95, 0.9, 1.05, M_WOOD, r=0.02), e)
        aw = par(box(f"stall{k}a", -1.9, 1.9, -1.4, 1.1, 0, 0.06, M_AWN[k]), e); aw.location.z = 2.6; aw.rotation_euler = (-0.25, 0, 0)
        for j in range(4):
            b_ = par(ball(f"stall{k}f{j}", 0.22, (M_GOLD, M_REDP, M_WALLS[4], M_ROOFS[4])[j], sub=2), e); b_.location = (-1.2 + j * 0.8, -0.3, 1.2)
    M_NET = mat_flat("netM", srgb("#6A5A44"), 0.9)
    for k, x in enumerate((35.0, 70.5)):
        beam(f"netpole{k}a", (x - 1.5, 73.5, 0.95), (x - 1.5, 73.5, 3.6), 0.07, M_WOODD); beam(f"netpole{k}b", (x + 1.5, 73.5, 0.95), (x + 1.5, 73.5, 3.6), 0.07, M_WOODD)
        for j in range(9):
            t = j / 8; beam(f"net{k}v{j}", (x - 1.5 + 3 * t, 73.5, 3.5), (x - 1.5 + 3 * t + 0.1, 73.55, 1.6 + 0.5 * math.sin(math.pi * t)), 0.012, M_NET, 4)
        for j in range(5):
            beam(f"net{k}h{j}", (x - 1.5, 73.5, 3.4 - j * 0.4), (x + 1.5, 73.5, 3.4 - j * 0.4 + 0.08), 0.012, M_NET, 4)
    for k in range(6):
        cyl(f"pot{k}", 66.0 + (k % 3) * 0.75, 73.6 + (k // 3) * 0.7, 0.95, 1.55, 0.32, M_WOODP, verts=8, r_top=0.26)
    # church tower on the hill
    cyl("church_t", 57.0, 93.0, 6.0, 20.0, 1.6, M_WALLS[0], verts=4)
    cyl("church_s", 57.0, 93.0, 20.0, 25.0, 1.9, M_ROOFS[0], verts=4, r_top=0.05)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        box(f"church_w{k}", 57.0 + 1.13 * math.cos(a) - 0.3, 57.0 + 1.13 * math.cos(a) + 0.3, 93.0 + 1.13 * math.sin(a) - 0.3, 93.0 + 1.13 * math.sin(a) + 0.3, 15.5, 17.5, M_WIN)

    # ================================================================ camera rig
    cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 21; cam_d.clip_start = 0.03; cam_d.clip_end = 250
    cam = link(bpy.data.objects.new("cam", cam_d)); sc.camera = cam
    rig = link(bpy.data.objects.new("CamRig", None)); tgt = link(bpy.data.objects.new("CamTarget", None)); foc = link(bpy.data.objects.new("Focus", None))
    cam.parent = rig
    c_ = rig.constraints.new("TRACK_TO"); c_.target = tgt; c_.track_axis = "TRACK_NEGATIVE_Z"; c_.up_axis = "UP_Y"
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = foc; cam_d.dof.aperture_fstop = 3.2
    CAM_MODES = {}
    def cam_keys(s, keys, lens=21):
        f0, r0, t0, roll0, _ = keys[0]
        jkey(rig, "location", s, Vector(r0)); jkey(tgt, "location", s, Vector(t0))
        jkey(cam, "rotation_euler", s, math.radians(roll0), 2); jkey(cam_d, "lens", s, lens)
        for f, rp, tp, roll, mode in keys:
            g = G(s, f)
            key(rig, "location", g, Vector(rp)); key(tgt, "location", g, Vector(tp)); key(cam, "rotation_euler", g, math.radians(roll), 2)
            CAM_MODES[g] = "LINEAR" if mode == "L" else "SINE"
    def focus_keys(s, keys):
        jkey(foc, "location", s, Vector(keys[0][1]))
        for f, p in keys:
            key(foc, "location", G(s, f), Vector(p))

    # ================================================================ characters
    def empty(name, parent=None, loc=(0, 0, 0)):
        e = link(bpy.data.objects.new(name, None)); e.parent = parent; e.location = loc
        return e
    def face_cam(o):
        c = o.constraints.new("LOCKED_TRACK"); c.target = cam; c.track_axis = "TRACK_NEGATIVE_Y"; c.lock_axis = "LOCK_Z"
    def card(name, rel, W, H, piv, tint, layer_y=0.0):
        px, py = piv
        bm = bmesh.new()
        vs = [bm.verts.new(((cx - px) * S, layer_y, (py - cy) * S)) for cx, cy in [(0, H), (W, H), (W, 0), (0, 0)]]
        f = bm.faces.new(vs); lay = bm.loops.layers.uv.new("UVMap")
        for lp, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            lp[lay].uv = uv
        o = mesh_obj(name, bm); o.data.materials.append(mat_char(name + "_M", rel, tint))
        return o



    # ================================================================ characters (legs / body / arms / head layers)
    CW, CH, PIV, NECK = 740, 1600, (370, 1563), (370, 716)
    ARMS = ["hang", "hip", "up", "cheek", "point", "hip1", "walkA", "walkB"]
    FACES = ["deadpan", "blink", "sus", "smug", "shock", "happy", "panic"]
    class Char:
        def __init__(self, tag, arms, tint=(1, 1, 1), src=None):
            self.tag = tag; src = src or tag
            self.root = empty(tag + "_root"); face_cam(self.root)
            self.flip = empty(tag + "_flip", self.root)
            self.ctl = empty(tag + "_ctl", self.flip)
            self.neck_z = (PIV[1] - NECK[1]) * S
            self.neck = empty(tag + "_neck", self.ctl, (0, 0, self.neck_z)); self.neck.scale = (HEADS,) * 3
            self.T = {"l": {}, "a": {}, "h": {}}
            for k in ("stand", "a", "b", "wide"):
                o = card(f"{tag}_legs_{k}", f"ch/legs_{k}.png", CW, CH, PIV, tint, 0.006); o.parent = self.ctl; self.T["l"][k] = o
            b = card(f"{tag}_body", f"ch/{tag}_body.png", CW, CH, PIV, tint, 0.0); b.parent = self.ctl; self.body = b
            for k in arms:
                o = card(f"{tag}_a_{k}", f"ch/{src}_a_{k}.png", CW, CH, PIV, tint, -0.008); o.parent = self.ctl; self.T["a"][k] = o
            for k in FACES:
                o = card(f"{tag}_h_{k}", f"ch/{src}_h_{k}.png", CW, CH, NECK, tint, -0.016); o.parent = self.neck; self.T["h"][k] = o
            self.ev = {"l": [], "a": [], "h": []}
            self.blob = no_shadow(quad(tag + "_blob", (0, 0, 0.015), 1.0, 1.0, M_BLOB, rot=(math.radians(90), 0, 0))); self.blob.scale = (0.85, 0.5, 1); self.blob.parent = self.root
            self.root.location = (0, 0, -60)
        def _ev(self, kind, s, f, name): self.ev[kind].append((G(s, f), name))
        def pose(self, s, f, name, squash=True):
            self._ev("a", s, f, name)
            if squash and name:
                g = G(s, f)
                for dg, v in ((-1, (1, 1, 1)), (0, (1.06, 1, 0.93)), (3, (0.98, 1, 1.03)), (6, (1, 1, 1))):
                    key(self.ctl, "scale", g + dg, Vector(v))
        def legs(self, s, f, name): self._ev("l", s, f, name)
        def face(self, s, f, name, pop=True):
            self._ev("h", s, f, name)
            if pop and name:
                g = G(s, f)
                for dg, v in ((-1, 1.0), (0, 1.08), (2, 1.0)):
                    key(self.neck, "scale", g + dg, Vector((HEADS * v,) * 3))
        def blink(self, s, f, back): self.face(s, f, "blink", False); self.face(s, f + 3, back, False)
        def talk(self, s, f0, f1, a, b, step=5):
            f, i = f0, 0
            while f < f1:
                self.face(s, f, a if i % 2 == 0 else b, False); f += step; i += 1
                key(self.neck, "location", G(s, f), self.neck_z + (0.014 if i % 2 else 0.0), 2)
            key(self.neck, "location", G(s, f + step), self.neck_z, 2)
        def place(self, s, pos, facing=1, arms="hang", face="deadpan", legs="stand"):
            jkey(self.root, "location", s, Vector(pos)); jkey(self.flip, "scale", s, Vector((facing, 1, 1)))
            self.pose(s, -45, arms, False); self.face(s, -45, face, False); self.legs(s, -45, legs)
        def move(self, s, f, pos): key(self.root, "location", G(s, f), Vector(pos))
        def lean(self, s, f, deg): key(self.ctl, "rotation_euler", G(s, f), math.radians(deg), 1)
        def hop(self, s, f, h=0.25, n=8):
            for df, z in ((0, 0), (n // 2, h), (n, 0)):
                key(self.flip, "location", G(s, f + df), z, 2)
        def walk(self, s, f0, p0, p1, arms_after="hang", speed=0.9):
            """real steps: legs swap every 4 frames, the body bobs and travels one stride per 16 frames"""
            p0, p1 = Vector(p0), Vector(p1); n = max(8, int(round((p1 - p0).length / speed * 16 / 4)) * 4)
            key(self.root, "location", G(s, f0), p0); key(self.root, "location", G(s, f0 + n), p1)
            seq = ["a", "stand", "b", "stand"]
            for i in range(n // 4):
                f = f0 + i * 4
                self.legs(s, f, seq[i % 4])
                if i % 2 == 0: self.pose(s, f, "walkA" if (i // 2) % 2 == 0 else "walkB", False)
                key(self.flip, "location", G(s, f), 0.0, 2); key(self.flip, "location", G(s, f + 2), 0.05, 2)
                key(self.ctl, "rotation_euler", G(s, f), math.radians(3 if i % 2 == 0 else -3), 1)
            key(self.flip, "location", G(s, f0 + n), 0.0, 2); key(self.ctl, "rotation_euler", G(s, f0 + n + 3), 0.0, 1)
            self.legs(s, f0 + n, "stand"); self.pose(s, f0 + n, arms_after)
            return f0 + n
        def off(self, s):
            for k in "lah": self._ev(k, s, -45, None)
            self.vis_body(s, False)
        def vis_body(self, s, on): self.body_ev = getattr(self, "body_ev", []) + [(G(s, -45), on)]
        def finalize(self):
            for kind in "lah":
                ev = sorted(self.ev[kind], key=lambda e: e[0])
                for i, (g, name) in enumerate(ev):
                    g1 = ev[i + 1][0] if i + 1 < len(ev) else 99999
                    if name and g1 > g: vis(self.T[kind][name], g, g1)
                for o in self.T[kind].values(): VIS.setdefault(o.name, (o, []))
            # body + blob follow the legs layer (visible whenever any legs are)
            ev = sorted(self.ev["l"], key=lambda e: e[0])
            for i, (g, name) in enumerate(ev):
                g1 = ev[i + 1][0] if i + 1 < len(ev) else 99999
                if name and g1 > g: vis(self.body, g, g1); vis(self.blob, g, g1)
            VIS.setdefault(self.body.name, (self.body, [])); VIS.setdefault(self.blob.name, (self.blob, []))
            set_interp(self.root, "location", "LINEAR")
            key(self.ctl, "location", 1, 0.0, 2); key(self.ctl, "location", 13500, 0.0, 2); add_noise(self.ctl, "location", 2, 0.012, 20)
            key(self.neck, "rotation_euler", 1, 0.0, 1); key(self.neck, "rotation_euler", 13500, 0.0, 1); add_noise(self.neck, "rotation_euler", 1, 0.06, 26)
    M_BLOB = mat_emit_img("blobM", "fx/blob.png", strength=1.0)

    FXM = {}
    def fx(tex, s, f0, f1, pos, size, rise=(0, 0, 0.12), aspect=1.0, strength=1.5, grow=1.0, spin=0.0):
        if tex not in FXM:
            FXM[tex] = mat_emit_img("fx_" + tex, f"fx/{tex}.png", strength=strength)
        o = no_shadow(quad(f"fx_{tex}_{s}_{f0}_{len(bpy.data.objects)}", pos, size * aspect, size, FXM[tex])); face_cam(o)
        key(o, "location", G(s, f0), Vector(pos)); key(o, "location", G(s, f1), Vector(pos) + Vector(rise))
        for f, v in ((f0 - 1, 0.2), (f0, 1.15), (f0 + 3, 1.0), (f1, grow)):
            key(o, "scale", G(s, f), Vector((v, v, v)))
        vis(o, G(s, f0), G(s, f1))
        return o
    def dust(s, f, pos, n=4, size=0.7, spread=0.8):
        for i in range(n):
            a = i / n * 6.28 + 0.4
            fx("dust", s, f + i % 2, f + 16 + i, (pos[0] + math.cos(a) * spread * 0.4, pos[1] - 0.05 * i, pos[2] + 0.15), size * (0.8 + 0.2 * (i % 3)),
               rise=(math.cos(a) * spread, 0, 0.35 + 0.15 * (i % 2)), grow=1.5, strength=1.25)

    # ================================================================ lighting looks
    def sunq(v): return Vector(v).to_track_quat("-Z", "Y")

    TINTS = []
    for m_ in bpy.data.materials:
        if m_.use_nodes and m_.node_tree.nodes.get("TINT"): TINTS.append(m_.node_tree.nodes["TINT"].outputs[0])
    def look(s, name):
        L = LOOKS[name]
        jkey(sun_d, "energy", s, L["sun_e"]); jkey(sun_d, "color", s, srgb(L["sun_c"])); jkey(sun, "rotation_quaternion", s, L["sun_q"])
        jkey(bg.inputs["Color"], "default_value", s, (*srgb(L["wc"]), 1)); jkey(bg.inputs["Strength"], "default_value", s, L["ws"])
        jkey(fill_d, "energy", s, L["fill"]); jkey(fill_d, "color", s, srgb(L["fill_c"]))
        for lt in LAMPS: jkey(lt, "energy", s, L["lamps"])
        for nm, k in (("HOR", "hor"), ("ZEN", "zen"), ("CLOUD", "cloud")):
            jkey(SKY.nodes[nm].outputs[0], "default_value", s, (*srgb(L[k]), 1))
        jkey(SKY.nodes["EM"].inputs["Strength"], "default_value", s, L["sky"])
        if FOG:
            jkey(FOG.inputs["Density"], "default_value", s, L["fog"]); jkey(FOG.inputs["Color"], "default_value", s, (*srgb(L["fog_c"]), 1))
        for t in TINTS: jkey(t, "default_value", s, (*L["tint"], 1))
        jkey(sun_disk, "location", s, Vector(L["sundisk"]))
    for nm, c in (("HOR", "#FFD8A6"), ("ZEN", "#3F6FD8"), ("CLOUD", "#FFF1E2")):
        SKY.nodes[nm].outputs[0].default_value = (*srgb(c), 1)

    # petals (spring): looped fall


    # ================================================================ FULL FABLE, ONE CONTINUOUS TAKE (38.3 s, no cuts)
    LIFT = P("LIFT"); SHIP.parent = LIFT
    STREAM.parent = SHIP
    for o in (rig, tgt, foc): o.parent = SHIP
    cap = Char("cap", ["hang", "hip", "pour", "pour2", "jugH", "jugL", "jugT", "up", "cheek"])
    sail = Char("sail", ["hang", "up", "cheek", "hip"])
    riv = Char("riv", ["hang", "hip", "point", "up", "cheek"])
    rowA = Char("rowA", ["hang", "up", "cheek", "rowF", "rowP"], src="sail")
    rowB = Char("rowB", ["hang", "up", "cheek", "rowF", "rowP"], src="sail")
    rowC = Char("rowC", ["hang", "up", "cheek", "rowF", "rowP"], src="sail")
    rowD = Char("rowD", ["hang", "up", "cheek", "rowF", "rowP"], src="sail")
    ROWERS = [rowA, rowB, rowC, rowD]
    CHARS = [cap, sail, riv] + ROWERS
    for ch in (cap, sail): ch.root.parent = SHIP
    for ch in [riv] + ROWERS: ch.root.parent = RSHIP
    TINTS = []
    for m_ in bpy.data.materials:
        if m_.use_nodes and m_.node_tree.nodes.get("TINT"): TINTS.append(m_.node_tree.nodes["TINT"].outputs[0])
    LOOKS = {
        "storm": dict(sun_e=5.2, sun_c="#FFB890", sun_q=sunq((0.55, -0.7, -0.40)), wc="#5262D4", ws=0.8, fill=380, fill_c="#8EA2FF", lamps=380,
                      hor="#FF9C70", zen="#3444B0", cloud="#AC9CDC", sky=1.45, fog=0.008, fog_c="#BCB2EA", tint=(1.0, 0.97, 1.02), sundisk=(-48, 150, -60)),
        "gold":  dict(sun_e=7.8, sun_c="#FFB070", sun_q=sunq((0.35, -0.9, -0.24)), wc="#5A72D8", ws=0.5, fill=220, fill_c="#9AB0FF", lamps=200,
                      hor="#FFC88E", zen="#4A70D0", cloud="#FFE2CC", sky=1.55, fog=0.007, fog_c="#FFD6B0", tint=(1.02, 0.98, 0.93), sundisk=(-48, 150, 26)),
    }
    def look_key(s, f, name):
        L = LOOKS[name]; g = G(s, f)
        key(sun_d, "energy", g, L["sun_e"]); key(sun_d, "color", g, srgb(L["sun_c"])); key(sun, "rotation_quaternion", g, L["sun_q"])
        key(bg.inputs["Color"], "default_value", g, (*srgb(L["wc"]), 1)); key(bg.inputs["Strength"], "default_value", g, L["ws"])
        key(fill_d, "energy", g, L["fill"]); key(fill_d, "color", g, srgb(L["fill_c"]))
        for lt in LAMPS: key(lt, "energy", g, L["lamps"])
        for nm, k in (("HOR", "hor"), ("ZEN", "zen"), ("CLOUD", "cloud")):
            key(SKY.nodes[nm].outputs[0], "default_value", g, (*srgb(L[k]), 1))
        key(SKY.nodes["EM"].inputs["Strength"], "default_value", g, L["sky"])
        if FOG:
            key(FOG.inputs["Density"], "default_value", g, L["fog"]); key(FOG.inputs["Color"], "default_value", g, (*srgb(L["fog_c"]), 1))
        for t in TINTS: key(t, "default_value", g, (*L["tint"], 1))
        key(sun_disk, "location", g, Vector(L["sundisk"]))
    for f, r, p, z in ((0, 0.038, 0.015, 0.08), (45, -0.038, -0.015, -0.08), (90, 0.038, 0.015, 0.08)):
        key(SHIP, "rotation_euler", f, r, 1); key(SHIP, "rotation_euler", f, p, 0); key(SHIP, "location", f, z, 2)
    for fc in fcurves_of(SHIP):
        if fc.data_path in ("rotation_euler", "location"): fc.modifiers.new("CYCLES")
    def flash(s, f, k=1.0, base=5.2):
        em = SKY.nodes["EM"].inputs["Strength"]
        for df, v in ((-1, 1.45), (0, 5.5 * k), (2, 2.0), (4, 3.6 * k), (7, 1.45)):
            key(em, "default_value", G(s, f + df), v)
        for df, v in ((-1, base), (0, 16.0 * k), (2, 7.0), (4, 12.0 * k), (7, base)):
            key(sun_d, "energy", G(s, f + df), v)

    # ---------------- camera, fable-kit style: each beat = a held framing with a slow push; beats are joined by fast 8-frame whips (no cuts)
    # (start frame, cam_a, tgt_a, roll, lens_a, cam_b, tgt_b, lens_b, whip_frames)   a -> b is the slow push during the beat
    BEATS = [
        (0,    (1.62, -0.45, 1.00), (3.17, 1.45, 1.70), -10, 21, (1.82, -0.15, 1.05), (3.17, 1.45, 1.66), 21, 0),   # He poured oil
        (43,   (3.20, 0.20, 3.20), (5.40, 2.00, -1.60), 8, 21, (3.30, 0.40, 2.90), (5.40, 2.10, -1.60), 21, 8),     # on a raging sea.
        (89,   (-3.0, -12.0, 9.0), (2.0, 15.0, 1.0), -6, 21, (-3.0, -10.5, 8.6), (2.0, 15.0, 1.2), 21, 8),         # You see, a storm
        (130,  (3.00, -6.00, 6.00), (14.0, 50.0, 1.5), 3, 55, (3.00, -6.00, 6.00), (14.0, 50.0, 1.2), 66, 8),       # swallowing every ship on the coast.
        (199,  (-8.0, -10.0, 6.0), (-7.0, 20.0, 1.0), -4, 24, (-8.0, -8.5, 5.8), (-7.0, 20.0, 1.0), 24, 8),         # The first crew
        (235,  (4.50, -8.00, 7.00), (44.0, 78.0, 4.0), 0, 30, (4.50, -8.00, 7.00), (44.0, 78.0, 4.0), 40, 8),       # to reach the harbour
        (268,  (4.50, -8.00, 7.00), (40.0, 74.6, 2.6), 0, 110, (4.50, -8.00, 7.00), (40.0, 74.6, 2.6), 122, 6),    # the King's gold.
        (304,  (-11.30, 28.95, 1.85), (-13.2, 27.0, 1.95), 6, 21, (-11.55, 28.70, 1.90), (-13.2, 27.0, 1.95), 21, 8),     # His rival did it the proper way.
        (358,  (-9.30, 31.5, 1.80), (-14.0, 29.0, 7.5), -8, 21, (-9.40, 31.3, 1.90), (-14.0, 29.0, 7.8), 21, 8),    # Full sails.
        (386,  (-0.80, 37.0, 0.90), (-10.0, 27.5, -0.7), 4, 21, (-1.20, 36.0, 1.00), (-10.0, 27.5, -0.5), 21, 8),     # Every man rowing.
        (427,  (1.87, -0.20, 1.35), (3.17, 1.45, 1.60), -6, 21, (2.02, 0.00, 1.38), (3.17, 1.45, 1.55), 21, 8),     # Our captain just grabbed a jug.
        (490,  (1.97, 0.05, 1.75), (3.17, 1.42, 1.55), 0, 26, (1.99, 0.08, 1.75), (3.17, 1.42, 1.52), 26, 6),      # Oil.  (punch in)
        (517,  (-11.35, 28.90, 2.05), (-13.2, 27.0, 2.0), -4, 21, (-11.55, 28.70, 2.05), (-13.2, 27.0, 2.0), 21, 8),    # The rival laughed. He's feeding
        (580,  (-11.85, 28.40, 2.05), (-13.2, 27.0, 2.0), -6, 21, (-11.9, 28.35, 2.05), (-13.2, 27.0, 2.0), 21, 5),  # the fish! (punch in)
        (602,  (-8.0, 20.0, 4.50), (-12.0, 60.0, 6.0), 0, 24, (-8.0, 21.5, 4.60), (-12.0, 60.0, 6.5), 24, 8),       # Then the monster wave
        (650,  (-9.50, 30.0, 1.40), (-14.0, 52.0, 8.0), 10, 21, (-9.50, 29.4, 1.45), (-14.0, 52.0, 9.0), 21, 8),    # came.
        (675,  (-4.50, 22.0, 4.00), (-14.0, 28.0, 3.0), 4, 24, (-4.60, 22.0, 4.10), (-14.0, 28.0, 3.0), 24, 8),     # It smashed the rival's
        (706,  (-5.00, 21.0, 4.50), (-14.0, 28.0, 9.0), 6, 24, (-5.00, 21.0, 4.50), (-14.0, 28.0, 9.5), 24, 6),     # sails
        (725,  (-3.50, 16.0, 7.00), (-14.0, 28.0, 1.5), 2, 24, (-3.30, 16.6, 6.80), (-14.0, 28.0, 1.5), 24, 8),     # and spun his ship around.
        (769,  (5.00, -3.00, 9.00), (3.0, 4.0, -1.6), 0, 21, (5.00, -2.50, 8.50), (3.0, 4.0, -1.6), 21, 8),         # But where the oil had spread,
        (826,  (9.00, -1.00, 0.60), (2.0, 4.0, 0.2), -4, 21, (8.80, -0.20, 0.70), (2.0, 4.0, 0.3), 21, 8),          # the wave just rolled underneath.
        (880,  (1.87, -0.10, 1.45), (3.17, 1.45, 1.70), -6, 21, (1.92, -0.05, 1.45), (3.17, 1.45, 1.70), 21, 8),    # It never
        (892,  (2.07, 0.15, 1.50), (3.17, 1.45, 1.65), -3, 24, (2.09, 0.18, 1.50), (3.17, 1.45, 1.65), 24, 5),      # broke. (punch in)
        (916,  (3.40, -0.60, 3.40), (6.50, 4.00, -1.6), 6, 21, (3.60, 0.00, 3.00), (6.50, 4.20, -1.6), 21, 8),      # You see, oil makes the sea slippery.
        (986,  (4.60, -1.50, -0.60), (6.0, 6.0, -1.5), 3, 21, (4.60, 0.00, -0.60), (6.0, 7.5, -1.5), 21, 8),        # The wind can't grip it,
        (1023, (12.0, -8.0, 4.00), (2.0, 6.0, 1.0), -3, 21, (11.0, -7.0, 3.80), (2.0, 6.0, 1.0), 21, 8),            # so the waves can't break.
        (1070, (0.60, -1.20, 1.50), (2.0, 6.0, 6.0), -4, 21, (0.70, -1.10, 1.45), (2.0, 6.0, 6.5), 21, 8),          # And in the very next storm...
        (1120, (1.42, -0.75, 0.95), (3.17, 1.45, 1.70), -10, 21, (1.62, -0.45, 1.00), (3.17, 1.45, 1.70), 21, 8),   # he poured  -> frame 0 (loop)
    ]
    LEN[1] = 1150
    def _sm(u): return u * u * u * (u * (u * 6 - 15) + 10)
    def _beat_at(k, f):
        b = BEATS[k]; end = (BEATS[k + 1][0] - BEATS[k + 1][8]) if k + 1 < len(BEATS) else LEN[1]
        u = max(0.0, min(1.0, (f - b[0]) / max(1, end - b[0]))); u = u * 0.85 + u * u * (3 - 2 * u) * 0.15
        L = lambda a, c: Vector(a) + (Vector(c) - Vector(a)) * u
        return L(b[1], b[5]), L(b[2], b[6]), b[3], b[4] + (b[7] - b[4]) * u
    def path(f):
        f = max(0, min(LEN[1], f))
        k = 0
        while k + 1 < len(BEATS) and f >= BEATS[k + 1][0] - BEATS[k + 1][8]: k += 1
        nxt = BEATS[k + 1] if k + 1 < len(BEATS) else None
        if k >= 1 and f < BEATS[k][0]:      # inside the whip into beat k
            w = BEATS[k][8]; u = _sm((f - (BEATS[k][0] - w)) / w)
            c0, t0, r0, l0 = _beat_at(k - 1, BEATS[k][0] - w); b = BEATS[k]
            d0 = (t0 - c0).normalized(); d1 = (Vector(b[2]) - Vector(b[1])).normalized()
            c = c0 + (Vector(b[1]) - c0) * u
            d = (d0 * (1 - u) + d1 * u).normalized(); t = c + d * 6.0
            if u > 0.999: t = Vector(b[2])
            return c, t, r0 + (b[3] - r0) * u, l0 + (b[4] - l0) * u
        return _beat_at(k, f)
    s = 1
    look(s, "storm"); jkey(cam, "location", s, Vector((0, 0, 0)))
    for ch in CHARS: ch.off(s)
    vis_scene(RAIN, s)
    cam_keys(s, [(f, tuple(path(f)[0]), tuple(path(f)[1]), path(f)[2], "L") for f in range(-6, LEN[s] + 7, 1)], lens=21)
    for f in range(-6, LEN[s] + 7, 1):
        key(foc, "location", G(s, f), path(f)[1])
        key(cam.data, "lens", G(s, f), path(f)[3])
    for fc in fcurves_of(cam.data):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    RSH = random.Random(5)
    def cam_shake(f0, amp, n=12):
        key(cam, "location", G(1, f0 - 1), Vector((0, 0, 0)))
        for k_ in range(n):
            a = amp * (1 - k_ / n) ** 1.5
            key(cam, "location", G(1, f0 + k_), Vector((RSH.uniform(-a, a), RSH.uniform(-a, a), RSH.uniform(-a * 0.5, a * 0.5))))
        key(cam, "location", G(1, f0 + n), Vector((0, 0, 0)))
    for f0, amp, n in ((1, 0.06, 12), (490, 0.03, 8), (580, 0.03, 8), (650, 0.08, 16), (680, 0.12, 22), (706, 0.05, 10), (858, 0.05, 14), (892, 0.025, 6), (1100, 0.05, 10)):
        cam_shake(f0, amp, n)

    # ---------------- light, rain, sea
    flash(s, 1); flash(s, 116, 0.8); flash(s, 650, 1.0); flash(s, 681, 0.8); flash(s, 1100, 0.9)
    look_key(s, 880, "storm"); look_key(s, 935, "gold"); look_key(s, 1062, "gold"); look_key(s, 1136, "storm")
    RAINMIX = [n for n in bpy.data.materials["rainM"].node_tree.nodes if n.type == "MIX_SHADER"][0].inputs[0]
    for f, v in ((-40, 0.26), (880, 0.26), (935, 0.0), (1070, 0.0), (1130, 0.26)):
        key(RAINMIX, "default_value", G(s, f), v)
    for f, sc_, ch_ in ((-40, 2.7, 1.8), (780, 2.7, 1.8), (900, 0.28, 0.45), (1070, 0.28, 0.45), (1140, 2.7, 1.8)):
        waves(s, f, sc_, ch_)
    for f, r in ((-40, 0.0), (492, 0.0), (506, 0.9), (560, 3.4), (740, 13.0), (900, 14.0), (1070, 14.0), (1140, 0.0)):
        slick(s, f, r)

    # ---------------- the monster wave
    MSPRAY = mat_emit_img("crestSprayM", "fx/spray.png", strength=1.3)
    RNDW = random.Random(11)
    for e in (WAVE_L,):
        for k, x in enumerate(CREST[e.name]):
            q = no_shadow(quad(f"{e.name}_spray{k}", (x, -2.4, 7.0), 1.0, 1.0, MSPRAY)); face_cam(q); q.parent = e
            q.location = (x + RNDW.uniform(-0.8, 0.8), -2.6 + RNDW.uniform(-0.5, 0.5), 7.0 + RNDW.uniform(-0.3, 0.6)); sz = RNDW.uniform(1.6, 2.6); q.scale = (sz, sz, sz)
    key(WAVE_L, "location", G(s, 600), 75.0, 1); key(WAVE_L, "location", G(s, 680), 28.0, 1); key(WAVE_L, "location", G(s, 805), -45.0, 1)
    key(WAVE_R, "location", G(s, 600), 85.0, 1); key(WAVE_R, "location", G(s, 850), 4.0, 1); key(WAVE_R, "location", G(s, 995), -45.0, 1)
    for e in WAVES:
        for ch_ in e.children: vis(ch_, G(s, 600), G(s, 1000))
        set_interp(e, "location", "LINEAR")
    for f, v in ((600, 0.05), (650, 1.0), (750, 1.0), (840, 0.3)):
        key(WAVE_L, "scale", G(s, f), Vector((1, 1, v)))
    for f, v in ((600, 0.03), (660, 0.2), (800, 0.2), (840, 0.15), (1000, 0.06)):
        key(WAVE_R, "scale", G(s, f), Vector((1, 1, v)))
    # our ship rides up and over it (it rolls underneath)
    for f, z in ((-40, 0.0), (836, 0.0), (858, 0.75), (884, -0.15), (904, 0.0)):
        key(LIFT, "location", G(s, f), z, 2)
    for f, a in ((-40, 0.0), (836, 0.0), (852, -0.06), (874, 0.05), (900, 0.0)):
        key(LIFT, "rotation_euler", G(s, f), a, 0)
    # the rival is smashed: lifted, heeled over, spun around; sails torn away
    for f, z, rx, ry, rz in ((-40, 0, 0, 0, 0), (676, 0, 0, 0, 0), (690, 2.2, -0.35, 0.45, 0.2), (708, 1.0, 0.15, -0.5, 0.6), (728, -0.6, -0.1, 0.35, 1.6), (752, 0.2, 0.05, -0.2, 2.5), (790, 0.0, 0.0, 0.1, 2.9), (1150, 0.0, 0.0, 0.0, 2.95)):
        key(RPAR, "location", G(s, f), RS0.z + z, 2); key(RPAR, "rotation_euler", G(s, f), Vector((rx, ry, rz)))
    for k, e in enumerate(SAILS):
        p0 = e.location.copy()
        key(e, "location", G(s, 704 + k * 3), p0); key(e, "rotation_euler", G(s, 704 + k * 3), Vector((0, 0, 0))); key(e, "scale", G(s, 704 + k * 3), Vector((1, 1, 1)))
        key(e, "location", G(s, 738 + k * 3), p0 + Vector((4 + k * 2, -9 - k * 3, 6 + k))); key(e, "rotation_euler", G(s, 738 + k * 3), Vector((1.6, 0.8 * (k + 1), 2.2)))
        key(e, "scale", G(s, 738 + k * 3), Vector((0.5, 0.5, 0.5)))
        for o_ in e.children: vis(o_, G(s, -45), G(s, 741 + k * 3))
    for i in range(5):
        fx("spray", s, 680 + i * 4, 712 + i * 4, (RS0.x + (i - 2) * 2.0, RS0.y - 1 + i, 1.0 + i * 0.6), 1.5 + i * 0.25, rise=(0, -2, 3.0), grow=1.4, strength=0.75)
    # oars row until the wave hits
    for pv, sx, k in OARS:
        f = -40; j = 0
        while f < 680:
            key(pv, "rotation_euler", G(s, f), (0.38 if j % 2 == 0 else -0.32) * sx, 2); key(pv, "rotation_euler", G(s, f), (0.04 if j % 2 == 0 else -0.16) * sx, 1); f += 15; j += 1
        key(pv, "rotation_euler", G(s, 690), 0.9 * sx, 2)

    # ---------------- the oil stream (two pours: the opening flash-forward, then "Oil.")
    WATER = Vector((4.35, 1.6, -1.72))
    CAP0 = (3.12, 1.4, 0.0); SAIL0 = (1.75, 3.5, 0.0)
    CAPPOSE = [(-45, "pour")]
    def cap_pose(f, name, squash=True):
        cap.pose(s, f, name, squash); CAPPOSE.append((f, name))
    SPOUT = {"pour": (734.3, 814.3), "pour2": (723.1, 833.6)}
    def spout_at(f):
        nm = [n for g, n in sorted(CAPPOSE) if g <= f][-1]; px, py = SPOUT.get(nm, SPOUT["pour"])
        c, t, _, _l = path(f); d = Vector(CAP0) - Vector(c); d.z = 0; d.normalize()
        right = Vector((d.y, -d.x, 0))
        return Vector(CAP0) + right * ((px - 370) * S) + Vector((0, 0, (1563 - py) * S)) - d * 0.04
    # the pour performance: glug (pour / pour2) while the oil runs; grab, lift, tip before "Oil."
    for i, f in enumerate(range(1, 200, 6)): cap_pose(f, "pour" if i % 2 == 0 else "pour2", False)
    cap_pose(202, "hip")
    cap_pose(434, "jugH"); cap_pose(448, "jugL"); cap_pose(462, "jugT"); cap_pose(476, "pour")
    for i, f in enumerate(range(482, 1000, 6)): cap_pose(f, "pour2" if i % 2 == 0 else "pour", False)
    cap_pose(1002, "hip"); cap_pose(1112, "jugL"); cap_pose(1122, "jugT"); cap_pose(1134, "pour")
    stream_set(s, -40, spout_at(0), spout_at(0) + Vector((0.05, 0, -0.05)), grow=0.0)
    stream_set(s, 4, spout_at(4), WATER, grow=0.05)
    for f in range(7, 201, 3): stream_set(s, f, spout_at(f), WATER, grow=1.0)
    stream_set(s, 476, spout_at(476), WATER, grow=0.0); stream_set(s, 480, spout_at(480), WATER, grow=0.08)
    for f in range(483, 1001, 3): stream_set(s, f, spout_at(f), WATER, grow=1.0)
    stream_set(s, 1134, spout_at(1134), WATER, grow=0.0); stream_set(s, 1146, spout_at(1146), WATER, grow=0.04)
    vis(STREAM, G(s, -45), G(s, 201)); vis(STREAM, G(s, 474), G(s, 1001)); vis(STREAM, G(s, 1133), G(s, 1200))
    fx("spray", s, 0, 22, (4.1, 3.2, 0.6), 1.7, rise=(0.4, 0, 1.4), grow=1.7, strength=1.0)
    fx("spray", s, 2, 26, (4.0, -0.4, 0.5), 1.4, rise=(0.2, 0, 1.2), grow=1.5, strength=1.0)
    for f in (14, 30, 500, 516, 532):
        fx("splash", s, f, f + 16, (WATER.x, WATER.y, WATER.z + 0.22), 0.85, rise=(0, 0, 0.1), grow=1.25)
    fx("ring", s, 975, 1020, (WATER.x, WATER.y - 0.3, WATER.z + 0.3), 2.5, rise=(0, 0, 0), grow=4.0, strength=1.2)
    fx("lines", s, 990, 1010, (5.0, 1.4, -0.9), 1.2, rise=(0.6, 0, 0.1))

    # ---------------- performances
    cap.place(s, CAP0, 1, "pour", "smug")
    for g_, n_ in CAPPOSE[1:]: pass
    cap.blink(s, 40, "smug"); cap.face(s, 62, "sus"); cap.face(s, 78, "smug"); cap.lean(s, 0, 0); cap.lean(s, 12, -4); cap.lean(s, 40, -2)
    cap.face(s, 202, "deadpan", False)
    cap.face(s, 432, "sus"); cap.face(s, 462, "smug"); cap.lean(s, 446, 0); cap.lean(s, 452, 3); cap.lean(s, 470, -4); cap.lean(s, 490, -3); cap.lean(s, 506, -1)
    cap.blink(s, 600, "smug"); cap.face(s, 836, "shock"); cap.face(s, 878, "smug")
    cap.blink(s, 892, "smug"); cap.lean(s, 888, -2); cap.lean(s, 894, 5); cap.lean(s, 910, 0)
    cap.face(s, 1002, "happy"); cap.blink(s, 1044, "happy")
    cap.face(s, 1120, "smug"); cap.lean(s, 1128, -4); cap.lean(s, 1145, -4)
    sail.place(s, SAIL0, 1, "up", "panic")
    sail.face(s, 836, "shock"); sail.pose(s, 836, "cheek")
    sail.face(s, 1040, "happy"); sail.pose(s, 1040, "up"); sail.hop(s, 1040, 0.22, 8); sail.hop(s, 1052, 0.18, 8)
    sail.face(s, 1100, "panic"); sail.pose(s, 1100, "up")
    fx("lines", s, 1040, 1054, (2.35, 3.4, 2.8), 0.9, rise=(0.1, 0, 0.15))
    RIV0, RA0, RB0 = (0.8, -1.0, 0.56), (-1.3, 0.6, 0.56), (1.3, 2.2, 0.56)
    riv.place(s, RIV0, 1, "point", "smug")
    riv.pose(s, 312, "point"); riv.blink(s, 360, "smug"); riv.lean(s, 330, 6); riv.lean(s, 345, 0)
    riv.pose(s, 520, "cheek"); riv.talk(s, 518, 546, "happy", "shock", 3); riv.talk(s, 548, 600, "shock", "smug", 4); riv.face(s, 600, "smug"); riv.hop(s, 524, 0.2, 6); riv.hop(s, 534, 0.2, 6); riv.hop(s, 544, 0.15, 6)
    riv.pose(s, 578, "point"); riv.lean(s, 578, 8); riv.lean(s, 596, 0)
    riv.face(s, 652, "shock"); riv.pose(s, 652, "cheek"); riv.face(s, 680, "panic"); riv.pose(s, 680, "up")
    for ch, p0, fac in ((rowA, (-1.6, -0.2, 0.56), -1), (rowB, (1.6, 2.0, 0.56), 1), (rowC, (-1.6, 2.4, 0.56), -1), (rowD, (1.6, 3.6, 0.56), 1)):
        ch.place(s, p0, fac, "rowF", "deadpan")
        for i, f in enumerate(range(-40, 680, 15)):
            ch.pose(s, f, "rowF" if i % 2 == 0 else "rowP", False); ch.lean(s, f, 9 if i % 2 == 0 else -7)
        ch.face(s, 340, "sus"); ch.face(s, 400, "deadpan"); ch.face(s, 652, "shock"); ch.face(s, 680, "panic"); ch.pose(s, 680, "up"); ch.lean(s, 682, 0)

    # ---------------- the rival is SMASHED, not just spun: mast snaps and falls, hull caves in, planks, barrels and crates fly
    from mathutils import Matrix
    MP = P("r_mastPV"); MP.parent = RSHIP; MP.location = (0, 1.0, 4.2); MP.rotation_mode = "XYZ"
    for v in bpy.data.objects["r_mast"].data.vertices:
        if v.co.z < 2.0: v.co.z = 4.2
    R_(smooth(cyl("r_stump", 0, 1.0, 0.5, 4.25, 0.235, M_WOODD, verts=18)))
    for k in range(6):
        a = k / 6 * 6.283; sp_ = R_(rbox(f"r_splint{k}", -0.05, 0.05, -0.03, 0.03, 0, 0.45 + 0.2 * (k % 2), M_WOOD, r=0.01))
        sp_.location = (0.17 * math.cos(a), 1.0 + 0.17 * math.sin(a), 4.1); sp_.rotation_euler = (0.3 * math.sin(a), 0.3 * math.cos(a), 0)
        vis(sp_, G(s, 712), G(s, 1200))
    UPPER = [o for o in bpy.data.objects if o.parent == RSHIP and (o.name in ("r_mast", "r_nest", "r_flag", "r_pennant") or o.name.startswith(("r_yard6", "r_yard11", "r_yblk", "r_band5", "r_band9")))]
    for o in UPPER:
        o.parent = MP; o.matrix_parent_inverse = Matrix.Translation((0, -1.0, -4.2))
    for o in [o for o in bpy.data.objects if o.parent == RSHIP and o.name.startswith(("r_shroud", "r_rat", "r_stay", "r_brace", "r_jib"))]:
        if o.name.startswith(("r_shroud1", "r_rat1", "r_brace1", "r_brace21", "r_stay")):
            vis(o, G(s, -45), G(s, 298)); vis(o, G(s, 604), G(s, 712))
        else:
            vis(o, G(s, -45), G(s, 712))
    for f, ry, rx in ((-40, 0, 0), (710, 0, 0), (716, 0.12, 0.05), (724, 0.55, 0.12), (732, 1.25, 0.2), (737, 1.42, 0.22), (741, 1.33, 0.2), (1200, 1.36, 0.2)):
        key(MP, "rotation_euler", G(s, f), Vector((rx, ry, 0)))
    # caved-in hull on both sides: dark breaches with splintered planks
    for sx in (-1, 1):
        for k, (y, z) in enumerate(((0.4, -0.3), (2.6, -0.6), (-2.0, 0.0))):
            h_ = R_(rbox(f"r_breach{sx}{k}", -0.08, 0.08, -0.7, 0.7, -0.45, 0.45, M_DARK, r=0.12)); h_.location = (sx * (hw_at(y) - 0.02), y, z)
            vis(h_, G(s, 690), G(s, 1200))
            for j in range(5):
                sp_ = R_(rbox(f"r_bsp{sx}{k}{j}", -0.03, 0.03, -0.05, 0.05, 0, 0.6 + 0.15 * (j % 3), M_RHULL if j % 2 else M_RWOOD, r=0.01))
                sp_.location = (sx * (hw_at(y) + 0.05), y - 0.6 + j * 0.3, z - 0.4 + 0.2 * (j % 2)); sp_.rotation_euler = (0.5 * (j - 2), sx * 0.7, 0)
                vis(sp_, G(s, 690), G(s, 1200))
    for o in [o for o in bpy.data.objects if o.parent == RSHIP and o.name.startswith(("rb", "rc1", "rc2"))]:
        for c_ in [o] + list(o.children): vis(c_, G(s, -45), G(s, 686))
    for o in [o for o in bpy.data.objects if o.parent == RSHIP and o.name.startswith("r_post")]:
        if -1.0 < (sum((o.matrix_basis @ v.co).y for v in o.data.vertices) / max(1, len(o.data.vertices))) < 3.5: vis(o, G(s, -45), G(s, 688))
    # flying wreckage: ballistic, tumbling, gone when it hits the water
    RD = random.Random(77); M_DEB = [M_RHULL, M_RWOOD, M_RDECK, M_WOOD]
    for k in range(34):
        kind = k % 6
        if kind == 4: o = barrel(f"deb{k}", 0, 0, 0.8)
        elif kind == 5: o = crate(f"deb{k}", 0, 0, 0.7, 0, 0)
        else: o = rbox(f"deb{k}", -0.08, 0.08, -RD.uniform(0.6, 1.4), RD.uniform(0.6, 1.4), -0.06, 0.06, M_DEB[k % 4], r=0.01)
        f0 = 684 + RD.randint(0, 10); p0 = Vector((RS0.x + RD.uniform(-2.5, 2.5), RS0.y + RD.uniform(-5, 7), 2.4 + RD.uniform(0, 1.5)))
        v = Vector((RD.uniform(-0.35, 0.45), RD.uniform(-0.25, 0.25), RD.uniform(0.25, 0.55))); spin = Vector((RD.uniform(-0.5, 0.5), RD.uniform(-0.5, 0.5), RD.uniform(-0.4, 0.4)))
        p = p0.copy(); f = f0; rr = Vector((0, 0, 0))
        key(o, "location", G(s, f0 - 1), p0); key(o, "rotation_euler", G(s, f0 - 1), rr)
        while p.z > -1.8 and f < f0 + 90:
            key(o, "location", G(s, f), p); key(o, "rotation_euler", G(s, f), rr)
            p = p + v * 2; v.z -= 0.035 * 2; rr = rr + spin * 2; f += 2
        for c_ in [o] + list(o.children): vis(c_, G(s, f0), G(s, f))
        if f < f0 + 90: fx("splash", s, f, f + 14, (p.x, p.y, -1.5), 0.8, rise=(0, 0, 0.1), grow=1.3)
    # the broken ship settles low and listing after the spin
    for f, z, rx, ry, rz in ((800, -0.5, 0.04, 0.22, 2.9), (1150, -0.65, 0.05, 0.26, 2.95)):
        key(RPAR, "location", G(s, f), RS0.z + z, 2); key(RPAR, "rotation_euler", G(s, f), Vector((rx, ry, rz)))

    # blades biting the water on each stroke (seen from the waterline camera)
    for j, f in enumerate(range(-40 + 15, 680, 30)):
        if 330 <= f <= 440:
            for k_, y in enumerate((-1.6, 2.0, 5.6)):
                fx("splash", s, f + 2, f + 16, (RS0.x + 8.9, RS0.y + y, -1.55), 0.7, rise=(0, 0, 0.08), grow=1.3)

    # oil arcs up and over the rail, then drops straight into the sea beside the hull (never through the boat)
    def stream_set(s, f, p0, p3, grow=None):
        p0, p3 = Vector(p0), Vector(p3)
        h0 = p0 + Vector((max(0.5, 4.1 - p0.x), 0.0, 0.12)); h1 = p3 + Vector((0, 0, 1.6))
        for bp, co, hl, hr in ((SP_[0], p0, p0 - (h0 - p0), h0), (SP_[1], p3, h1, p3 + (p3 - h1))):
            bp.co = co; bp.handle_left = hl; bp.handle_right = hr
            for a in ("co", "handle_left", "handle_right"): bp.keyframe_insert(a, frame=G(s, f))
        if grow is not None:
            SC.bevel_factor_end = grow; SC.keyframe_insert("bevel_factor_end", frame=G(s, f))
    for f in range(7, 201, 3): stream_set(s, f, spout_at(f), WATER, grow=1.0)
    stream_set(s, 4, spout_at(4), WATER, grow=0.05)
    stream_set(s, 476, spout_at(476), WATER, grow=0.0); stream_set(s, 480, spout_at(480), WATER, grow=0.08)
    for f in range(483, 1001, 3): stream_set(s, f, spout_at(f), WATER, grow=1.0)
    stream_set(s, 1134, spout_at(1134), WATER, grow=0.0); stream_set(s, 1146, spout_at(1146), WATER, grow=0.04)
    # no flicker: bigger shadow pool, and the many small harbour/town lamps light without casting shadows
    tryset(sc.eevee, "shadow_pool_size", "1024")
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT" and o.parent is None and o.location.y > 45:
            o.data.use_shadow = False

    SC.bevel_depth = 0.032

except Exception:
    log(traceback.format_exc()); raise

# ================================================================ finalize animation
for ch in CHARS:
    ch.finalize()
for idb in (rig, tgt, cam):
    for fc in fcurves_of(idb):
        if idb is cam and fc.data_path == "location":
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            continue
        for kp in fc.keyframe_points:
            g = int(round(kp.co[0]))
            if g in CAM_MODES:
                kp.interpolation = CAM_MODES[g]
                if CAM_MODES[g] == "SINE":
                    kp.easing = "EASE_IN_OUT"
            else:
                kp.interpolation = "LINEAR"
for i in range(3):
    add_noise(rig, "location", i, 0.05, 50); add_noise(tgt, "location", i, 0.035, 42)
add_noise(cam, "rotation_euler", 2, 0.02, 45)
for lt in LAMPS:
    add_noise(lt, "energy", 0, 22, 2.5)
vis_finalize()

# ================================================================ output
if MODE == "stills" or ARG == "":
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, f"oilfull_{TAG}.blend"))
log("built")
try:
    if MODE == "stills":
        sc.render.resolution_percentage = 45
        tryset(sc.render.image_settings, "media_type", "IMAGE")
        sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
        for item in ARG.split(","):
            s, f = (int(x) for x in item.split(":"))
            sc.frame_set(G(s, f))
            sc.render.filepath = os.path.join(OUT, f"still_{TAG}_s{s:02d}_f{f:03d}.jpg")
            bpy.ops.render.render(write_still=True); log("still", s, f)
    else:
        tryset(sc.render.image_settings, "media_type", "VIDEO")
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"; sc.render.ffmpeg.ffmpeg_preset = "GOOD"
        for chunk in ARG.split(","):
            a, b = (int(x) for x in chunk.split("-"))
            sc.frame_start, sc.frame_end = G(1, a), G(1, b)
            sc.render.filepath = os.path.join(OUT, f"ch{a:04d}_{TAG}_")
            bpy.ops.render.render(animation=True); log("chunk done", a, b)
            open(os.path.join(OUT, f"ch{a:04d}_{TAG}.done"), "w").write("ok")
except Exception:
    log(traceback.format_exc())
open(os.path.join(OUT, f"{MODE}_{TAG}_{ARG.replace(':','-').replace(',','_')[:40]}.done"), "w").write("ok")
LOG.close()
