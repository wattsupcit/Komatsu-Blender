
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
