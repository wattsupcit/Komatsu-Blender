
# ================================================================ shared story props and per-scene state
SPIRE.parent = PF[4]; SPIRE.location = (0, 0, FH + 0.75)
PFZ = [0.55 + i * FH for i in range(NF)]
PIL_TOP = Vector((PG.x, PG.y, 0.55 + NF * FH + 0.6))
def floors_rest(s):
    for i, e in enumerate(PF):
        jkey(e, "location", s, Vector((PG.x, PG.y, PFZ[i]))); jkey(e, "rotation_euler", s, (0, 0, 0))
    jkey(SPIRE, "rotation_euler", s, (0, 0, 0)); jkey(PILLAR, "rotation_euler", s, (0, 0, 0)); jkey(PILLAR, "location", s, PIL_TOP)
def floors_wobble(s, f0, f1, amp, period=14, tilt=0.0, only=None):
    """loose floors: each one slides the opposite way to its neighbours (the snake dance)"""
    for i, e in enumerate(PF):
        if only is not None and i not in only: continue
        f = f0; k = 0
        while f <= f1:
            env = min(1.0, (f - f0) / 8.0, max(0.0, (f1 - f) / 10.0))
            sgn = (1 if (i + k) % 2 == 0 else -1) * env * (0.35 + 0.65 * i / (NF - 1))
            key(e, "location", G(s, f), PG.x + sgn * amp, 0); key(e, "location", G(s, f), PG.y + sgn * amp * 0.35, 1)
            key(e, "rotation_euler", G(s, f), sgn * tilt, 1)
            f += period // 2; k += 1
        key(e, "location", G(s, f1 + 6), PG.x, 0); key(e, "location", G(s, f1 + 6), PG.y, 1); key(e, "rotation_euler", G(s, f1 + 6), 0.0, 1)
def swing(obj, s, f0, f1, amp, period=18, idx=1, phase=0):
    f = f0; k = phase
    while f <= f1:
        env = min(1.0, (f - f0) / 6.0, max(0.0, (f1 - f) / 16.0))
        key(obj, "rotation_euler", G(s, f), amp * env * (1 if k % 2 == 0 else -1), idx); f += period // 2; k += 1
    key(obj, "rotation_euler", G(s, f1 + 8), 0.0, idx)
def lamps_swing(s, f0, f1, amp=0.5, period=18):
    for j, sw in enumerate(SWINGS):
        jkey(sw, "rotation_euler", s, (0, 0, 0)); swing(sw, s, f0, f1, amp, period, 1, j)
STONE_UP = {STL: (Vector((ST.x, ST.y, 0)), 0.0), STR: (Vector((ST.x, ST.y, 0)), 0.0)}
STONE_DOWN = {STL: (Vector((ST.x - 1.5, ST.y, 0.55)), -1.48), STR: (Vector((ST.x + 1.5, ST.y, 0.55)), 1.48)}
def stone_state(s, fallen):
    for o, (loc, ry) in (STONE_DOWN if fallen else STONE_UP).items():
        jkey(o, "location", s, loc); jkey(o, "rotation_euler", s, (0, ry, 0))
# rubble heap that appears once the tower is down
RUB = []
for k in range(26):
    o = rbox(f"rubble{k}", -0.3, 0.3, -0.22, 0.22, -0.2, 0.2, M_STONE if k % 2 else M_STONED, r=0.04)
    o.location = (ST.x + RND.uniform(-2.6, 2.6), ST.y + RND.uniform(-1.8, 1.4), 0.2 + RND.uniform(0, 0.75) * (1 - abs(RND.uniform(-1, 1))))
    o.rotation_euler = (RND.uniform(-0.6, 0.6), RND.uniform(-0.6, 0.6), RND.uniform(0, 3)); RUB.append(o)
HAM = P("hammer3d", (0, 0, -60)); HAM.scale = (0.8, 0.8, 0.8)
par(smooth(cyl("ham_handle", 0, 0, -0.32, 0.1, 0.022, M_WOODP, verts=10)), HAM)
par(rbox("ham_head", -0.16, 0.16, -0.07, 0.07, 0.08, 0.22, M_WOOD, r=0.025), HAM)
for o_ in HAM.children: outline(o_, 0.006)
SCROLL = P("scroll3d", (0, 0, -60))
par(smooth(cyl("scroll_roll", 0, 0, -0.2, 0.2, 0.045, M_CREAM, verts=12)), SCROLL).rotation_euler = (0, math.radians(90), 0)
for sx in (-1, 1):
    _e = par(smooth(cyl(f"scroll_end{sx}", 0, 0, -0.03, 0.03, 0.06, M_RED, verts=12)), SCROLL); _e.rotation_euler = (0, math.radians(90), 0); _e.location = (sx * 0.22, 0, 0)
