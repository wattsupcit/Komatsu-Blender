"""Flat PIL approximation of story.py (same camera maths, same art) for picture sheets when bpy is not available.
python3 preview.py 30,150 out_dir        NOT a Blender render: the set is painted flat."""
import math, os, sys
from PIL import Image, ImageDraw
import story, world
W, H = 1080, 1920
INK = (35, 20, 15)
_img = {}
def load(n):
    if n not in _img: _img[n] = Image.open(os.path.join(story.ART, n+'.png')).convert('RGBA')
    return _img[n]

def render(f):
    look, (cx, dist, cz), sprites, _ = story.state(f)
    sky, amb, sun = look
    k = min(1.0, .42 + .58*(amb/.75))                       # dim the set the way the lights would
    def col(c, glow=False):
        rgb = world.C[c]
        if glow or k >= .999: return rgb
        return (int(rgb[0]*k*.9), int(rgb[1]*k*.85), int(rgb[2]*min(1, k*1.1)))
    def pr(x, y, z):
        d = max(.6, dist+y); p = story.FOCAL/d
        return (540+(x-cx)*p, 960-(z-cz)*p-story.FOCAL*story.TILT), p
    im = Image.new('RGB', (W, H), sky); d = ImageDraw.Draw(im)
    hz = 960 - story.FOCAL*story.TILT
    def lw(line, p): return max(0, round(line*p*.8))
    def prim(q):
        if q[0] == 'ball':
            _, (x, y, z), (rx, ry, rz), c, line = q
            (u, v), p = pr(x, y, z)
            d.ellipse([u-rx*p, v-rz*p, u+rx*p, v+rz*p], fill=col(c, c == 'white'), outline=INK if lw(line, p) else None, width=lw(line, p))
        elif q[0] == 'cone':
            _, a, b, r1, r2, c, line, verts = q
            (ua, va), pa = pr(*a); (ub, vb), pb = pr(*b)
            dx, dy = ub-ua, vb-va; n = math.hypot(dx, dy) or 1; nx, ny = -dy/n, dx/n
            pts = [(ua+nx*r1*pa, va+ny*r1*pa), (ub+nx*r2*pb, vb+ny*r2*pb), (ub-nx*r2*pb, vb-ny*r2*pb), (ua-nx*r1*pa, va-ny*r1*pa)]
            d.polygon(pts, fill=col(c))
            if lw(line, pa): d.line(pts+[pts[0]], fill=INK, width=lw(line, pa), joint='curve')
        else:
            _, (x, y, z), (sx, sy, sz), c, line = q
            x0, x1, y0, y1, z0, z1 = x-sx/2, x+sx/2, y-sy/2, y+sy/2, z-sz/2, z+sz/2
            near = max(y0, -dist+1)
            top = [pr(x0, near, z1)[0], pr(x1, near, z1)[0], pr(x1, y1, z1)[0], pr(x0, y1, z1)[0]]
            d.polygon(top, fill=col(c))
            if sz > .2:
                (u0, v0), p = pr(x0, y0, z1); (u1, v1), _ = pr(x1, y0, z0)
                d.rectangle([u0, v0, u1, v1], fill=col(c), outline=INK, width=max(1, lw(line, p)))
    flat = [q for q in world.SET if q[0] == 'box' and q[2][2] <= .2]
    solid = [q for q in world.SET if q not in flat]
    far = [q for q in solid if (q[1][1] >= 23)]
    for q in sorted(far, key=lambda q: -q[1][1]):
        if q[0] == 'ball' and q[3] == 'white': prim(q)
    for q in sorted(far, key=lambda q: -q[1][1]):
        if not (q[0] == 'ball' and q[3] == 'white'): prim(q)
    for q in flat: prim(q)
    items = [(q[1][1] if q[0] != 'cone' else (q[1][1]+q[2][1])/2, 0, i, q) for i, q in enumerate(solid) if q not in far]
    items += [(s[2][1], 1, i, s) for i, s in enumerate(sprites)]
    for y, kind, i, q in sorted(items, key=lambda t: (-t[0], t[1], t[2])):
        if kind == 0: prim(q); continue
        slot, img, pos, s, (ax, ay), rot = q
        (u, v), p = pr(*pos); sc = s*p
        if sc <= .002: continue
        src = load(img); box = src.getbbox()
        if not box: continue
        crop = src.crop(box); w, h = max(1, round(crop.width*sc)), max(1, round(crop.height*sc))
        crop = crop.resize((w, h), Image.LANCZOS)
        left, topy = u+(box[0]-ax)*sc, v+(box[1]-ay)*sc
        if rot:
            big = Image.new('RGBA', (w*2+2, h*2+2)); big.paste(crop, (w//2, h//2))
            big = big.rotate(-rot, Image.BICUBIC, center=(w//2+(u-left), h//2+(v-topy)))
            im.paste(big, (round(left)-w//2, round(topy)-h//2), big)
        else: im.paste(crop, (round(left), round(topy)), crop)
    return im

if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for f in map(int, sys.argv[1].split(',')): render(f).save(f'{out}/f{f:04d}.png')
