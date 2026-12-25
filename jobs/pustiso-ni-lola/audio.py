"""Original music and sound effects -> music.wav, sfx.wav (48 kHz mono), and loud.json for lip sync."""
import numpy as np, wave, os, json, subprocess
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; TOTAL = 1909; DUR = TOTAL/30
rng = np.random.default_rng(7)
v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/voice.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
n = SR//30; r = np.array([np.sqrt(np.mean(v[i*n:(i+1)*n]**2)) if i*n < len(v) else 0 for i in range(TOTAL)])
json.dump([int(x > .018) for x in r], open(f'{H}/loud.json', 'w'))

def T(d): return np.arange(int(d*SR))/SR
def env(t, a=.005, k=8): return np.minimum(1, t/a)*np.exp(-t*k)
def tone(f, d, k=8, harm=(1, .35, .15)):
    t = T(d); return sum(h*np.sin(2*np.pi*f*(i+1)*t) for i, h in enumerate(harm))*env(t, k=k)
def sweep(f0, f1, d, k=4):
    t = T(d); return np.sin(2*np.pi*np.cumsum(np.linspace(f0, f1, len(t)))/SR)*env(t, k=k)
def noise(d, k, smooth):
    t = T(d); return np.convolve(rng.standard_normal(len(t)), np.ones(smooth)/smooth, 'same')*env(t, k=k)
def whoosh(d=.35): t = T(d); return np.convolve(rng.standard_normal(len(t)), np.ones(24)/24, 'same')*np.sin(np.pi*t/d)**2*3
def put(buf, x, at, g=1.0):
    i = int(at*SR); m = min(len(x), len(buf)-i)
    if m > 0: buf[i:i+m] += g*x[:m]
def save(name, x):
    x = x/max(1e-9, np.abs(x).max())*.8
    with wave.open(f'{H}/{name}', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
F = lambda f: f/30
def ding(f=1318): x = tone(f, .5, 8); y = tone(f*1.5, .5, 7); x[int(.07*SR):] += y[:-int(.07*SR)]; return x
def thud(): return sweep(150, 45, .35, 9) + .8*noise(.35, 18, 12)
def pop(): return sweep(400, 900, .12, 14)
def step(): return noise(.09, 45, 20)*2 + .3*sweep(140, 70, .09, 30)

s = np.zeros(int(DUR*SR))
for a, b, gap in ((0, 48, 12), (240, 270, 10), (318, 346, 10), (474, 546, 9), (568, 648, 6), (1736, 1794, 18)):
    for f in range(a, b, gap): put(s, step(), F(f), .35 if a != 1736 else .18)
for t in (.7, 1.5): put(s, ding(2093), t, .18)
put(s, ding(1760), F(62), .35); put(s, ding(2349), F(100), .4)
put(s, whoosh(.3), F(136), .5); put(s, ding(1318), F(148), .7); put(s, ding(1760), F(154), .7); put(s, ding(2093), F(160), .6)
put(s, sweep(900, 300, .3, 7), F(197), .4); put(s, thud(), F(212), .8)
put(s, whoosh(.25), F(278), .7)
put(s, whoosh(.5), F(299), 1.0); put(s, sweep(90, 420, .6, 3) + noise(.6, 5, 30)*2, F(301), 1.0)
t = T(F(1726-302)); cr = np.convolve(rng.standard_normal(len(t)), np.ones(10)/10, 'same')*(rng.random(len(t)) > .9985).astype(float)
cr = np.convolve(cr, np.exp(-np.arange(400)/60), 'same'); put(s, cr/max(1e-9, np.abs(cr).max()), F(302), .14)   # fire crackle
put(s, whoosh(.45), F(546), .5); put(s, whoosh(.6), F(604), 1.0); put(s, thud(), F(650), .5)
put(s, sweep(500, 260, .3, 6), F(668), .3)
for i in range(16): put(s, noise(.05, 80, 2), F(766+i*2.2), .25)
put(s, sweep(700, 250, .4, 6), F(815), .35)
for f in (852, 865, 878): put(s, whoosh(.3), F(f), .7)
put(s, ding(1568), F(892), .5); put(s, ding(1046), F(954), .4); put(s, pop(), F(993), .5)
put(s, sweep(420, 180, .45, 4), F(1015), .3)
for i in range(10): put(s, tone(523*2**(i/12), .12, 18), F(1152+i*5), .22)                       # rising reveal
for f_ in (523, 659, 784, 1046): put(s, tone(f_, 1.3, 2.2, (1, .5, .3, .2)), F(1206), .45)
put(s, thud(), F(1206), .9)
put(s, whoosh(.5), F(1256), .7); put(s, pop(), F(1286), 1.0); put(s, ding(2093), F(1292), .5)
for a in (1412, 1440, 1500, 1524, 1548, 1574, 1600, 1624, 1650, 1676, 1700): put(s, pop(), F(a), .35)
for f in (1572, 1601):
    for i in range(4): put(s, noise(.03, 120, 2) + tone(1200, .03, 90), F(f+i*4), .4)
put(s, ding(660), F(1601), .25)
for i, (a, b) in enumerate(((600, 850), (850, 1250), (1250, 950))): put(s, sweep(a, b, .28 if i < 2 else .55, 3), F(1694)+i*.3, .35)   # rooster
for i, fr in enumerate((2300, 2700, 2500, 2900)): put(s, sweep(fr, fr*1.35, .09, 12), F(1712)+i*.16, .25)
put(s, whoosh(.4), F(1806), .8); put(s, sweep(250, 1100, .25, 8), F(1806), .6); put(s, thud(), F(1834), .35)
put(s, pop(), F(1851), .5)
for i, f_ in enumerate((784, 659, 523)): put(s, tone(f_, .5, 6), F(1897)+i*.1, .2)
save('sfx.wav', s)

m = np.zeros(int(DUR*SR))
def bounce(t0, t1, bpm, chords, g=1.0):
    beat = 60/bpm; i = 0; t = t0
    while t < t1-.1:
        c = chords[(i//4) % len(chords)]
        put(m, tone(c[0]/2, .45, 7, (1, .25)), t, g*(.9 if i % 2 == 0 else .5))
        for j, note in enumerate((c[i % 3]*2, c[(i+2) % 3]*2)): put(m, tone(note, .3, 12), t+j*beat/2, g*.3)
        put(m, noise(.05, 70, 2), t+beat/2, g*.1); t += beat; i += 1
sneaky = [(220, 261.6, 329.6), (207.7, 261.6, 329.6), (174.6, 220, 261.6), (164.8, 207.7, 246.9)]
funny = [(261.6, 329.6, 392), (220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7)]
bounce(0, F(296), 92, sneaky, .8); bounce(F(302), F(474), 84, sneaky, .7); bounce(F(474), F(656), 152, sneaky, 1.0)
bounce(F(660), F(1146), 100, sneaky, .75); bounce(F(1290), F(1726), 118, funny, .9); bounce(F(1726), F(1800), 64, sneaky, .5)
bounce(F(1862), DUR, 96, funny, .7)
for f in (20, 50, 80, 110): 
    for i in range(3): put(m, tone(4200, .05, 40, (1,)), F(f)+i*.07, .07)        # crickets
put(m, tone(55, F(474-302), .5, (1, .6, .4)), F(302), .35)
save('music.wav', m); print('audio ok', sum(r > .018))