BLOCK = rbox("drop_block", -0.36, 0.36, -0.26, 0.26, -0.22, 0.22, M_STONED, r=0.04); BLOCK.location = (0, 0, -60)
CARP0 = (-1.6, 1.6, 0.0)
RIV0 = (5.0, 3.0, 0.0)
EMP0 = (1.2, 13.0, 0.5)
VPOS = [(-0.9, 11.9, 0.0), (3.2, 12.1, 0.0), (8.6, 2.4, 0.0), (-8.9, 3.6, 0.0)]
def begin(s, lk, fallen=False, crowd="deadpan"):
    look(s, lk); floors_rest(s); stone_state(s, fallen)
    for sw in SWINGS: jkey(sw, "rotation_euler", s, (0, 0, 0))
    jkey(cam, "location", s, Vector((0, 0, 0)))
    for ch in CHARS: ch.off(s)
    for i, v in enumerate(vils):
        if crowd: v.place(s, VPOS[i], 1 if i % 2 == 0 else -1, "hang" if crowd == "deadpan" else ("up" if i % 2 else "cheek"), crowd)
    for o in RUB:
        if fallen and s >= 9: vis_scene(o, s)
def F(s, p): return int(round(LEN[s] * p))

# ---------------------------------------------------------------- S1  hook: "He built a tower with nothing nailed down."
s = 1
begin(s, "gold")
carp.place(s, CARP0, 1, "hammer", "deadpan")
cam_keys(s, [(0, (-0.75, -0.25, 0.95), (-1.62, 1.6, 1.52), -7, "L"), (10, (-0.8, -0.15, 1.0), (-1.62, 1.6, 1.5), -6, "E"), (36, (-0.95, 0.0, 1.05), (-1.6, 1.6, 1.5), -4, "L"),
             (44, (-3.0, -0.9, 0.5), (-4.2, 7.0, 4.9), 6, "E"), (LEN[s] + 6, (-3.2, -0.2, 0.55), (-4.2, 7.0, 5.3), 3, "L")])
focus_keys(s, [(0, (-1.6, 1.6, 1.5)), (36, (-1.6, 1.6, 1.5)), (44, (-4.2, 4.5, 4.0))])
top = PF[4]
jkey(top, "location", s, Vector((PG.x, PG.y, PFZ[4] + 3.2)))
for f, z, rz in ((0, 2.6, 0.10), (8, 0.0, 0.0), (11, 0.16, -0.03), (15, 0.0, 0.02), (18, 0.05, 0.0), (21, 0.0, 0.0)):
    key(top, "location", G(s, f), PFZ[4] + z, 2); key(top, "rotation_euler", G(s, f), rz, 1)
dust(s, 8, (PG.x, PG.y - 1.6, PFZ[4] + 0.1), n=4, size=0.9, spread=1.8)
fx("lines", s, 8, 20, (PG.x + 1.9, PG.y - 1.6, PFZ[4] + 1.4), 1.2, rise=(0.2, 0, 0.2))
carp.pose(s, 14, "hammer2"); carp.face(s, 14, "sus")
carp.pose(s, 21, "shrug"); carp.face(s, 22, "smug"); carp.lean(s, 14, 0); carp.lean(s, 21, -5); carp.lean(s, 30, 0)
for f, p, r in ((21, (-1.15, 1.45, 1.75), 0.0), (26, (-0.3, 1.9, 2.5), 4.0), (31, (0.5, 2.5, 2.0), 8.5), (35, (1.0, 2.9, 0.12), 12.0), (38, (1.2, 3.0, 0.3), 13.5), (41, (1.35, 3.05, 0.08), 14.2)):
    key(HAM, "location", G(s, f), Vector(p)); key(HAM, "rotation_euler", G(s, f), r, 1)
for o_ in HAM.children: vis(o_, G(s, 21), G(s, LEN[s] + 45))
dust(s, 35, (1.0, 2.85, 0.1), n=3, size=0.45, spread=0.5)
carp.blink(s, 31, "smug")
floors_wobble(s, 47, 86, 0.16, 12, 0.012)
for k, f in enumerate(range(48, 88, 6)):
    key(SPIRE, "rotation_euler", G(s, f), 0.05 * (-1) ** k, 1)
key(SPIRE, "rotation_euler", G(s, 92), 0.0, 1)

# ---------------------------------------------------------------- S2  "You see, the ground here shakes every spring."
s = 2
begin(s, "gold")
carp.place(s, (-1.2, 2.0, 0.0), 1, "hip", "smug")
cam_keys(s, [(0, (1.3, -2.9, 3.6), (1.0, 6.5, 3.0), -5, "L"), (22, (1.2, -2.6, 3.4), (1.0, 6.5, 3.0), -4, "L"), (60, (1.1, -2.3, 3.3), (0.9, 6.5, 2.9), -6, "L"),
             (68, (-0.5, 0.35, 1.2), (-1.22, 2.0, 1.5), 7, "E"), (LEN[s] + 6, (-0.55, 0.5, 1.25), (-1.22, 2.0, 1.5), 5, "L")])
