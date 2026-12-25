"""Framing rule: characters and props inside x 108..972, y 192..1536. Reports every frame that breaks it
(walk-ins before frame 24 are allowed; moving props such as dirt and smoke are listed too)."""
import story
from PIL import Image
box = {}
def bbox(n):
    if n not in box: box[n] = Image.open(f'{story.ART}/{n}.png').getbbox()
    return box[n]
bad = {}
for f in range(story.TOTAL):
    _, (cx, dist, cz), sprites, _ = story.state(f)
    for slot, img, (x, y, z), s, (ax, ay), rot in sprites:
        if not bbox(img): continue
        p = story.FOCAL/(dist+y); u = 540+(x-cx)*p; v = 960-(z-cz)*p-story.FOCAL*story.TILT; sc = s*p
        if sc < .02: continue
        b = bbox(img); r = (u+(b[0]-ax)*sc, v+(b[1]-ay)*sc, u+(b[2]-ax)*sc, v+(b[3]-ay)*sc)
        over = max(108-r[0], r[2]-972, 192-r[1], r[3]-1536)
        if over > 4 and not (f < 24 and slot.startswith('jepoy')):
            cur = bad.setdefault((slot, next(i for i, a in enumerate(story.SHOTS[1:]) if f < a)), [f, f, 0, None])
            cur[1] = f
            if over > cur[2]: cur[2] = over; cur[3] = tuple(int(a) for a in r)
for k, v in sorted(bad.items(), key=lambda kv: kv[1][0]): print(k, 'frames %d-%d over by %.0f px box %s' % tuple(v))
print('problems:', len(bad))
