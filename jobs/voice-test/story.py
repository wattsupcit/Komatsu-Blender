"""First voiceover test. Mouths follow the pauses measured in voice.mp3 (no SRT). 8 s."""
import importlib.util, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('base', os.path.join(HERE, '..', 'talk-test', 'story.py'))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)

TOTAL = 240
SCI = [(0.0, .39), (.70, 1.76), (3.14, 3.84)]          # "Uy, ano 'yang niluluto mo?" / "Patikim nga!"
CHEF = [(2.29, 2.76), (4.63, 5.33), (5.72, 6.42)]      # "Ulam." / "Ulam mo 'to." / "Kahapon pa."

def setup():
    base.setup()

def pose(f):
    t = f/30
    says = lambda spans: any(a <= t < b for a, b in spans)
    flap = (f//3) % 2 == 0
    chef = 'talk' if says(CHEF) and flap else 'stand'
    sci = 'talk' if says(SCI) and flap else 'stand'
    if 3.84 <= t < 4.6: sci = 'happy'
    if (63 <= f < 67 or 126 <= f < 130) and not says(CHEF): chef = 'blink'
    hop = shake = 0
    if t >= 6.45:
        sci = 'shock'; u = t - 6.45
        if u < .4: hop = .26*math.sin(math.pi*u/.4)
        elif u < 1.1: shake = .025*(-1 if (f//2) % 2 else 1)
    base.put('chef', -.75, chef)
    base.put('sci', .8, sci, hop, shake)
    for o in base.mark: o.hide_render = t < 6.45
    k = f/TOTAL
    base.cam.location = (.02, -(11.2 - .8*k), 2.35); base.cam.rotation_euler = (math.radians(89), 0, 0)
