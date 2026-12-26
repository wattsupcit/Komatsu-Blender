"""voice + soft videoke tune + effects -> mix_raw.wav (the Colab render uses it as is)"""
import os, sys, subprocess, wave
import numpy as np
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(J, '../../kit/engine'))
import sfx
SR = sfx.SR; S = sfx.S
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{J}/voice.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
voice = np.frombuffer(raw, np.float32).astype(float); voice /= np.abs(voice).max()
fx = sfx.Track(len(voice)/SR)
def tone(hz, d):
    t = np.arange(int(SR*d))/SR
    return np.sin(2*np.pi*hz*t + .6*np.sin(2*np.pi*5.5*t)) * np.minimum(1, t*30) * np.minimum(1, (d-t)*12)
def tune(t0, t1, gain):
    notes, t, i = (392, 440, 523, 440, 587, 523, 440, 392), t0, 0
    while t < t1 - .3: fx.put(t, tone(notes[i % 8], .3), gain); t += .3; i += 1
tune(4.4, 8.4, .07); tune(30.0, 31.7, .06)
def pop(t, g=.25): t_ = np.arange(int(SR*.12))/SR; fx.put(t, np.sin(2*np.pi*(500+2500*t_)*t_)*np.exp(-t_*25), g)
for n, t, g in (('whoosh', 4.25, .18), ('whoosh', 8.35, .18), ('whoosh', 12.1, .2), ('thud', 12.55, .35), ('crack', 13.05, .3), ('whoosh', 20.1, .2), ('thud', 25.0, .4), ('thud', 26.5, .25), ('whoosh', 28.3, .2), ('crash', 29.85, .25)):
    if n in S: x = np.asarray(S[n](), float); fx.put(t, x/max(1e-9, np.abs(x).max()), g)
for t in (2.7, 9.85, 17.9, 21.0, 21.35, 27.2): pop(t)
for k in range(14): pop(18.6 + k*.1, .07)
m = voice*.9 + fx.a[:len(voice)]*.8
m /= max(1, np.abs(m).max()/.95)
with wave.open(f'{J}/mix_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype(np.int16).tobytes())
print(sorted(S.keys())[:30], len(m)/SR)
