"""Full video finish: join chunks (one continuous take), bloom/grade, word captions from the narration, voice + music + SFX mix."""
import sys, subprocess, numpy as np, cv2, math, wave, glob
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/full'); from words import W as WORDS
R, OUT = sys.argv[1], sys.argv[2]
W_, H_, FPS = 1080, 1920, 30; TOTAL = 1150
chunks = sorted(glob.glob(f'{R}/ch*_f*.mp4'))
print(chunks)
# chunk a covers frames a..b; read in order, keep frames 0..TOTAL-1
def frames():
    for c in chunks:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', c, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        while True:
            b = p.stdout.read(W_ * H_ * 3)
            if len(b) < W_ * H_ * 3: break
            yield np.frombuffer(b, np.uint8).reshape(H_, W_, 3)
        p.wait()
# ---- captions: 1-2 words per card, timed to the narration
chunks_w = []; cur = []
for w, a, b in WORDS:
    if cur and (len(cur) == 2 or len(' '.join(x[0] for x in cur)) + len(w) > 13 or cur[-1][0][-1] in '.,!”?'):
        chunks_w.append(cur); cur = []
    cur.append((w, a, b))
chunks_w.append(cur)
CAPS = [(' '.join(x[0] for x in c), c[0][1]) for c in chunks_w]
CAPS = [(t, a, CAPS[i + 1][1] if i + 1 < len(CAPS) else a + 0.9) for i, (t, a) in enumerate(CAPS)]
F = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'; font = ImageFont.truetype(F, 74); font.set_variation_by_name('ExtraBold')
cache = {}
def cap_img(txt):
    if txt not in cache:
        im = Image.new('RGBA', (W_, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((W_ // 2 + 4, 94), txt, font=font, fill=(20, 12, 24, 150), anchor='mm', stroke_width=9, stroke_fill=(20, 12, 24, 150))
        im = Image.fromarray(cv2.GaussianBlur(np.asarray(im), (9, 9), 0)); d = ImageDraw.Draw(im)
        d.text((W_ // 2, 90), txt, font=font, fill='white', anchor='mm', stroke_width=8, stroke_fill='#1E1424')
        a = np.asarray(im).astype(np.float32); cache[txt] = (a[..., :3], a[..., 3:] / 255)
    return cache[txt]
def caption(fr, t):
    for txt, a, b in CAPS:
        if a <= t < b:
            lf = (t - a) * FPS; sc = 1.0 + 0.18 * max(0, 1 - lf / 4) ** 2
            rgb, al = cap_img(txt)
            if sc != 1.0:
                Mx = np.array([[sc, 0, (1 - sc) * W_ / 2], [0, sc, (1 - sc) * 90]], np.float32)
                rgb = cv2.warpAffine(rgb, Mx, (W_, 180)); al = cv2.warpAffine(al, Mx, (W_, 180))[..., None]
            y0 = int(H_ * 0.70) - 90; fr[y0:y0 + 180] = fr[y0:y0 + 180] * (1 - al) + rgb * al
            break
    return fr
yy, xx = np.mgrid[0:H_, 0:W_]; VIG = (1 - 0.2 * (((xx - W_ / 2) / (W_ / 2)) ** 2 * 0.6 + ((yy - H_ / 2) / (H_ / 2)) ** 2 * 0.5)).astype(np.float32)[..., None]
x = np.linspace(0, 1, 256); x2 = x ** 0.95; LUT = np.clip(255 * (x2 + 0.05 * (x2 - 0.5) * (1 - abs(2 * x2 - 1)) * 2), 0, 255)
def grade(fr):
    small = cv2.resize(fr, (W_ // 4, H_ // 4)); hi = np.clip(small - 185, 0, 255) * 1.3
    bloom = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 9) + cv2.GaussianBlur(hi, (0, 0), 24), (W_, H_))
    fr = (fr + bloom * 0.35 - 128) * 1.06 + 128
    fr = np.interp(np.clip(fr, 0, 255), np.arange(256), LUT)
    g = fr.mean(axis=2, keepdims=True); fr = g + (fr - g) * 1.12
    return np.clip(fr * VIG, 0, 255)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '/home/claude/full/silent.mp4'], stdin=subprocess.PIPE)
n = 0
for fr in frames():
    if n >= TOTAL: break
    out = caption(grade(fr.astype(np.float32)), n / FPS)
    enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); assert enc.wait() == 0; print('video frames', n)
# ================================================================ sound effects (numpy) placed on the story frames
SR = 44100; N = int(TOTAL / FPS * SR) + SR; rng = np.random.default_rng(5)
def T(f): return int(f / FPS * SR)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
sfx = np.zeros(N); amb = np.zeros(N)
def put(buf, f, x, g=1.0):
    i = T(f); n_ = min(len(x), N - i); buf[i:i + n_] += x[:n_] * g
t = np.arange(N) / SR; noise = rng.standard_normal(N)
storm = np.ones(N); storm[T(900):T(1080)] = 0.15
storm = lp(storm, int(SR * 0.8))
amb += (lp(noise, 60) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t)) * 2.0 + (noise - lp(noise, 6)) * 0.35 + lp(rng.standard_normal(N), 140) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.33 * t) ** 8) * 4) * storm
def thunder(d=3.0):
    n_ = int(d * SR); x_ = lp(rng.standard_normal(n_), 90) * 6; e = env(n_, 0.01, 0.9) + 0.6 * env(n_, 0.3, 1.1) * (np.arange(n_) > SR * 0.25)
    return x_ * e + (rng.standard_normal(n_) - lp(rng.standard_normal(n_), 3)) * env(n_, 0.001, 0.05) * 1.5