focus_keys(s, [(0, (0, 5, 2)), (60, (0, 5, 2)), (68, (-1.2, 2.0, 1.5))])
shake(cam, s, 22, 56, 0.045, idx=(0, 1))
floors_wobble(s, 22, 58, 0.2, 12, 0.014)
lamps_swing(s, 22, 70, 0.55, 16)
carp.pose(s, 23, "up"); carp.face(s, 23, "shock"); carp.legs(s, 23, "wide")
for f in range(24, 54, 8): carp.hop(s, f, 0.07, 6)
for i, v in enumerate(vils):
    v.pose(s, 24 + i, "up"); v.face(s, 24 + i, "shock"); v.hop(s, 26 + i * 2, 0.08, 6); v.pose(s, 60, "hang"); v.face(s, 60, "deadpan")
carp.pose(s, 58, "hip1"); carp.face(s, 58, "sus"); carp.legs(s, 58, "stand")
for k, (px, py) in enumerate(((-6.4, 4.4), (2.0, 2.3), (8.2, 3.5), (3.9, 4.3), (-5.8, 1.5))):
    dust(s, 24 + k * 5, (px, py, 0.1), n=3, size=0.6, spread=0.7)
QUAKE_PROPS = ("brl0", "brl2", "brl3", "cr1", "cr5", "bp2", "sh2", "cart")
for nm in QUAKE_PROPS:
    shake(bpy.data.objects[nm], s, 22, 54, 0.035, idx=(0, 2), step=3)
fx("lines", s, 24, 40, (-0.6, 1.9, 2.2), 0.6, rise=(0.1, 0, 0.1))
carp.blink(s, 78, "sus")

# ---------------------------------------------------------------- S3  "Whoever builds a tower that survives wins a village."
s = 3
begin(s, "gold")
emp.place(s, EMP0, 1, "hip1", "deadpan")
carp.place(s, (-0.2, 12.4, 0.0), 1, "hang", "deadpan"); rival.place(s, (2.5, 12.4, 0.0), -1, "hip", "smug")
cam_keys(s, [(0, (0.3, 10.9, 1.25), (1.2, 13.0, 2.05), 6, "L"), (40, (0.45, 11.1, 1.3), (1.2, 13.0, 2.05), 4, "L"), (56, (0.5, 11.2, 1.32), (1.2, 13.0, 2.05), 3, "L"),
             (64, (-7.5, 22.5, 3.2), (-14.5, 33.0, 2.3), -5, "E"), (LEN[s] + 6, (-8.3, 23.8, 3.1), (-14.5, 33.0, 2.3), -3, "L")])
focus_keys(s, [(0, (1.2, 13.0, 2.0)), (56, (1.2, 13.0, 2.0)), (64, (-13, 33, 2))])
emp.pose(s, 6, "up"); emp.talk(s, 6, 34, "happy", "deadpan", 5)
emp.pose(s, 36, "point"); emp.face(s, 36, "smug"); emp.lean(s, 34, 0); emp.lean(s, 38, 6); emp.lean(s, 54, 0)
emp.blink(s, 50, "smug")
carp.face(s, 30, "happy"); rival.face(s, 30, "happy")
# the prize: village windows light up one after another
for k, hx in enumerate(((-13, 34), (-22, 30), (-30, 22))):
    fx("pow", s, 68 + k * 6, 84 + k * 6, (hx[0], hx[1] - 3.0, 4.6), 2.2, rise=(0, 0, 0.6), grow=0.6)

# ---------------------------------------------------------------- S4  "His rival builds in stone, locked tight."
s = 4
begin(s, "gold")
rival.place(s, RIV0, -1, "hip", "smug")
cam_keys(s, [(0, (4.0, 1.1, 0.95), (5.02, 3.0, 1.52), -6, "L"), (34, (4.1, 1.25, 1.0), (5.02, 3.0, 1.5), -4, "L"),
             (42, (3.7, 1.2, 0.5), (6.2, 8.2, 5.4), 6, "E"), (LEN[s] + 6, (3.9, 1.8, 0.55), (6.2, 8.2, 5.9), 3, "L")])
focus_keys(s, [(0, (5.0, 3.0, 1.5)), (34, (5.0, 3.0, 1.5)), (42, (6.4, 6.6, 4.0))])
rival.talk(s, 4, 24, "smug", "happy", 6); rival.pose(s, 22, "point"); rival.face(s, 26, "smug"); rival.blink(s, 32, "smug")
# a last block slams down on the battlements and is "locked tight"
BX = Vector((ST.x - 0.9, ST.y - 1.25, TOPZ + 0.28))
for f, z in ((40, 3.4), (56, 3.2), (63, 0.0), (65, 0.07), (68, 0.0)):
    key(BLOCK, "location", G(s, f), BX + Vector((0, 0, z)))
