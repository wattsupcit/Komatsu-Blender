"""Test sound: thunder, wind rumble, splashes."""
import os, sys
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(J, '..', '..', 'kit', 'engine'))
import sfx
t = sfx.Track(10)
t.put(1.4, sfx.S['rumble'](6.2, 1.0, 1.2), .25)
for s in (70, 112, 186): t.put(s/30, sfx.S['crash'](), .5)
for s in (112, 168, 198): t.put(s/30, sfx.S['whoosh'](), .4)
t.put(236/30, sfx.S['pop'](), .5); t.put(8.4, sfx.S['ding'](), .25)
t.save(f'{J}/mix_raw.wav')
