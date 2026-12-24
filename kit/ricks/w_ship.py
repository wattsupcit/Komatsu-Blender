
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
    a = nt.nodes.new("ShaderNodeMapRange"); a.inputs[1].default_value = 0.0; a.inputs[2].default_value = 0.6; a.inputs[3].default_value = 0.0; a.inputs[4].default_value = 0.3
    nt.links.new(edge.outputs[0], a.inputs[0])
    # oily sheen: bands of gold / amber / green-violet interference
    bands = nt.nodes.new("ShaderNodeTexNoise"); bands.inputs["Scale"].default_value = 0.35; bands.inputs["Detail"].default_value = 3.0
    nt.links.new(geo.outputs["Position"], bands.inputs["Vector"])
    br = nt.nodes.new("ShaderNodeValToRGB"); el = br.color_ramp.elements
    el[0].position = 0.3; el[0].color = (*srgb("#E8A838"), 1); el[1].position = 0.75; el[1].color = (*srgb("#FFE27A"), 1); e = el.new(0.55); e.color = (*srgb("#F6C860"), 1)
    nt.links.new(bands.outputs[0], br.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.02; bsdf.inputs["Metallic"].default_value = 0.92
    nt.links.new(br.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(br.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.15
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
