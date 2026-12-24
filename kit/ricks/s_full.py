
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
