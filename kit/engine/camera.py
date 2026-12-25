"""Ricks-style camera: slow push in every beat, fast whips between beats, punch-ins, shake.

c = Camera(BEATS, SHAKES, total=TOTAL, ox=0); in pose(f): c.apply(cam, f)   (cam = sets.stage())
BEATS:  (start frame, whip frames, (x, distance, height) at start, same at end of beat, roll degrees)
SHAKES: (start frame, strength, frames)
"""
import math, random

def smooth(u): return u*u*u*(u*(u*6-15)+10)
def mix(a, b, u): return tuple(x+(y-x)*u for x, y in zip(a, b))

class Camera:
    def __init__(self, beats, shakes=(), total=0, ox=0.0, tilt=1.0):
        self.beats, self.shakes, self.total, self.ox, self.tilt = beats, shakes, total, ox, tilt

    def held(self, k, f):
        start, _, a, b, roll = self.beats[k]
        end = self.beats[k+1][0]-self.beats[k+1][1] if k+1 < len(self.beats) else self.total
        u = max(0.0, min(1.0, (f-start)/max(1, end-start)))
        return mix(a, b, u), roll

    def state(self, f):
        """-> (x, distance, height, roll), plain Python for framing checks"""
        k = max(i for i, b in enumerate(self.beats) if i == 0 or f >= b[0]-b[1])
        start, w, a, _, roll = self.beats[k]
        if k and f < start:                        # whip into beat k
            prev, proll = self.held(k-1, start-w); u = smooth((f-(start-w))/w)
            pos, roll = mix(prev, a, u), proll+(roll-proll)*u
        else: pos, roll = self.held(k, f)
        x, d, z = pos
        for f0, amp, n in self.shakes:
            if f0 <= f < f0+n:
                r = random.Random(f); s = amp*(1-(f-f0)/n)**1.5
                x += r.uniform(-s, s); z += r.uniform(-s, s)
        return x, d, z, roll

    def apply(self, cam, f):
        x, d, z, roll = self.state(f)
        cam.location = (self.ox+x, -d, z); cam.rotation_euler = (math.radians(90-self.tilt), math.radians(roll), 0)
