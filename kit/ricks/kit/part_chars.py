
# ================================================================ characters (legs / body / arms / head layers)
CW, CH, PIV, NECK = 740, 1600, (370, 1563), (370, 716)
ARMS = ["hang", "hip", "up", "cheek", "point", "hip1", "walkA", "walkB"]
FACES = ["deadpan", "blink", "sus", "smug", "shock", "happy"]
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
carp = Char("carp", ARMS + ["hammer", "hammer2", "shrug"])
rival = Char("rival", ARMS)
emp = Char("emp", ARMS)
VA = ["hang", "up", "cheek", "hip"]
vils = [Char("vilA", VA, src="carp"), Char("vilB", VA, src="rival"), Char("vilC", VA, src="carp"), Char("vilD", VA, src="rival")]
CHARS = [carp, rival, emp] + vils
# background workers: hue-shifted copies are not needed; two extra instances of the same cards with a tint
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
LOOKS = {
    # warm low sun from the left, blue sky fill: the reference's warm-key / cool-ambient split
    "gold":  dict(sun_e=7.5, sun_c="#FFB070", sun_q=sunq((0.80, 0.42, -0.30)), wc="#5066C8", ws=0.38, fill=140, fill_c="#7F96FF", lamps=260, hor="#FFC88E", zen="#4A66C4", cloud="#FFD9B8", sky=1.25,
                  fog=0.009, fog_c="#FFCFA0", tint=(1.0, 0.95, 0.89), sundisk=(-78, 120, 26)),
    "storm": dict(sun_e=1.5, sun_c="#9FB0FF", sun_q=sunq((0.5, 0.6, -0.5)), wc="#3A4EB8", ws=0.8, fill=520, fill_c="#7088F0", lamps=420, hor="#7D86C8", zen="#1C2468", cloud="#5A5E96", sky=1.0,
                  fog=0.012, fog_c="#9AA6E8", tint=(0.86, 0.9, 1.06), sundisk=(0, 0, -80)),
    "calm":  dict(sun_e=3.4, sun_c="#FFC8A0", sun_q=sunq((0.80, 0.42, -0.30)), wc="#6A70D0", ws=0.5, fill=220, fill_c="#9AA6FF", lamps=220, hor="#F2B8A8", zen="#4A50B0", cloud="#C8B8E0", sky=1.15,
                  fog=0.009, fog_c="#D8C0E0", tint=(0.96, 0.95, 1.0), sundisk=(0, 0, -80)),
    "dawn":  dict(sun_e=5.2, sun_c="#FFB98A", sun_q=sunq((-0.7, 0.55, -0.3)), wc="#F2A8C0", ws=0.8, fill=300, fill_c="#FFC8D8", lamps=60, hor="#FFC79A", zen="#6FA4F2", cloud="#FFE4EE", sky=1.7,
                  fog=0.007, fog_c="#FFD8C8", tint=(1.03, 0.98, 0.95), sundisk=(82, 118, 22)),
}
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
def petals(n=420):
    bm = bmesh.new()
    for i in range(n):
        c0 = Vector((RND.uniform(-14, 14), RND.uniform(-6, 16), RND.uniform(0, 9)))
        for dz in (0, 9):
            a = RND.uniform(0, 6.28); t = RND.uniform(-1, 1); sz = RND.uniform(0.03, 0.06)
            v = [Vector((math.cos(a) * sz, math.sin(a) * sz, t * sz)), Vector((-math.sin(a) * sz, math.cos(a) * sz, -t * sz)), Vector((-math.cos(a) * sz, -math.sin(a) * sz, t * sz * 0.5))]
            bm.faces.new([bm.verts.new(c0 + Vector((0, 0, dz)) + p) for p in v])
    o = no_shadow(mesh_obj("petals", bm)); mm = mat_flat("petalM", srgb("#FFC2D6"), 0.8, emit=0.9); mm.use_backface_culling = False; o.data.materials.append(mm)
    key(o, "location", 0, 0.0, 2); key(o, "location", 420, -9.0, 2); key(o, "location", 0, 0.0, 0); key(o, "location", 420, 1.2, 0)
    set_interp(o, "location", "LINEAR")
    for fc in fcurves_of(o):
        if fc.data_path == "location": fc.modifiers.new("CYCLES")
    return o
PETALS = petals()
def shake(obj, s, f0, f1, amp, idx=(0, 1), step=2):
    """jitter keys for the quake (linear, every other frame)"""
    base = [obj.location[i] for i in range(3)]
    for f in range(f0, f1 + 1, step):
        k = 1.0 if f < f1 - 6 else max(0.0, (f1 - f) / 6)
        for i in idx:
            key(obj, "location", G(s, f), base[i] + RND.uniform(-amp, amp) * k, i)
    for i in idx: key(obj, "location", G(s, f1 + step), base[i], i)
