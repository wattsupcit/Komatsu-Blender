"""Rick's synth sounds (no files needed): thud, clack, whoosh, pop, ding, crack, crash, rumble.

s = sfx.Track(seconds); s.put(4.9, sfx.S['crack'](), .5); s.save('jobs/<slug>/sfx.wav')
"""
import os, wave
import numpy as np

SR = 44100
S = {}
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ricks', 'kit', 'sfx.py')).read()
exec(_src[:_src.index('def creak')], S)
S['SR'] = SR

class Track:
    def __init__(self, seconds): self.a = np.zeros(int(SR*seconds))
    def put(self, t, x, gain=1.0):
        i = int(t*SR); x = x[:max(0, len(self.a) - i)]; self.a[i:i+len(x)] += x*gain
    def save(self, path, peak=.8):
        a = self.a*peak/max(np.abs(self.a).max(), 1e-9)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