vis(BLOCK, G(s, 40), G(s, LEN[s] + 40))
fx("pow", s, 63, 72, (BX.x, BX.y - 0.4, BX.z + 0.2), 1.8, rise=(0, 0, 0.1), grow=0.7)
dust(s, 63, (BX.x, BX.y - 0.4, BX.z - 0.1), n=4, size=0.8, spread=1.3)
shake(cam, s, 63, 72, 0.03, idx=(0, 1))
fx("lines", s, 72, 88, (ST.x + 1.4, ST.y - 1.6, TOPZ - 0.6), 1.3, rise=(0.1, 0, 0.1))

# ---------------------------------------------------------------- S5  "Our carpenter stacks his floors like cups. Loose."
s = 5
begin(s, "gold")
carp.place(s, (-2.2, 3.1, 0.0), -1, "up", "happy")
cam_keys(s, [(0, (-1.0, 0.2, 0.7), (-4.1, 7.0, 3.2), -5, "L"), (56, (-1.3, -0.4, 0.75), (-4.1, 7.0, 5.0), -3, "L"), (68, (-1.35, -0.5, 0.76), (-4.1, 7.0, 5.2), -3, "L"),
             (76, (-2.6, 2.6, 6.2), (-4.2, 7.0, 7.15), 7, "E"), (LEN[s] + 6, (-2.75, 2.9, 6.25), (-4.2, 7.0, 7.2), 5, "L")])
focus_keys(s, [(0, (-4.2, 4.6, 3)), (68, (-4.2, 4.6, 5)), (76, (-4.2, 5.4, 7.0))])
for i, f0 in ((2, 8), (3, 26), (4, 44)):
    e = PF[i]
    jkey(e, "location", s, Vector((PG.x, PG.y, PFZ[i] + 14)))
    for f, z, rz in ((f0, 5.0, 0.08), (f0 + 9, 0.0, 0.0), (f0 + 12, 0.14, -0.03), (f0 + 15, 0.0, 0.015), (f0 + 18, 0.04, 0.0), (f0 + 20, 0.0, 0.0)):
        key(e, "location", G(s, f), PFZ[i] + z, 2); key(e, "rotation_euler", G(s, f), rz, 1)
    dust(s, f0 + 9, (PG.x, PG.y - 1.7, PFZ[i] + 0.05), n=4, size=0.85, spread=1.9)
    carp.hop(s, f0 + 9, 0.06, 5)
carp.pose(s, 30, "hip1"); carp.pose(s, 46, "up"); carp.blink(s, 60, "happy")
# "Loose.": the top floor slides on the one below
for f, dx in ((78, 0.0), (82, 0.34), (87, -0.3), (92, 0.22), (97, -0.1), (102, 0.0)):
    key(PF[4], "location", G(s, f), PG.x + dx, 0)
fx("lines", s, 80, 96, (PG.x + 1.5, PG.y - 1.4, PFZ[4] + 0.2), 0.9, rise=(0.15, 0, 0.0))

# ---------------------------------------------------------------- S6  "The rival laughs. 'That's just a pile of wood.'"
s = 6
begin(s, "gold")
carp.place(s, (-1.3, 1.7, 0.0), 1, "hip", "deadpan")
rival.place(s, (1.9, 1.9, 0.0), -1, "hang", "happy")
fe = rival.walk(s, 0, (1.9, 1.9, 0.0), (-0.1, 1.75, 0.0), "hip")
cam_keys(s, [(0, (-0.5, -1.5, 1.05), (-0.5, 1.7, 1.42), -4, "L"), (40, (-0.6, -1.1, 1.1), (-0.65, 1.7, 1.45), -3, "L"),
             (48, (0.55, 0.3, 1.15), (-0.1, 1.75, 1.52), 7, "E"), (LEN[s] + 6, (0.5, 0.45, 1.2), (-0.1, 1.75, 1.52), 5, "L")])
focus_keys(s, [(0, (-0.6, 1.7, 1.5)), (40, (-0.6, 1.7, 1.5)), (48, (-0.1, 1.75, 1.5))])
rival.talk(s, fe, 44, "happy", "smug", 4)
for f in range(fe + 2, 42, 7): rival.hop(s, f, 0.05, 5)
fx("lines", s, fe + 2, fe + 16, (0.35, 1.7, 2.05), 0.55, rise=(0.1, 0, 0.1))
rival.pose(s, 46, "point"); rival.talk(s, 46, 86, "happy", "smug", 5); rival.lean(s, 44, 0); rival.lean(s, 48, -6); rival.lean(s, 90, 0)
carp.face(s, 30, "sus"); carp.blink(s, 20, "deadpan"); carp.pose(s, 30, "hip1")

