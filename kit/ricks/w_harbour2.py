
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
