"""Rick's effect cards + test sound. Run from the repo root (needs cairosvg, numpy)."""
import io, os, math, wave, cairosvg, numpy as np
J = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.join(J, '..', '..', 'kit', 'ricks', 'kit')
g = {'__name__': 'fx'}
src = open(os.path.join(R_, 'fx.py')).read()
def R(body, name, w=400, h=400, defs=''):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f'{J}/art/{name}.png', scale=1.5)
a, b = src.index('def R('), src.index("R(f'<ellipse")
exec(src[:a].replace('import subprocess, io', '') + src[src.index("R(f'<path d=\"M70,270", b):], {'R': R, 'math': math})
s = open(os.path.join(R_, 'sfx.py')).read()
exec(s[:s.index('def creak')], g)
SR = 44100; N = SR*8; out = np.zeros(N)
def put(t, x, k):
    i = int(t*SR); x = x[:N-i]; out[i:i+len(x)] += x*k
for t in (.1, .5, .9, 1.3, 1.7, 2.1): put(t, g['thud'](90, .08, .5), .3)
put(2.35, g['whoosh'](), .5); put(4.35, g['whoosh'](), .5); put(4.9, g['crack'](), .5); put(4.9, g['thud'](), .8)
put(6.2, g['pop'](), .6); put(6.6, g['ding'](), .3)
out *= .8/np.abs(out).max()
with wave.open(f'{J}/mix_raw.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