def crash(d=1.6):
    n_ = int(d * SR); return (lp(rng.standard_normal(n_), 8) * 1.4 + lp(rng.standard_normal(n_), 40) * 3) * env(n_, 0.02, 0.45)
def roar(d=4.0):
    n_ = int(d * SR); tt = np.arange(n_) / SR; return lp(rng.standard_normal(n_), 30) * 4 * np.minimum(1, tt / 1.5) * np.minimum(1, (d - tt) / 0.8)
def glug(d=0.12, f0=140):
    n_ = int(d * SR); tt = np.arange(n_) / SR; f = f0 * (1 + 2.5 * tt / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
def splash(d=0.5):
    n_ = int(d * SR); return (rng.standard_normal(n_) - lp(rng.standard_normal(n_), 4)) * env(n_, 0.003, 0.12) * 1.2 + lp(rng.standard_normal(n_), 20) * env(n_, 0.01, 0.2) * 2
def whoosh(d=0.6):
    n_ = int(d * SR); return lp(rng.standard_normal(n_), 12) * np.sin(np.pi * np.arange(n_) / n_) ** 2 * 3.0
def pop(f0=880):
    n_ = int(0.18 * SR); tt = np.arange(n_) / SR; return np.sin(2 * np.pi * f0 * tt * (1 + 0.6 * np.exp(-tt * 30))) * env(n_, 0.002, 0.05)
def creak(d=0.8):
    n_ = int(d * SR); tt = np.arange(n_) / SR; f = 90 + 40 * np.sin(2 * np.pi * 3 * tt)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 * lp(np.abs(rng.standard_normal(n_)), 200) * np.sin(np.pi * tt / d)
def rip(d=0.5):
    n_ = int(d * SR); return (rng.standard_normal(n_) * (np.sin(2 * np.pi * 40 * np.arange(n_) / SR) > 0)) * env(n_, 0.01, 0.2) * 1.5
def laugh():
    out = np.zeros(int(1.2 * SR))
    for k in range(5):
        n_ = int(0.14 * SR); tt = np.arange(n_) / SR; f = 260 - k * 12
        x_ = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 2 * f * tt)) * np.sin(np.pi * tt / 0.14) * (lp(rng.standard_normal(n_), 3) * 0.3 + 1)
        i = int(k * 0.2 * SR); out[i:i + n_] += x_
    return out
for f, x_, g in ((0, crash(), 1.0), (1, thunder(), 0.9), (160, thunder(2.4), 0.5), (636, thunder(), 1.0), (700, thunder(2.4), 0.7), (1112, thunder(2.4), 0.6)):
    put(sfx, f, x_, g)
for a_, b_ in ((14, 200), (492, 1000)):
    for f in range(a_, b_, 7): put(sfx, f, glug(f0=120 + 40 * ((f // 7) % 3)), 0.3)
for f in (14, 30, 500, 516, 532): put(sfx, f, splash(), 0.55)
for f, d in ((95, 1.0), (240, 0.9), (430, 0.6), (510, 0.6), (600, 1.0), (770, 0.9), (865, 0.6), (930, 0.9), (1065, 0.6)):
    put(sfx, f - 8, whoosh(d), 0.6)
put(sfx, 580, roar(4.5), 0.9)
for k in range(5): put(sfx, 690 + k * 4, crash(1.2), 0.8)
for k in range(3): put(sfx, 702 + k * 6, rip(), 0.7)
put(sfx, 710, creak(1.2), 0.6); put(sfx, 765, creak(0.9), 0.4)
put(sfx, 520, laugh(), 0.6)
for f in range(-30, 690, 30): put(sfx, max(0, f), splash(0.35), 0.18)        # oars dipping
put(sfx, 330, pop(990), 0.4); put(sfx, 472, pop(880), 0.5); put(sfx, 490, pop(1320), 0.4); put(sfx, 740, pop(700), 0.5)
put(sfx, 896, pop(1320), 0.35); put(sfx, 1040, pop(990), 0.5); put(sfx, 1052, pop(1320), 0.4); put(sfx, 1108, pop(880), 0.4)
def norm(x_): return x_ / (np.abs(x_).max() + 1e-9)
def save(name, x_):
    with wave.open(name, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((norm(x_[:T(TOTAL)]) * 0.9 * 32767).astype(np.int16).tobytes())
save('/home/claude/full/sfx.wav', norm(sfx) * 0.85 + norm(amb) * 0.4)
# voice +3 dB, music -6.5 dB with 0.7 s fade, effects -13 dB, then loudness to -14 LUFS
dur = TOTAL / FPS
fc = (f'[1:a]aresample=44100,volume=3dB,apad=whole_dur={dur}[v];'
      f'[2:a]aresample=44100,volume=-6.5dB,afade=t=out:st={dur - 0.7:.2f}:d=0.7,apad=whole_dur={dur}[m];'
      f'[3:a]aresample=44100,volume=-13dB[s];'
      f'[v][m][s]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-11.9:TP=-1.2:LRA=11[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/home/claude/full/silent.mp4', '-i', '/home/claude/full/voice.mp3', '-i', '/home/claude/full/music.mp3', '-i', '/home/claude/full/sfx.wav',
                '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{dur:.3f}', '-movflags', '+faststart', OUT], check=True)
print('done', OUT, len(CAPS), 'caption cards')