# ---------------------------------------------------------------- S7  "Then the ground moves."
s = 7
begin(s, "storm", crowd="deadpan")
carp.place(s, (-1.3, 1.7, 0.0), 1, "hip1", "sus"); rival.place(s, (-0.1, 1.75, 0.0), -1, "point", "happy")
cam_keys(s, [(0, (0.3, -0.9, 0.22), (-0.7, 2.4, 0.9), 4, "L"), (20, (0.25, -0.8, 0.24), (-0.7, 2.4, 1.0), 7, "L"), (LEN[s] + 6, (0.1, -0.5, 0.3), (-0.7, 2.4, 1.2), -6, "L")])
focus_keys(s, [(0, (-0.7, 1.7, 1.0))])
shake(cam, s, 8, LEN[s] + 6, 0.07, idx=(0, 1))
lamps_swing(s, 8, LEN[s] + 30, 0.7, 14)
floors_wobble(s, 8, LEN[s] + 10, 0.25, 12, 0.015)
for nm in QUAKE_PROPS: shake(bpy.data.objects[nm], s, 8, LEN[s] + 6, 0.05, idx=(0, 2), step=2)
shake(peb, s, 8, LEN[s] + 6, 0.03, idx=(2,), step=2)
for ch_, f in ((carp, 10), (rival, 12)):
    ch_.pose(s, f, "up"); ch_.face(s, f, "shock"); ch_.legs(s, f, "wide")
    for ff in range(f, LEN[s], 8): ch_.hop(s, ff, 0.09, 6)
fx("crack", s, 12, LEN[s] + 8, (-0.4, 0.9, 0.05), 1.6, rise=(0, 0, 0), aspect=1.0, grow=1.3)
dust(s, 14, (-2.2, 1.2, 0.1), n=3, size=0.5, spread=0.6); dust(s, 26, (0.8, 1.5, 0.1), n=3, size=0.5, spread=0.6)

# ---------------------------------------------------------------- S8  "The stone tower fights it, and splits in half."
s = 8
begin(s, "storm", crowd="shock")
rival.place(s, (4.4, 4.6, 0.0), -1, "cheek", "shock", "wide")
cam_keys(s, [(0, (4.0, 1.9, 0.55), (6.3, 8.2, 4.3), -6, "L"), (48, (3.8, 1.5, 0.6), (6.3, 8.2, 4.5), -4, "L"), (56, (3.2, 0.6, 0.7), (6.4, 8.2, 3.2), 5, "E"), (LEN[s] + 6, (3.0, 0.3, 0.8), (6.4, 8.2, 2.4), 3, "L")])
focus_keys(s, [(0, (6.4, 6.6, 4.0))])
shake(cam, s, 0, LEN[s] + 6, 0.06, idx=(0, 1))
lamps_swing(s, 0, LEN[s] + 30, 0.7, 14)
for o in (STL, STR):
    for f in range(0, 52, 2):
        key(o, "location", G(s, f), ST.x + RND.uniform(-0.05, 0.05), 0)
fx("crack", s, 22, 54, (ST.x, ST.y - 1.6, 3.2), 2.6, rise=(0, 0, 0), grow=1.5); fx("crack", s, 34, 54, (ST.x + 0.1, ST.y - 1.6, 5.6), 2.2, rise=(0, 0, 0), grow=1.4)
for o, sg in ((STL, -1), (STR, 1)):
    for f, ry, dx, dz in ((52, 0.0, 0.0, 0.0), (60, 0.10, 0.1, 0.0), (68, 0.42, 0.45, 0.1), (76, 1.05, 1.1, 0.35), (81, 1.48, 1.5, 0.55), (84, 1.40, 1.5, 0.6), (87, 1.48, 1.5, 0.55)):
        key(o, "rotation_euler", G(s, f), sg * ry, 1); key(o, "location", G(s, f), ST.x + sg * dx, 0); key(o, "location", G(s, f), dz, 2)
fx("pow", s, 54, 64, (ST.x, ST.y - 1.7, 4.2), 3.0, rise=(0, 0, 0.2), grow=0.7)
for k in range(3):
    dust(s, 80 + k * 2, (ST.x + (k - 1) * 2.4, ST.y - 2.0, 0.4), n=5, size=1.7, spread=2.6)
for k in range(8):
    o = RUB[k]; p1 = Vector(o.location); p0 = Vector((ST.x + RND.uniform(-0.5, 0.5), ST.y - 1.5, 3.0 + k * 0.5))
    key(o, "location", G(s, 54), p0); key(o, "location", G(s, 66), (p0 + p1) / 2 + Vector((0, -0.5, 1.5))); key(o, "location", G(s, 80), p1)
    key(o, "rotation_euler", G(s, 54), 0.0, 0); key(o, "rotation_euler", G(s, 80), RND.uniform(3, 8), 0); vis(o, G(s, 54), G(s, LEN[s] + 45))
rival.pose(s, 54, "up"); rival.hop(s, 56, 0.15, 8)
rf = rival.walk(s, 62, (4.4, 4.6, 0.0), (2.6, 2.4, 0.0), "cheek", speed=1.6)

