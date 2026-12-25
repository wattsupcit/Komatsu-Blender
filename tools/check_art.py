"""python3 tools/check_art.py <job>
Fails if visible pixels touch the edge of any picture in jobs/<job>/art (it would render as a flat cut).
Pieces meant to be flush go in jobs/<job>/art/flush.txt, one per line: <path under art> <sides>, e.g. p/grass.png bottom"""
import os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# jobs made before this check (2026-12-25)
OLD = {'acting-test', 'arm-fix', 'camera-test', 'camera-test-2', 'camera-test-3', 'camera-test-4', 'pasko-sample',
       'pustiso-ni-lola', 'rig-test', 'tabi-tabi-po', 'talk-test', 'tiktik-lakasan', 'walk-fix'}

def check(job):
    art = os.path.join(ROOT, 'jobs', job, 'art')
    flush, bad = {}, []
    if os.path.exists(f'{art}/flush.txt'):
        for line in open(f'{art}/flush.txt'):
            if line.strip(): name, *sides = line.split(); flush[name] = sides
    for d, _, files in os.walk(art):
        for n in sorted(files):
            if not n.lower().endswith('.png'): continue
            p = os.path.join(d, n); rel = os.path.relpath(p, art).replace(os.sep, '/')
            im = Image.open(p).convert('RGBA'); a = im.getchannel('A'); w, h = im.size
            if a.getextrema()[0] == 255: continue   # fully solid picture (a texture or backdrop)
            boxes = {'top': (0, 0, w, 1), 'bottom': (0, h-1, w, h), 'left': (0, 0, 1, h), 'right': (w-1, 0, w, h)}
            hit = [s for s, b in boxes.items() if a.crop(b).getextrema()[1] > 8 and s not in flush.get(rel, [])]
            if hit: bad.append(f'{rel}: touches {", ".join(hit)}')
    return bad

def require(job):
    if job in OLD: return
    bad = check(job)
    if bad: sys.exit('CUT EDGES, add padding to these pictures:\n  ' + '\n  '.join(bad))

if __name__ == '__main__':
    bad = check(sys.argv[1]); print('\n'.join(bad) or 'no cut edges'); sys.exit(1 if bad else 0)
