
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

# ================================================================ ground, hills, mountain
gp = box("ground", -120, 120, -60, 150, -0.4, 0.0, M_GRASSG)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0)
for v in bm.verts:
    a = math.atan2(v.co.y, v.co.x); r = 1.0 + 0.12 * math.sin(3 * a) + 0.07 * math.sin(7 * a + 1)
    v.co.x *= 15.5 * r; v.co.y = v.co.y * 11.5 * r + 4.5; v.co.z = 0.012
yard = mesh_obj("yard", bm); yard.data.materials.append(M_DIRT)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=1.0)
for v in bm.verts:
    v.co.x = v.co.x * 2.4 + 0.5 * math.sin(v.co.y * 2); v.co.y = v.co.y * 22 - 22; v.co.z = 0.02
pathm = mesh_obj("path", bm); pathm.data.materials.append(M_PATH)
def in_yard(x, y, pad=0.0):
    return (x / (15.5 + pad)) ** 2 + ((y - 4.5) / (11.5 + pad)) ** 2 < 1.0 or (abs(x) < 2.6 and y < 0)
def blades(name, n, x0, x1, y0, y1, h0, h1, mat, keep=None):
    bm = bmesh.new()
    for i in range(n):
        x, y = RND.uniform(x0, x1), RND.uniform(y0, y1)
        if keep and not keep(x, y): continue
        h = RND.uniform(h0, h1); a = RND.uniform(0, 6.28); w = h * 0.09; lx, ly = RND.uniform(-0.3, 0.3) * h, RND.uniform(-0.3, 0.3) * h
        c, s_ = math.cos(a) * w, math.sin(a) * w
        bm.faces.new([bm.verts.new((x - c, y - s_, 0)), bm.verts.new((x + c, y + s_, 0)), bm.verts.new((x + lx, y + ly, h))])
    o = no_shadow(mesh_obj(name, bm)); o.data.materials.append(mat); return o
m_blade = mat_gradient_emit("bladeM", srgb("#C9D86A"), srgb("#3E7A30"), strength=0.75)
def _blade_mat():
    m, nt, out = new_mat("blade")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[2].default_value = 0.45; nt.links.new(sep.outputs["Z"], mr.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*srgb("#2E6A2C"), 1); ramp.color_ramp.elements[1].color = (*srgb("#D4DC72"), 1)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.inputs["Roughness"].default_value = 0.9
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"]); nt.links.new(ramp.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 0.18
    nt.links.new(bsdf.outputs[0], out.inputs[0]); m.use_backface_culling = False
    return m
M_BLADE = _blade_mat()
blades("grass_near", 26000, -26, 26, -14, 24, 0.14, 0.42, M_BLADE, keep=lambda x, y: not in_yard(x, y, -0.3))
blades("grass_edge", 5000, -17, 17, -8, 17, 0.08, 0.22, M_BLADE, keep=lambda x, y: in_yard(x, y) and not in_yard(x, y, -1.6) and not (abs(x) < 2.0 and y < 0))
blades("grass_far", 30000, -70, 70, 22, 90, 0.3, 0.9, M_BLADE)
def hill(name, x, y, rx, ry, h, mat):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=16, radius=1.0)
    for v in bm.verts:
        v.co.x = x + v.co.x * rx; v.co.y = y + v.co.y * ry; v.co.z = v.co.z * h - 0.05 * h
    o = no_shadow(mesh_obj(name, bm)); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
