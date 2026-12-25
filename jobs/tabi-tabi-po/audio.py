"""Original music and sound effects -> music.wav, sfx.wav (48 kHz mono)."""
import numpy as np, wave, os
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 1194/30
rng = np.random.default_rng(5)
def T(d): return np.arange(int(d*SR))/SR
def env(t, a=.005, k=8): return np.minimum(1, t/a)*np.exp(-t*k)
def tone(f, d, k=8, harm=(1, .35, .15)):
    t = T(d); return sum(h*np.sin(2*np.pi*f*(i+1)*t) for i, h in enumerate(harm))*env(t, k=k)
def sweep(f0, f1, d, k=4):
    t = T(d); ph = 2*np.pi*np.cumsum(np.linspace(f0, f1, len(t)))/SR; return np.sin(ph)*env(t, k=k)
def noise(d, k, smooth):
    t = T(d); n = np.convolve(rng.standard_normal(len(t)), np.ones(smooth)/smooth, 'same'); return n*env(t, k=k)
def save(name, x):
    x = x/max(1e-9, np.abs(x).max())*.8
    with wave.open(f'{H}/{name}', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def put(buf, x, at, g=1.0):
    i = int(at*SR); n = min(len(x), len(buf)-i)
    if n > 0: buf[i:i+n] += g*x[:n]

s = np.zeros(int(DUR*SR)); F = lambda f: f/30
def whoosh(): t = T(.35); return noise(.35, 0, 24)*np.sin(np.pi*t/.35)**2
def boing(): t = T(.5); return np.sin(2*np.pi*(180*t + 60*np.sin(2*np.pi*9*t)/(2*np.pi*9)*4))*env(t, k=6)
def chaching(): x = tone(1318, .45, 9); y = tone(1975, .45, 8); x[int(.07*SR):] += y[:-int(.07*SR)]; return x
def thud(): return sweep(150, 45, .35, 9) + .8*noise(.35, 18, 12)
def poof(): return noise(.5, 7, 40)*3 + .4*sweep(300, 900, .5, 9)
put(s, whoosh(), 0, .8); put(s, tone(880, .25, 14), F(57), .6); put(s, whoosh(), F(131), .7); put(s, thud(), F(138), 1.3)
put(s, poof(), F(234), 1.0); put(s, sweep(250, 950, .35, 5), F(245), .5); put(s, sweep(900, 300, .25, 8), F(256), .5)
put(s, sweep(90, 60, .6, 4) + noise(.6, 8, 30), F(298), 1.0); put(s, whoosh(), F(446), .5)
put(s, noise(.3, 12, 3), F(508), .5)
for f in (553, 610, 666): put(s, chaching(), F(f), .55)
put(s, chaching(), F(708), .8); put(s, thud(), F(708), .6)
put(s, sweep(1100, 500, .3, 7), F(745), .5)
put(s, tone(65, 2.3, 1.2, (1, .6, .5, .3)), F(833), .8)                       # menace drone
for i, fr in enumerate((2300, 2700, 2500)): put(s, sweep(fr, fr*1.35, .09, 12), F(918)+i*.13, .35)   # birds
put(s, boing(), F(948), 1.2); put(s, thud(), F(977), 1.0)
for i, f0 in enumerate((392, 370, 349)): put(s, tone(f0, .28 if i < 2 else .55, 5, (1, .5, .3)), 34.0+i*.22, .35)
put(s, chaching(), F(1134), .7); put(s, tone(1046, .5, 7), 39.55, .4)
save('sfx.wav', s)

# music: light plucked bounce in C, thins out for the menace beat
m = np.zeros(int(DUR*SR)); beat = 60/104
chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
i = 0; t = 0.0
while t < DUR-.3:
    c = chords[(i//4) % 4]; quiet = 27.7 < t < 30.4
    if not quiet:
        put(m, tone(c[0]/2, .45, 7, (1, .25)), t, .9 if i % 2 == 0 else .5)
        for j, n in enumerate((c[(i) % 3]*2, c[(i+2) % 3]*2)): put(m, tone(n, .3, 12), t+j*beat/2, .35)
        put(m, noise(.05, 70, 2), t+beat/2, .12)
    t += beat; i += 1
save('music.wav', m); print('audio ok')
