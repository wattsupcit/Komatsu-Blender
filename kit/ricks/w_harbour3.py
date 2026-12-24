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
