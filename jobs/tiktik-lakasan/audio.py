"""Synthesises music.wav + sfx.wav and mixes them under voice.mp3 -> mix_raw.wav (needs numpy, ffmpeg)."""
import os, subprocess, sys, wave
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; N = int(973/30*SR)
rng = np.random.default_rng(5)
music, sfx = np.zeros(N), np.zeros(N)
def add(buf, t, x, g=1.0):
    i = int(t*SR); j = min(N, i+len(x))
    if i < N: buf[i:j] += g*x[:j-i]
def T(d): return np.arange(int(d*SR))/SR
def tone(f, d, decay, harm=(1, .35, .15)):
    t = T(d); x = sum(a*np.sin(2*np.pi*f*(k+1)*t) for k, a in enumerate(harm))
    return x*np.exp(-t*decay)*np.minimum(1, t/.005)
def sweep(f0, f1, d, decay=3):
    t = T(d); ph = 2*np.pi*np.cumsum(np.linspace(f0, f1, len(t)))/SR
    return np.sin(ph)*np.exp(-t*decay)*np.minimum(1, t/.01)*np.minimum(1, (d-t)/.03)
def noise(d, decay, smooth=1):
    x = rng.standard_normal(int(d*SR))
    if smooth > 1: x = np.convolve(x, np.ones(smooth)/smooth, 'same')*smooth**.5
    return x*np.exp(-T(d)*decay)*.35
def tik(f=2100): return noise(.07, 90)*1.4 + tone(f, .07, 70, (1,))*.8
note = lambda m: 440*2**((m-69)/12)

# music: sneaky pizzicato (A minor), stops for the silence, comes back cheeky (C major)
beat = 60/104
for i in range(int(19.4/(beat/2))):
    t = i*beat/2; bar = [45, 45, 41, 40][(i//8) % 4]
    if i % 2 == 0: add(music, t, tone(note(bar + (7 if i % 8 == 4 else 0)), .4, 11), .7)
    if i % 8 in (3, 5, 6): add(music, t, tone(note([69, 72, 76, 71][(i//8) % 4] + (i % 8 == 6)*2), .3, 14, (1, .15)), .35)
for i in range(int((31.3-23.7)/(beat/2))):
    t = 23.7 + i*beat/2; bar = [48, 43, 45, 41][(i//8) % 4]
    if i % 2 == 0: add(music, t, tone(note(bar + (7 if i % 4 == 2 else 0)), .35, 12), .65)
    else: add(music, t, tone(note(bar+28), .2, 20, (1, .1)), .25)
for k, m in enumerate((72, 76, 79, 84)): add(music, 31.45 + k*.11, tone(note(m), .5, 8), .6)

# crickets until "tapos...", then nothing
def chirp(): 
    x = np.concatenate([np.concatenate([tone(4300, .018, 30, (1,)), np.zeros(int(.016*SR))]) for _ in range(4)]); return x
t = .1
while t < 19.1:
    add(sfx, t, chirp(), .022); t += .46 + rng.uniform(-.06, .1)
t = 24.0
while t < 30.2:
    add(sfx, t, chirp(), .016); t += .55 + rng.uniform(-.05, .1)
for i, t in enumerate((3.47, 3.76, 4.04)): add(sfx, t, tik(1900 + 200*i), .9); add(sfx, t, sweep(180, 90, .16, 18), .5)
add(sfx, 8.22, noise(.16, 25, 6), .8); add(sfx, 8.3, sweep(300, 520, .28, 5), .12)      # shutters
for t, g in ((13.83, .22), (14.55, .2), (16.0, .13), (17.4, .09), (18.5, .06)): add(sfx, t, tik(2600), g)
add(sfx, 15.12, sweep(400, 900, .2, 6), .25)                                           # gasp
add(sfx, 21.2, sweep(60, 95, 1.6, .2)*np.linspace(0, 1, int(1.6*SR)), .35)              # creeping rumble
add(sfx, 22.6, sweep(140, 60, .22, 16), .9); add(sfx, 22.62, sweep(250, 620, .3, 6), .3) # tap + jolt
add(sfx, 28.47, noise(.6, 3, 30)*np.sin(np.pi*T(.6)/.6), .25); add(sfx, 29.13, sweep(500, 1100, .12, 12), .45)
add(sfx, 30.36, noise(.14, 30, 4), .7)                                                  # Lola bursts out
for k in range(9): add(sfx, 31.45 + k*.075, noise(.05, 80, 3), .7 - k*.05)              # running feet
add(sfx, 31.45, sweep(350, 1200, .5, 2), .28); add(sfx, 31.87, sweep(500, 760, .3, 7), .3)

for name, x in (('music', music), ('sfx', sfx)):
    x = x/max(1e-9, np.abs(x).max())*.8
    with wave.open(f'{H}/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
subprocess.run([sys.executable, f'{H}/../../tools/mix.py', f'{H}/voice.mp3', f'{H}/music.wav', f'{H}/sfx.wav', f'{H}/mix_raw.wav'], check=True)
os.remove(f'{H}/music.wav'); os.remove(f'{H}/sfx.wav')