hill("hillA", -40, 62, 34, 18, 9, M_HILL); hill("hillB", 30, 70, 44, 20, 12, M_HILL); hill("hillC", -8, 95, 60, 20, 16, M_HILLF)
hill("hillD", 72, 100, 40, 22, 20, M_HILLF); hill("hillE", -80, 105, 44, 22, 22, M_HILLF)
hill("hillL", -62, 12, 22, 30, 7, M_HILL); hill("hillR", 62, 14, 22, 32, 8, M_HILL); hill("hillBack", 0, -75, 90, 22, 14, M_HILL)
fuji = cyl("fuji", 26, 150, 0, 46, 62, M_HILLF, verts=48, r_top=7); no_shadow(fuji)
for p in fuji.data.polygons: p.use_smooth = True
cap = cyl("fujicap", 26, 150, 31, 46.4, 25.5, M_SNOW, verts=48, r_top=7.2); no_shadow(cap)
for p in cap.data.polygons: p.use_smooth = True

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
def roof(name, hw0, hw1, h, mat, lift=0.22, cuts=8):
    """square flared roof, eave corners curl up; centred on origin, base at z=0"""
    bm = bmesh.new()
    n = cuts * 4
    ring0, ring1, ringm = [], [], []
    for i in range(n):
        t = i / n * 4; side = int(t); u = (t - side) * 2 - 1
        cx, cy = [(u, -1), (1, u), (-u, 1), (-1, -u)][side]
        curl = lift * (abs(u) ** 2.2)
        ring0.append(bm.verts.new((cx * hw0, cy * hw0, curl)))
        hm = (hw0 * 0.55 + hw1 * 0.45)
        ringm.append(bm.verts.new((cx * hm, cy * hm, h * 0.3 + curl * 0.25)))
        ring1.append(bm.verts.new((cx * hw1, cy * hw1, h)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([ring0[i], ring0[j], ringm[j], ringm[i]]); bm.faces.new([ringm[i], ringm[j], ring1[j], ring1[i]])
    bm.faces.new(ring1); bm.faces.new(list(reversed(ring0)))
    o = smooth(mesh_obj(name, bm)); o.data.materials.append(mat)
    md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = 0.07
    return o

# ================================================================ the loose pagoda (each floor on its own empty so it can slide)
PG = Vector((-4.2, 7.0, 0.0)); NF = 5; FH = 1.55
PW = [3.5 - 0.42 * i for i in range(NF)]
rbox("pg_base1", PG.x - 3.0, PG.x + 3.0, PG.y - 3.0, PG.y + 3.0, 0, 0.3, M_STONE, r=0.05)
rbox("pg_base2", PG.x - 2.5, PG.x + 2.5, PG.y - 2.5, PG.y + 2.5, 0.3, 0.55, M_STONED, r=0.05)
for i in range(3):
    rbox(f"pg_step{i}", PG.x - 0.9, PG.x + 0.9, PG.y - 3.0 - 0.3 * (3 - i), PG.y - 2.4, 0, 0.14 * (i + 1), M_STONE, r=0.03)
PF = []
def pagoda_floor(i):
    w = PW[i]; hw = w / 2
    e = P(f"pf{i}", (PG.x, PG.y, 0.55 + i * FH))
    def b(n, x0, x1, y0, y1, z0, z1, m, r=0.02):
        return par(rbox(f"pf{i}_{n}", x0, x1, y0, y1, z0, z1, m, r=r), e)
    if i == 0:
        b("wallL", -hw + 0.12, -hw + 0.2, -hw + 0.12, hw - 0.12, 0.0, 1.0, M_PLAST, 0.01); b("wallR", hw - 0.2, hw - 0.12, -hw + 0.12, hw - 0.12, 0.0, 1.0, M_PLAST, 0.01)
        b("wallB", -hw + 0.12, hw - 0.12, hw - 0.2, hw - 0.12, 0.0, 1.0, M_WOODD, 0.01)
        b("wallFL", -hw + 0.12, -0.5, -hw + 0.12, -hw + 0.2, 0.0, 1.0, M_PLAST, 0.01); b("wallFR", 0.5, hw - 0.12, -hw + 0.12, -hw + 0.2, 0.0, 1.0, M_PLAST, 0.01)
        b("floorIn", -hw + 0.12, hw - 0.12, -hw + 0.12, hw - 0.12, -0.02, 0.02, M_WOODD, 0.005); b("ceilIn", -hw + 0.12, hw - 0.12, -hw + 0.12, hw - 0.12, 0.98, 1.0, M_WOODD, 0.005)
        for dx in (-0.5, 0.5):
            b(f"jamb{dx}", dx - 0.05, dx + 0.05, -hw + 0.06, -hw + 0.2, 0.0, 0.98, M_WOODR, 0.01)
    else:
        b("core", -hw + 0.12, hw - 0.12, -hw + 0.12, hw - 0.12, 0.0, 1.0, M_PLAST, 0.01)
    b("deck", -hw - 0.42, hw + 0.42, -hw - 0.42, hw + 0.42, -0.07, 0.03, M_WOODP)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        b(f"post{k}", sx * hw - 0.09, sx * hw + 0.09, sy * hw - 0.09, sy * hw + 0.09, 0.0, 1.06, M_WOODR)
        b(f"rpost{k}", sx * (hw + 0.38) - 0.04, sx * (hw + 0.38) + 0.04, sy * (hw + 0.38) - 0.04, sy * (hw + 0.38) + 0.04, 0.0, 0.42, M_WOODR, 0.01)
    for k, sy in enumerate((-1, 1)):
        b(f"beamx{k}", -hw - 0.2, hw + 0.2, sy * hw - 0.07, sy * hw + 0.07, 0.92, 1.08, M_WOODR)
        b(f"beamy{k}", sy * hw - 0.07, sy * hw + 0.07, -hw - 0.2, hw + 0.2, 0.92, 1.08, M_WOODR)
        b(f"sill{k}", -hw, hw, sy * hw - 0.05, sy * hw + 0.05, 0.0, 0.1, M_WOODR)
        b(f"railx{k}", -hw - 0.42, hw + 0.42, sy * (hw + 0.38) - 0.03, sy * (hw + 0.38) + 0.03, 0.34, 0.4, M_WOODR, 0.01)
        b(f"raily{k}", sy * (hw + 0.38) - 0.03, sy * (hw + 0.38) + 0.03, -hw - 0.42, hw + 0.42, 0.34, 0.4, M_WOODR, 0.01)
        b(f"railx2{k}", -hw - 0.42, hw + 0.42, sy * (hw + 0.38) - 0.02, sy * (hw + 0.38) + 0.02, 0.16, 0.2, M_WOODR, 0.01)
        b(f"raily2{k}", sy * (hw + 0.38) - 0.02, sy * (hw + 0.38) + 0.02, -hw - 0.42, hw + 0.42, 0.16, 0.2, M_WOODR, 0.01)
    # lattice windows / door on the camera-facing sides
    for side in (0, 1):
        for k in (-1, 1):
            cx = k * hw * 0.48
            if side == 0:
                b(f"win{side}{k}", cx - 0.3, cx + 0.3, -hw + 0.1, -hw + 0.14, 0.3, 0.82, M_PAPERW if (i + k) % 3 else M_DARK, 0.005)
                for q in range(4):
                    b(f"lat{side}{k}{q}", cx - 0.3 + 0.15 * q + 0.07, cx - 0.3 + 0.15 * q + 0.09, -hw + 0.08, -hw + 0.12, 0.3, 0.82, M_WOODD, 0.003)
                b(f"latH{side}{k}", cx - 0.32, cx + 0.32, -hw + 0.08, -hw + 0.12, 0.54, 0.57, M_WOODD, 0.003)
            else:
                b(f"win{side}{k}", hw - 0.14, hw - 0.1, cx - 0.3, cx + 0.3, 0.3, 0.82, M_PAPERW if (i + k) % 2 else M_DARK, 0.005)
                b(f"winL{side}{k}", -hw + 0.1, -hw + 0.14, cx - 0.3, cx + 0.3, 0.3, 0.82, M_PAPERW, 0.005)
    # bracket blocks under the eaves
    for k in range(-3, 4):
        for sy in (-1, 1):
            b(f"brk{k}{sy}", k * hw / 3.2 - 0.06, k * hw / 3.2 + 0.06, sy * (hw + 0.16) - 0.09, sy * (hw + 0.16) + 0.09, 1.02, 1.16, M_WOODP, 0.01)
            b(f"brkY{k}{sy}", sy * (hw + 0.16) - 0.09, sy * (hw + 0.16) + 0.09, k * hw / 3.2 - 0.06, k * hw / 3.2 + 0.06, 1.02, 1.16, M_WOODP, 0.01)
    nxt = (PW[i + 1] / 2 + 0.3) if i + 1 < NF else 0.12
    r = roof(f"pf{i}_roof", hw + 1.0, nxt, 0.5 if i + 1 < NF else 1.2, M_TILE, lift=0.26); par(r, e); r.location = (0, 0, 1.12)
    ru = par(rbox(f"pf{i}_under", -hw - 0.8, hw + 0.8, -hw - 0.8, hw + 0.8, 1.08, 1.15, M_WOODR, r=0.02), e)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        c = par(beam(f"pf{i}_chain{k}", (sx * (hw + 0.95), sy * (hw + 0.95), 1.28), (sx * (hw + 0.95), sy * (hw + 0.95), 1.02), 0.012, M_IRON, 6), e)
        bl = par(smooth(cyl(f"pf{i}_bell{k}", sx * (hw + 0.95), sy * (hw + 0.95), 0.9, 1.04, 0.05, M_GOLD, verts=12, r_top=0.02)), e)
    return e
for i in range(NF):
    PF.append(pagoda_floor(i))
SPIRE = P("spire", (PG.x, PG.y, 0.55 + NF * FH + 0.75))
par(smooth(cyl("spire_rod", 0, 0, 0, 1.9, 0.045, M_GOLD, verts=12)), SPIRE)
for k in range(6):
    par(smooth(cyl(f"spire_ring{k}", 0, 0, 0.35 + k * 0.2, 0.41 + k * 0.2, 0.2 - k * 0.022, M_GOLD, verts=20)), SPIRE)
tip = par(ball("spire_tip", 0.09, M_GOLD), SPIRE); tip.location = (0, 0, 1.95)
# the loose centre pillar (shinbashira), seen through the open door and in the cutaway
PILLAR = P("pillar", (PG.x, PG.y, 0.55 + NF * FH + 0.6))
par(smooth(cyl("pillar_log", 0, 0, -(NF * FH + 0.42), 0, 0.17, M_WOODP, verts=16)), PILLAR)
for k_ in range(3):
    par(smooth(cyl(f"pillar_band{k_}", 0, 0, -(NF * FH + 0.3) + k_ * 0.28, -(NF * FH + 0.24) + k_ * 0.28, 0.185, M_GOLD, verts=16)), PILLAR)
_ld = bpy.data.lights.new("inside_L", "POINT"); _ld.color = srgb("#FFB868"); _ld.energy = 55; _ld.shadow_soft_size = 0.2; _ld.use_shadow = False
_lo = link(bpy.data.objects.new("inside_L", _ld)); _lo.location = (PG.x + 0.9, PG.y - 0.9, 1.25)

# bamboo scaffold on the pagoda's left
SC0 = Vector((PG.x - 4.0, PG.y - 1.0, 0))
for ix in range(3):
    for iy in range(2):
        beam(f"scf_v{ix}{iy}", (SC0.x + ix * 0.05 - iy * 0.9, SC0.y + ix * 1.5, 0), (SC0.x - iy * 0.9, SC0.y + ix * 1.5, 6.4), 0.05, M_BAMBOO)
for lv in range(1, 5):
    for iy in range(2):
        beam(f"scf_h{lv}{iy}", (SC0.x - iy * 0.9, SC0.y - 0.3, lv * 1.5), (SC0.x - iy * 0.9, SC0.y + 3.3, lv * 1.5), 0.04, M_BAMBOO)
    for ix in range(3):
        beam(f"scf_c{lv}{ix}", (SC0.x + 0.15, SC0.y + ix * 1.5, lv * 1.5 + 0.03), (SC0.x - 1.05, SC0.y + ix * 1.5, lv * 1.5 + 0.03), 0.035, M_BAMBOO)
    rbox(f"scf_plank{lv}", SC0.x - 0.95, SC0.x + 0.05, SC0.y - 0.2, SC0.y + 3.2, lv * 1.5 + 0.06, lv * 1.5 + 0.1, M_WOODP, r=0.01)
beam("ladder_a", (SC0.x + 0.6, SC0.y - 0.7, 0), (SC0.x + 0.1, SC0.y - 0.2, 3.1), 0.03, M_BAMBOO); beam("ladder_b", (SC0.x + 0.6, SC0.y - 0.25, 0), (SC0.x + 0.1, SC0.y + 0.25, 3.1), 0.03, M_BAMBOO)
for k in range(9):
    t = (k + 0.5) / 9
    beam(f"ladder_r{k}", (SC0.x + 0.6 - 0.5 * t, SC0.y - 0.7 + 0.5 * t, 3.1 * t), (SC0.x + 0.6 - 0.5 * t, SC0.y - 0.25 + 0.5 * t, 3.1 * t), 0.02, M_BAMBOO, 6)

# ================================================================ the rival's stone tower: real blocks, in two halves so it can split
ST = Vector((6.4, 8.2, 0.0)); SW = 3.0; SCOURSES = 15; BH = 0.52
def stone_half(name, sign):
    bm = bmesh.new()
    for c in range(SCOURSES):
        hw = SW / 2 - c * 0.012; z0 = c * BH; nb = 6
        off = 0.5 if c % 2 else 0.0
        for side in range(4):
            for k in range(-1, nb + 1):
                u0 = -hw + (k + off) * (2 * hw / nb); u1 = u0 + 2 * hw / nb
                u0 = max(u0, -hw); u1 = min(u1, hw)
                if u1 - u0 < 0.05: continue
                d0, d1 = hw - 0.5, hw
                x0, x1, y0, y1 = [(u0, u1, -d1, -d0), (d0, d1, u0, u1), (u0, u1, d0, d1), (-d1, -d0, u0, u1)][side]
                # split along x = jagged line
                jag = 0.18 * math.sin(c * 1.9) + 0.1 * math.sin(c * 4.3)
                cxm = (x0 + x1) / 2
                if (cxm - jag) * sign < 0: continue
                g = 0.012; jx = RND.uniform(-0.012, 0.012)
                r = bmesh.ops.create_cube(bm, size=1.0)
                for v in r["verts"]:
                    v.co.x = (x0 + x1) / 2 + v.co.x * (x1 - x0 - g) + jx; v.co.y = (y0 + y1) / 2 + v.co.y * (y1 - y0 - g) + (jx if side in (0, 2) else 0); v.co.z = z0 + BH / 2 + v.co.z * (BH - g)
    o = mesh_obj(name, bm); o.data.materials.append(M_STONE)
    bv = o.modifiers.new("bevel", "BEVEL"); bv.width = 0.035; bv.segments = 2
    for p in o.data.polygons: p.use_smooth = True
    try: o.modifiers.new("wn", "WEIGHTED_NORMAL")
    except Exception as e: log("wn", e)
    return o
STL = P("stoneL", (ST.x, ST.y, 0)); STR = P("stoneR", (ST.x, ST.y, 0))
par(stone_half("stone_half_L", -1), STL); par(stone_half("stone_half_R", 1), STR)
TOPZ = SCOURSES * BH
for sgn, e in ((-1, STL), (1, STR)):
    for k in range(4):
        x0 = sgn * (0.1 + k * 0.36) if sgn > 0 else sgn * (0.1 + k * 0.36) - 0.26
        if k % 2 == 0:
            par(rbox(f"merlonF{sgn}{k}", x0, x0 + 0.26, -SW / 2 - 0.02, -SW / 2 + 0.42, TOPZ, TOPZ + 0.45, M_STONED, r=0.03), e)
            par(rbox(f"merlonB{sgn}{k}", x0, x0 + 0.26, SW / 2 - 0.42, SW / 2 + 0.02, TOPZ, TOPZ + 0.45, M_STONED, r=0.03), e)
    par(rbox(f"topslab{sgn}", min(0.02 * sgn, sgn * SW / 2), max(0.02 * sgn, sgn * SW / 2), -SW / 2 + 0.3, SW / 2 - 0.3, TOPZ - 0.05, TOPZ + 0.06, M_STONED, r=0.02), e)
    par(rbox(f"sidemer{sgn}", sgn * SW / 2 - (0.42 if sgn > 0 else 0), sgn * SW / 2 + (0.42 if sgn < 0 else 0), -0.2, 0.2, TOPZ, TOPZ + 0.45, M_STONED, r=0.03), e)
par(rbox("st_doorL", -0.5, 0.0, -SW / 2 - 0.03, -SW / 2 + 0.05, 0, 1.7, M_WOODD, r=0.02), STL); par(rbox("st_doorR", 0.0, 0.5, -SW / 2 - 0.03, -SW / 2 + 0.05, 0, 1.7, M_WOODD, r=0.02), STR)
par(rbox("st_winL", -0.9, -0.55, -SW / 2 - 0.02, -SW / 2 + 0.05, 4.2, 5.0, M_DARK, r=0.02), STL); par(rbox("st_winR", 0.55, 0.9, -SW / 2 - 0.02, -SW / 2 + 0.05, 4.2, 5.0, M_DARK, r=0.02), STR)
flagpole = par(beam("st_pole", (0.6, 0, TOPZ), (0.6, 0, TOPZ + 2.2), 0.035, M_WOODD), STR)
flag = par(quad("st_flag", (1.15, 0, TOPZ + 1.8), 1.1, 0.7, mat_flat("flagM", srgb("#8A3AA0"), 0.8, emit=0.2)), STR)
rbox("st_plinth", ST.x - 2.1, ST.x + 2.1, ST.y - 2.1, ST.y + 2.1, 0, 0.16, M_STONED, r=0.04)

# ================================================================ props that fill the yard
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
def banner(nm, x, y, mat, h=3.6):
    beam(nm + "_pole", (x, y, 0), (x, y, h), 0.035, M_BAMBOO)
    beam(nm + "_bar", (x - 0.05, y, h - 0.15), (x + 0.62, y, h - 0.15), 0.02, M_BAMBOO, 6)
    q = quad(nm + "_cloth", (x + 0.31, y - 0.01, h - 1.25), 0.56, 2.1, mat)
    c = quad(nm + "_crest", (x + 0.31, y - 0.02, h - 0.75), 0.36, 0.36, mat_flat(nm + "cm", srgb("#F4E9CF"), 0.8, emit=0.3))
    c2 = quad(nm + "_crest2", (x + 0.31, y - 0.03, h - 0.75), 0.18, 0.18, mat)
    return q
def lumber(nm, x, y, rot=0.0, n=4, L_=3.0):
    e = P(nm, (x, y, 0)); e.rotation_euler = (0, 0, rot); k = 0
    for row in range(3):
        for i in range(n - row):
            lg = par(smooth(cyl(f"{nm}_{k}", 0, 0, -L_ / 2, L_ / 2 + RND.uniform(-0.2, 0.2), 0.15, M_WOOD if (k % 3) else M_WOODP, verts=14)), e)
            lg.rotation_euler = (math.radians(90), 0, 0); lg.location = ((i + row * 0.5 - (n - 1) / 2) * 0.31, 0, 0.15 + row * 0.27); k += 1
    return e
def planks(nm, x, y, rot=0.0, n=5):
    e = P(nm, (x, y, 0)); e.rotation_euler = (0, 0, rot)
    for i in range(n):
        par(rbox(f"{nm}_{i}", -1.3 + RND.uniform(-0.15, 0.15), 1.3, -0.16, 0.16, i * 0.07, i * 0.07 + 0.06, M_WOODP if i % 2 else M_WOOD, r=0.008), e).rotation_euler = (0, 0, RND.uniform(-0.06, 0.06))
    return e
def sawhorse(nm, x, y, rot=0.0):
    e = P(nm, (x, y, 0)); e.rotation_euler = (0, 0, rot)
    par(rbox(nm + "_top", -0.7, 0.7, -0.05, 0.05, 0.62, 0.72, M_WOODP, r=0.012), e)
    for sx in (-0.55, 0.55):
        for sy in (-1, 1):
            par(beam(f"{nm}_l{sx}{sy}", (sx, 0, 0.64), (sx, sy * 0.28, 0), 0.03, M_WOOD, 8), e)
    return e
def blockpile(nm, x, y, n=7, rot=0.0):
    e = P(nm, (x, y, 0)); e.rotation_euler = (0, 0, rot); k = 0
    for row in range(3):
        for i in range(max(1, (n // 2) - row)):
            o = par(rbox(f"{nm}_{k}", -0.33, 0.33, -0.24, 0.24, 0, 0.42, M_STONE if k % 2 else M_STONED, r=0.03), e)
            o.location = ((i - (n // 2 - row - 1) / 2) * 0.72, RND.uniform(-0.05, 0.05), row * 0.43); o.rotation_euler = (0, 0, RND.uniform(-0.12, 0.12)); k += 1
    return e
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
def pine(nm, x, y, h=5.0, lean=0.5):
    e = P(nm, (x, y, 0))
    pts = [Vector((0, 0, 0)), Vector((lean * 0.3, 0, h * 0.35)), Vector((lean * 0.9, 0.1, h * 0.7)), Vector((lean * 0.6, 0, h))]
    for k in range(3):
        par(beam(f"{nm}_t{k}", pts[k], pts[k + 1], 0.2 - k * 0.045, M_BARK), e)
    for k, (px, py, pz, r) in enumerate(((lean * 0.6, 0, h, 1.25), (lean * 1.7, 0.2, h * 0.72, 1.0), (-0.6 + lean * 0.2, -0.2, h * 0.55, 0.95), (lean * 1.2, -0.5, h * 0.42, 0.7), (lean * 0.2, 0.6, h * 0.86, 0.8))):
        pd = par(ball(f"{nm}_pad{k}", r, M_PINE, sub=3), e); pd.location = (px, py, pz); pd.scale = (1.25, 1.1, 0.34)
    return e
def cherry(nm, x, y, h=3.6):
    e = P(nm, (x, y, 0))
    par(beam(nm + "_t0", (0, 0, 0), (0.15, 0, h * 0.45), 0.17, M_BARK), e)
    for k, (dx, dy) in enumerate(((0.9, 0.2), (-0.8, 0.3), (0.2, -0.7), (0.1, 0.8))):
        par(beam(f"{nm}_br{k}", (0.15, 0, h * 0.45), (0.15 + dx, dy, h * 0.78), 0.08, M_BARK, 8), e)
    for k in range(11):
        a = k * 2.4; r = 0.5 + 0.9 * ((k * 7) % 5) / 5
        bl = par(ball(f"{nm}_bl{k}", RND.uniform(0.55, 0.95), M_CHERRY, sub=3), e); bl.location = (0.15 + math.cos(a) * r, math.sin(a) * r, h * 0.82 + RND.uniform(-0.3, 0.55)); bl.scale = (1.1, 1.1, 0.8)
    return e
def stone_lantern(nm, x, y):
    smooth(cyl(nm + "_b", x, y, 0, 0.14, 0.3, M_STONED, verts=6)); smooth(cyl(nm + "_s", x, y, 0.14, 0.85, 0.1, M_STONE, verts=12))
    smooth(cyl(nm + "_p", x, y, 0.85, 0.95, 0.27, M_STONED, verts=6)); rbox(nm + "_box", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.95, 1.27, M_PAPER, r=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(f"{nm}_c{sx}{sy}", x + sx * 0.15 - 0.03, x + sx * 0.15 + 0.03, y + sy * 0.15 - 0.03, y + sy * 0.15 + 0.03, 0.95, 1.27, M_STONE, r=0.01)
    smooth(cyl(nm + "_r", x, y, 1.27, 1.52, 0.4, M_STONED, verts=6, r_top=0.06)); ball(nm + "_t", 0.07, M_STONE).location = (x, y, 1.57)
def fence(nm, x0, y0, x1, y1, n=6):
    for i in range(n + 1):
        t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        beam(f"{nm}_p{i}", (x, y, 0), (x, y, 0.95), 0.04, M_BAMBOO, 8)
    for z in (0.35, 0.75):
        beam(f"{nm}_r{z}", (x0, y0, z), (x1, y1, z), 0.028, M_BAMBOO, 8)
def house(nm, x, y, w=5.0, d=4.0, rot=0.0, lit=True):
    e = P(nm, (x, y, 0)); e.rotation_euler = (0, 0, rot)
    par(rbox(nm + "_w", -w / 2, w / 2, -d / 2, d / 2, 0, 2.3, M_PLAST, r=0.02), e)
    for sx in (-1, 0, 1):
        par(rbox(f"{nm}_post{sx}", sx * w / 2 - 0.08 * (sx != 0) * sx - 0.07, sx * w / 2 - 0.08 * sx + 0.07, -d / 2 - 0.03, -d / 2 + 0.05, 0, 2.3, M_WOODD, r=0.01), e)
    par(rbox(nm + "_win", -w / 2 + 0.5, -0.5, -d / 2 - 0.02, -d / 2 + 0.04, 0.9, 1.8, M_PAPER if lit else M_PAPERW, r=0.01), e)
    par(rbox(nm + "_door", 0.5, w / 2 - 0.6, -d / 2 - 0.02, -d / 2 + 0.04, 0, 1.9, M_WOODD, r=0.01), e)
    r = par(roof(nm + "_roof", w / 2 + 0.7, 0.3, 1.7, M_TILE2, lift=0.2), e); r.location = (0, 0, 2.3); r.scale = (1, (d / 2 + 0.7) / (w / 2 + 0.7), 1)
    return e

# layout ---------------------------------------------------------------
lantern_post("lp1", -1.9, 3.3, 2.6, side=1); lantern_post("lp2", 2.6, 3.6, 2.6, side=-1); lantern_post("lp3", -8.6, 1.5, 2.7, side=1)
lantern_post("lp4", 9.8, 2.6, 2.7, side=-1); lantern_post("lp5", 1.0, 11.5, 2.8, side=1); lantern_post("lp6", -0.5, -3.5, 2.6, side=1)
M_BAN1 = mat_flat("banIndigo", srgb("#2C3E9A"), 0.8, emit=0.22); M_BAN2 = mat_flat("banPlum", srgb("#8A3AA0"), 0.8, emit=0.22); M_BAN3 = mat_flat("banRed", srgb("#C8322C"), 0.8, emit=0.22)
banner("bn1", -7.3, 4.2, M_BAN1); banner("bn2", -1.2, 5.0, M_BAN1, 3.9); banner("bn3", 3.4, 5.6, M_BAN2, 3.9); banner("bn4", 10.0, 6.0, M_BAN2)
banner("bn5", 0.4, 13.0, M_BAN3, 4.4); banner("bn6", 2.0, 13.0, M_BAN3, 4.4)
lumber("lum1", -7.6, 2.6, 0.5); lumber("lum2", -9.6, 6.0, 1.3, n=5, L_=3.6); lumber("lum3", -1.2, 9.8, 0.2, n=3, L_=2.4)
planks("plk1", -5.8, 1.5, 0.25); planks("plk2", -2.2, 2.6, -0.5, n=4); planks("plk3", -9.5, 9.5, 0.9, n=7)
sawhorse("sh1", -4.6, 2.4, 0.2); sawhorse("sh2", -3.3, 1.7, -0.3)
par(rbox("sh_board", -0.9, 0.9, -0.14, 0.14, 0.72, 0.77, M_WOODP, r=0.01), bpy.data.objects["sh1"])
par(rbox("saw_blade", -0.3, 0.3, -0.01, 0.01, 0.77, 0.92, M_IRON, r=0.004), bpy.data.objects["sh1"]); par(rbox("saw_h", 0.3, 0.46, -0.02, 0.02, 0.8, 0.94, M_WOODD, r=0.01), bpy.data.objects["sh1"])
blockpile("bp1", 9.6, 4.6, 8, 0.3); blockpile("bp2", 3.9, 4.3, 6, -0.4); blockpile("bp3", 11.2, 9.0, 8, 1.2); blockpile("bp4", 4.4, 11.0, 5, 0.1)
for k, (bx, by, bs) in enumerate(((-6.4, 4.4, 1.0), (-6.95, 4.75, 0.85), (2.0, 2.3, 1.0), (8.2, 3.5, 1.0), (-10.4, 3.4, 1.1), (-1.2, 12.2, 1.0), (3.2, 12.4, 0.9))):
    barrel(f"brl{k}", bx, by, bs)
crate("cr1", -2.9, 4.1, 0.6, 0.2); crate("cr2", -2.25, 4.2, 0.5, -0.3); crate("cr3", -2.8, 4.15, 0.45, 0.6, 0.6); crate("cr4", 8.9, 5.9, 0.6, 0.4); crate("cr5", 2.9, 2.2, 0.5, 0.1); crate("cr6", -11.0, 7.4, 0.7, 0.8)
stone_lantern("sl1", -1.6, -1.3); stone_lantern("sl2", 1.6, -1.3); stone_lantern("sl3", -1.7, -7.0); stone_lantern("sl4", 1.7, -7.0)
fence("fn1", -15, 2, -13.5, 10, 7); fence("fn2", -13.5, 10, -8, 14.6, 6); fence("fn3", 15, 2, 13.6, 10, 7); fence("fn4", 13.6, 10, 8, 14.8, 6); fence("fn5", -14.6, -1, -3.2, -4.4, 9); fence("fn6", 14.6, -1, 3.2, -4.4, 9)
pine("pn1", -12.5, 12.5, 5.6, 0.6); pine("pn2", 12.8, 13.0, 6.2, -0.7); pine("pn3", -17, 5, 5.0, 0.4); pine("pn4", 17.5, 6, 5.4, -0.5); pine("pn5", -4, 19, 6.5, 0.8); pine("pn6", 9, 20, 6.0, -0.4)
pine("pn7", -24, 18, 7.0, 0.5); pine("pn8", 24, 22, 7.0, -0.6); pine("pn9", -9, -9, 5.0, 0.5); pine("pn10", 10, -10, 5.2, -0.5)
cherry("ch1", -10.8, -0.6, 3.8); cherry("ch2", 11.6, 0.2, 4.0); cherry("ch3", 1.2, 16.5, 4.4); cherry("ch4", -15.5, 9.5, 3.6); cherry("ch5", 16, 11, 3.8); cherry("ch6", -5.5, -6.5, 3.6); cherry("ch7", 5.8, -7.2, 3.8)
house("hs1", -22, 30, 6, 4.5, 0.3); house("hs2", -13, 34, 5, 4, -0.1); house("hs3", 14, 33, 6, 4.5, -0.25); house("hs4", 24, 28, 5, 4, -0.5); house("hs5", 3, 38, 7, 5, 0.05); house("hs6", -30, 22, 5, 4, 0.6); house("hs7", 32, 20, 5, 4, -0.8)
# torii at the path entrance
for sx in (-1, 1):
    smooth(cyl(f"torii_p{sx}", sx * 1.9, -3.6, 0, 3.6, 0.16, M_WOODR, verts=16, r_top=0.13))
rbox("torii_top", -2.7, 2.7, -3.75, -3.45, 3.55, 3.8, M_WOODR, r=0.04); rbox("torii_cap", -2.95, 2.95, -3.8, -3.4, 3.8, 3.92, M_WOODD, r=0.03); rbox("torii_tie", -2.2, 2.2, -3.68, -3.52, 2.85, 3.02, M_WOODR, r=0.03)
rbox("torii_plq", -0.25, 0.25, -3.72, -3.62, 3.02, 3.55, M_GOLD, r=0.02)
# the emperor's dais between the two towers
DZ = Vector((1.2, 14.2, 0))
rbox("dais1", DZ.x - 2.6, DZ.x + 2.6, DZ.y - 1.8, DZ.y + 1.8, 0, 0.3, M_WOODD, r=0.03); rbox("dais2", DZ.x - 2.2, DZ.x + 2.2, DZ.y - 1.5, DZ.y + 1.5, 0.3, 0.5, M_WOODR, r=0.03)
rbox("dais_carpet", DZ.x - 0.7, DZ.x + 0.7, DZ.y - 4.6, DZ.y + 1.2, 0.5, 0.52, M_RED, r=0.005); rbox("dais_carpet2", DZ.x - 0.7, DZ.x + 0.7, DZ.y - 5.2, DZ.y - 1.5, 0.02, 0.04, M_RED, r=0.005)
for sx in (-1, 1):
    for sy in (-1, 1):
        smooth(cyl(f"dais_post{sx}{sy}", DZ.x + sx * 2.0, DZ.y + sy * 1.3, 0.5, 3.4, 0.08, M_WOODR, verts=12))
cn = roof("dais_canopy", 2.9, 0.4, 0.9, M_TILE2, lift=0.3); cn.location = (DZ.x, DZ.y, 3.4); cn.scale = (1, 0.75, 1)
rbox("throne_seat", DZ.x - 0.5, DZ.x + 0.5, DZ.y + 0.2, DZ.y + 1.0, 0.5, 0.95, M_GOLD, r=0.05); rbox("throne_back", DZ.x - 0.55, DZ.x + 0.55, DZ.y + 0.9, DZ.y + 1.05, 0.5, 2.1, M_GOLD, r=0.05)
rbox("throne_cush", DZ.x - 0.42, DZ.x + 0.42, DZ.y + 0.25, DZ.y + 0.9, 0.95, 1.07, M_RED, r=0.05)
for k in range(4):
    rbox(f"screen{k}", DZ.x - 1.9 + k * 0.95, DZ.x - 1.0 + k * 0.95, DZ.y + 1.25 + (0.12 if k % 2 else 0), DZ.y + 1.3 + (0.12 if k % 2 else 0), 0.5, 2.5, M_CREAM if k % 2 else M_INDIGO, r=0.01)
# tool table by the carpenter
TB = Vector((-0.2, 3.0, 0))
rbox("tb_top", TB.x - 0.8, TB.x + 0.8, TB.y - 0.4, TB.y + 0.4, 0.74, 0.8, M_WOODP, r=0.015)
for sx in (-1, 1):
    for sy in (-1, 1):
        rbox(f"tb_leg{sx}{sy}", TB.x + sx * 0.7 - 0.04, TB.x + sx * 0.7 + 0.04, TB.y + sy * 0.32 - 0.04, TB.y + sy * 0.32 + 0.04, 0, 0.74, M_WOOD, r=0.01)
rbox("tb_plan", TB.x - 0.55, TB.x + 0.15, TB.y - 0.28, TB.y + 0.25, 0.8, 0.806, M_CREAM, r=0.002)
smooth(cyl("tb_scroll", TB.x + 0.45, TB.y, 0.8, 0.88, 0.04, M_CREAM, verts=12)).rotation_euler = (0, 0, 0)
rbox("tb_box", TB.x + 0.3, TB.x + 0.7, TB.y - 0.3, TB.y - 0.05, 0.8, 0.95, M_WOODD, r=0.02)
rbox("nailbox", TB.x - 0.75, TB.x - 0.45, TB.y + 0.05, TB.y + 0.33, 0.8, 0.9, M_WOODR, r=0.02)   # the unused nails
for k in range(14):
    beam(f"nail{k}", (TB.x - 0.6 + RND.uniform(-0.1, 0.1), TB.y + 0.19 + RND.uniform(-0.1, 0.1), 0.9), (TB.x - 0.6 + RND.uniform(-0.12, 0.12), TB.y + 0.19 + RND.uniform(-0.12, 0.12), 1.0), 0.008, M_IRON, 5)
# rope coils, wheelbarrow-cart
for k, (rx_, ry_) in enumerate(((-5.2, 3.6), (7.6, 5.2))):
    for j in range(4):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=24, radius=0.3 - j * 0.02)
        o = mesh_obj(f"coil{k}{j}", bm); o.data.materials.append(M_ROPE); o.location = (rx_, ry_, 0.04 + j * 0.06)
        sk = o.modifiers.new("skin", "SKIN")
        for v in o.data.skin_vertices[0].data: v.radius = (0.03, 0.03)
        ss = o.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
CART = P("cart", (6.9, 2.6, 0)); CART.rotation_euler = (0, 0, 0.5)
par(rbox("cart_bed", -0.9, 0.9, -0.5, 0.5, 0.5, 0.62, M_WOOD, r=0.02), CART); par(rbox("cart_s1", -0.9, 0.9, -0.52, -0.46, 0.62, 0.95, M_WOODP, r=0.015), CART); par(rbox("cart_s2", -0.9, 0.9, 0.46, 0.52, 0.62, 0.95, M_WOODP, r=0.015), CART)
for sy in (-1, 1):
    wh = par(smooth(cyl(f"cart_w{sy}", 0, 0, -0.04, 0.04, 0.5, M_WOODD, verts=24)), CART); wh.rotation_euler = (math.radians(90), 0, 0); wh.location = (0, sy * 0.6, 0.5)
    par(beam(f"cart_h{sy}", (0.9, sy * 0.4, 0.56), (2.0, sy * 0.4, 0.75), 0.03, M_WOOD, 8), CART)
for k in range(3):
    o = par(rbox(f"cart_blk{k}", -0.3, 0.3, -0.22, 0.22, 0, 0.4, M_STONE, r=0.03), CART); o.location = (-0.45 + k * 0.5, RND.uniform(-0.1, 0.1), 0.62); o.rotation_euler = (0, 0, RND.uniform(-0.3, 0.3))
# scattered pebbles and wood chips so the ground is never empty
bm = bmesh.new()
for i in range(420):
    x, y = RND.uniform(-14, 14), RND.uniform(-5, 14)
    if not in_yard(x, y, -0.5): continue
    r = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=RND.uniform(0.02, 0.07))
    for v in r["verts"]:
        v.co.z *= 0.5; v.co += Vector((x, y, 0.02))
peb = smooth(mesh_obj("pebbles", bm)); peb.data.materials.append(M_STONED)
bm = bmesh.new()
for i in range(260):
    x, y = PG.x + RND.gauss(0, 3.4), PG.y - 3.5 + RND.gauss(0, 2.2)
    r = bmesh.ops.create_cube(bm, size=1.0); a = RND.uniform(0, 3.14); L_ = RND.uniform(0.06, 0.2)
    for v in r["verts"]:
        vx, vy = v.co.x * L_, v.co.y * 0.03
        v.co = Vector((x + vx * math.cos(a) - vy * math.sin(a), y + vx * math.sin(a) + vy * math.cos(a), 0.02 + v.co.z * 0.012))
chips = no_shadow(mesh_obj("woodchips", bm)); chips.data.materials.append(M_WOODP)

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