# ---------------------------------------------------------------- S9  "His floors slide like a snake. The loose pillar swings and soaks up the shaking."
s = 9
begin(s, "storm", fallen=True, crowd="shock")
carp.place(s, (-2.0, 2.6, 0.0), -1, "hip", "smug")
cam_keys(s, [(0, (-2.2, -1.4, 0.5), (-4.2, 7.0, 4.6), 6, "L"), (58, (-1.9, -1.9, 0.6), (-4.2, 7.0, 4.9), 3, "L"),
             (66, (-3.95, 3.7, 1.0), (-4.2, 7.0, 1.2), -5, "E"), (LEN[s] + 6, (-4.0, 4.0, 1.02), (-4.2, 7.0, 1.2), -3, "L")])
focus_keys(s, [(0, (-4.2, 4.6, 4)), (58, (-4.2, 4.6, 4)), (66, (-4.2, 6.2, 1.1))])
shake(cam, s, 0, 120, 0.05, idx=(0, 1))
floors_wobble(s, 0, 126, 0.46, 12, 0.02)
swing(SPIRE, s, 0, 126, 0.12, 12, 1, 1)
swing(PILLAR, s, 0, 130, 0.075, 16, 1, 0)
lamps_swing(s, 0, 140, 0.7, 14)
for k in range(5):
    fx("lines", s, 6 + k * 10, 20 + k * 10, (PG.x + (2.6 if k % 2 else -2.6), PG.y - 1.8, 2.0 + k * 1.4), 1.2, rise=(0.25 if k % 2 else -0.25, 0, 0))
carp.blink(s, 30, "smug")
for k in range(4):
    fx("lines", s, 72 + k * 16, 84 + k * 16, (PG.x + (0.75 if k % 2 else -0.75), PG.y - 1.75, 1.3), 0.5, rise=(0.12 if k % 2 else -0.12, 0, 0))

# ---------------------------------------------------------------- S10 "Only his tower stands."
s = 10
begin(s, "calm", fallen=True, crowd="happy")
carp.place(s, (-1.6, 2.2, 0.0), 1, "hip", "smug"); rival.place(s, (3.2, 2.6, 0.0), 1, "cheek", "shock")
cam_keys(s, [(0, (1.6, -2.9, 2.6), (0.4, 6.5, 3.6), -5, "L"), (LEN[s] + 6, (1.3, -2.2, 2.9), (0.2, 6.5, 3.9), -2, "L")])
focus_keys(s, [(0, (0, 5, 3))])
for k in range(4):
    dust(s, -2 + k * 6, (ST.x + (k - 1.5) * 1.6, ST.y - 2.2, 0.5), n=3, size=1.3, spread=1.4)
carp.pose(s, 20, "up"); carp.face(s, 20, "happy"); carp.hop(s, 20, 0.12, 8)
for i, v in enumerate(vils): v.hop(s, 14 + i * 5, 0.12, 8); v.pose(s, 14 + i * 5, "up")
rival.blink(s, 30, "shock")

# ---------------------------------------------------------------- S11 "You see, a stiff oak snaps in a storm. A reed just bends back up."   (insert set)
X0 = Vector((-44.0, -30.0, 0.0))
blades("grass_ins", 9000, X0.x - 9, X0.x + 9, X0.y - 5, X0.y + 12, 0.14, 0.5, M_BLADE)
pond = smooth(cyl("pond", X0.x + 2.6, X0.y + 2.4, 0.0, 0.03, 2.3, mat_flat("pondM", srgb("#3F6FC8"), 0.08, emit=0.25), verts=40)); pond.scale = (1.0, 0.6, 1.0); pond.location.y += (X0.y + 2.4) * 0.4
for k in range(9):
    rk = ball(f"ins_rock{k}", RND.uniform(0.15, 0.4), M_STONED, sub=2); rk.location = (X0.x + RND.uniform(-5, 6), X0.y + RND.uniform(0.5, 6), 0.05); rk.scale = (1.2, 1.0, 0.6)
OAK = Vector((X0.x - 2.2, X0.y + 4.0, 0))
smooth(cyl("oak_stump", OAK.x, OAK.y, 0, 1.5, 0.42, M_BARK, verts=18, r_top=0.34))
for k in range(5):
    a = k * 1.26; beam(f"oak_root{k}", (OAK.x, OAK.y, 0.35), (OAK.x + math.cos(a) * 0.85, OAK.y + math.sin(a) * 0.85, -0.05), 0.13, M_BARK, 8)
OAKTOP = P("oak_top", (OAK.x, OAK.y, 1.5))
par(smooth(cyl("oak_trunk2", 0, 0, 0, 2.3, 0.34, M_BARK, verts=18, r_top=0.24)), OAKTOP)
for k, (dx, dy, dz) in enumerate(((1.1, 0.2, 3.2), (-1.1, 0.1, 3.1), (0.3, -0.8, 3.4), (0.1, 0.9, 3.5))):
    par(beam(f"oak_br{k}", (0, 0, 2.1), (dx, dy, dz), 0.11, M_BARK, 8), OAKTOP)
