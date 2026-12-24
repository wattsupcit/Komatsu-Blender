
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