M_OAKL = mat_proc("oakLeaf", "#2E6A2C", "#6FA83E", 4.0, bump=0.5, rough=0.95, emit=0.06)
for k in range(12):
    a = k * 2.1; r = 0.5 + 1.0 * ((k * 5) % 7) / 7
    lf = par(ball(f"oak_leaf{k}", RND.uniform(0.75, 1.15), M_OAKL, sub=3), OAKTOP); lf.location = (math.cos(a) * r, math.sin(a) * r, 3.3 + RND.uniform(-0.4, 0.9)); lf.scale = (1.15, 1.1, 0.85)
REEDS = []
for k in range(16):
    rx = X0.x + 1.2 + (k % 8) * 0.34 + RND.uniform(-0.1, 0.1); ry = X0.y + 1.9 + (k // 8) * 0.5 + RND.uniform(-0.1, 0.1); h = RND.uniform(1.5, 2.1)
    e = P(f"reed{k}", (rx, ry, 0.0))
    par(smooth(cyl(f"reed{k}_s", 0, 0, 0, h, 0.022, M_BAMBOO, verts=6, r_top=0.012)), e)
    par(smooth(cyl(f"reed{k}_t", 0, 0, h - 0.34, h - 0.06, 0.05, M_WOODD, verts=8)), e)
    lf = par(quad(f"reed{k}_l", (0.05, 0, h * 0.4), 0.07, h * 0.45, M_BLADE), e); lf.rotation_euler = (0, 0.35, RND.uniform(0, 3))
    REEDS.append(e)
def rain(n=900):
    bm = bmesh.new()
    for i in range(n):
        c0 = Vector((X0.x + RND.uniform(-8, 9), X0.y + RND.uniform(-3, 10), RND.uniform(0, 9)))
        for dz in (0, 9):
            p = c0 + Vector((0, 0, dz))
            bm.faces.new([bm.verts.new(p + Vector((-0.006, 0, 0))), bm.verts.new(p + Vector((0.006, 0, 0))), bm.verts.new(p + Vector((0.11, 0, 0.42))), bm.verts.new(p + Vector((0.098, 0, 0.42)))])
    o = no_shadow(mesh_obj("rain", bm)); mm = mat_flat("rainM", (0.75, 0.82, 1.0), 0.4, emit=1.3, alpha=0.55); mm.use_backface_culling = False
    tryset(mm, "surface_render_method", "BLENDED"); o.data.materials.append(mm)
    key(o, "location", 0, 0.0, 2); key(o, "location", 22, -9.0, 2); key(o, "location", 0, 0.0, 0); key(o, "location", 22, -2.2, 0)
    set_interp(o, "location", "LINEAR")
    for fc in fcurves_of(o):
        if fc.data_path == "location": fc.modifiers.new("CYCLES")
    return o
RAIN = rain()
s = 11
begin(s, "storm", fallen=True, crowd=None)
vis_scene(RAIN, s)
cam_keys(s, [(0, (X0.x + 0.6, X0.y - 1.6, 0.5), (OAK.x, OAK.y, 2.9), -6, "L"), (40, (X0.x + 0.5, X0.y - 1.3, 0.55), (OAK.x, OAK.y, 3.0), -4, "L"), (68, (X0.x + 0.9, X0.y - 1.5, 0.7), (OAK.x - 1.0, OAK.y, 1.7), -8, "L"),
             (76, (X0.x + 2.5, X0.y - 0.5, 0.45), (X0.x + 2.5, X0.y + 2.1, 0.9), 6, "E"), (LEN[s] + 6, (X0.x + 2.45, X0.y - 0.2, 0.5), (X0.x + 2.5, X0.y + 2.1, 1.05), 3, "L")])
focus_keys(s, [(0, (OAK.x, OAK.y, 2.5)), (68, (OAK.x, OAK.y, 2.5)), (76, (X0.x + 2.5, X0.y + 2.0, 1.0))])
shake(cam, s, 0, 60, 0.02, idx=(0, 1))
jkey(OAKTOP, "rotation_euler", s, (0, 0, 0)); jkey(OAKTOP, "location", s, Vector((OAK.x, OAK.y, 1.5)))
for f, ry in ((0, 0.0), (10, -0.03), (20, 0.02), (30, -0.04), (40, 0.0), (43, -0.05), (50, -0.45), (57, -1.25), (61, -1.62), (64, -1.55), (67, -1.62)):
    key(OAKTOP, "rotation_euler", G(s, f), ry, 1)
for f, dz in ((43, 1.5), (57, 1.2), (61, 0.42)):
    key(OAKTOP, "location", G(s, f), dz, 2)
fx("pow", s, 43, 54, (OAK.x, OAK.y - 0.5, 1.6), 1.7, rise=(0, 0, 0.1), grow=0.7); fx("crack", s, 43, 60, (OAK.x, OAK.y - 0.45, 1.5), 1.1, rise=(0, 0, 0), grow=1.2)
dust(s, 61, (OAK.x - 3.2, OAK.y - 0.6, 0.3), n=5, size=1.2, spread=1.8)
for k in range(5):
    fx("lines", s, 4 + k * 13, 18 + k * 13, (OAK.x + 2.2, OAK.y - 0.8, 2.0 + (k % 3)), 1.1, rise=(-0.5, 0, 0))
for k, e in enumerate(REEDS):
    jkey(e, "rotation_euler", s, (0, -1.15 + 0.05 * (k % 3), 0))
    for f in range(0, 108, 6):
        key(e, "rotation_euler", G(s, f + k % 3), -1.15 + 0.1 * math.sin(f * 0.9 + k), 1)
    for f, ry in ((110 + k % 3, -1.1), (117 + k % 3, 0.22), (123 + k % 3, -0.12), (129 + k % 3, 0.06), (135 + k % 3, 0.0)):
        key(e, "rotation_euler", G(s, f), ry, 1)
for k in range(3):
    fx("lines", s, 80 + k * 10, 94 + k * 10, (X0.x + 4.2, X0.y + 1.7, 0.9 + 0.3 * k), 0.8, rise=(-0.5, 0, 0))
# the storm passes as the reeds spring back
L0, L1 = LOOKS["storm"], LOOKS["calm"] if "calm" in LOOKS else LOOKS["gold"]
for g, L in ((G(s, 104), L0), (G(s, 124), L1)):
    key(sun_d, "energy", g, L["sun_e"]); key(sun_d, "color", g, srgb(L["sun_c"])); key(bg.inputs["Strength"], "default_value", g, L["ws"])
    key(bg.inputs["Color"], "default_value", g, (*srgb(L["wc"]), 1))
    for nm, kk in (("HOR", "hor"), ("ZEN", "zen"), ("CLOUD", "cloud")): key(SKY.nodes[nm].outputs[0], "default_value", g, (*srgb(L[kk]), 1))
    key(SKY.nodes["EM"].inputs["Strength"], "default_value", g, L["sky"])
vis(RAIN, G(s, -45), G(s, 112))

# ---------------------------------------------------------------- S12 "The emperor gave him the village, and the next morning he built..."  (ends on the first frame of S1)
s = 12
begin(s, "gold", fallen=True, crowd="happy")
emp.place(s, (0.35, 1.8, 0.0), -1, "point", "happy"); carp.place(s, (-1.2, 1.8, 0.0), 1, "hip", "happy")
cam_keys(s, [(0, (-0.45, -1.1, 1.1), (-0.42, 1.8, 1.42), 5, "L"), (44, (-0.5, -0.8, 1.15), (-0.45, 1.8, 1.45), 3, "L"),
             (53, (-0.6, -0.5, 0.9), (-1.6, 1.6, 1.55), -9, "E"), (LEN[s] - 1, (-0.75, -0.25, 0.95), (-1.62, 1.6, 1.52), -7, "L"), (LEN[s] + 6, (-0.76, -0.24, 0.955), (-1.62, 1.6, 1.52), -7, "L")])
focus_keys(s, [(0, (-0.4, 1.8, 1.5)), (44, (-0.4, 1.8, 1.5)), (53, (-1.6, 1.6, 1.5))])
emp.talk(s, 2, 30, "happy", "smug", 5)
for f, p in ((4, (0.0, 1.72, 1.2)), (16, (-0.55, 1.72, 1.25)), (44, (-0.6, 1.72, 1.22))):
    key(SCROLL, "location", G(s, f), Vector(p))
for o_ in SCROLL.children: vis(o_, G(s, -45), G(s, 48))
carp.pose(s, 16, "up"); carp.hop(s, 17, 0.12, 8); fx("pow", s, 16, 28, (-0.6, 1.6, 1.9), 0.9, rise=(0, 0, 0.2), grow=0.7)
carp.blink(s, 34, "happy")
# whip: he is already back at work, hammer up, top floor being lifted for the next tower -> matches frame 0 of S1
key(carp.root, "location", G(s, 48), Vector((-1.2, 1.8, 0.0))); key(carp.root, "location", G(s, 49), Vector(CARP0))
carp.pose(s, 49, "hammer", False); carp.face(s, 49, "deadpan", False)
for ch_ in (emp,):
    ch_._ev("l", s, 49, None); ch_._ev("a", s, 49, None); ch_._ev("h", s, 49, None)
for f, z, rz in ((46, 0.0, 0.0), (60, 1.2, 0.03), (LEN[s] - 1, 2.6, 0.10), (LEN[s] + 6, 2.75, 0.105)):
    key(top, "location", G(s, f), PFZ[4] + z, 2); key(top, "rotation_euler", G(s, f), rz, 1)
carp.blink(s, 80, "deadpan")
