"""10 s test: moods, rain, lightning, waves, splash, panic face, rowing, pouring."""
import math
import bpy
import sets, rig, camera, life, look, toon, weather, moods
TOTAL = 300
BEATS = [(0, 0, (0, 11.0, 1.7), (0, 10.0, 1.7), 0),
         (90, 8, (1.0, 6.6, 2.0), (1.0, 6.2, 2.0), -5),     # panic
         (150, 8, (0, 10.5, 1.6), (0, 10.0, 1.6), 3),       # rowing in the storm
         (225, 8, (.05, 10.0, 1.7), (.05, 9.6, 1.7), 0)]     # pouring, calm
C = camera.Camera(BEATS, [(70, .08, 16), (112, .1, 16)], total=TOTAL)
chars = []; X = {}

def setup():
    global cam
    cam = sets.stage(); look.setup(0)
    wood = toon.mat('wood', (150, 100, 64)); dark = toon.mat('post', (104, 68, 46))
    toon.box((0, .5, -.2), (5.0, 2.6, .4), wood)
    for x in (-2.3, -.8, .8, 2.3):
        toon.box((x, -.75, -.9), (.22, .22, 1.2), dark); toon.box((x, -.82, -.2), (.04, .02, .4), dark, line=0)
    chars[:] = [rig.Char('fisherman', -.75, H=2.5), rig.Char('nurse', .9, H=2.5, facing=-1)]
    a, b = chars
    b.face(60, 'sus'); b.face(92, 'panic'); b.arms(92, 'cheek'); b.hop(112)
    a.face(72, 'shock'); a.face(100, 'panic')
    for k, f in enumerate(range(150, 222, 12)): a.arms(f, ('row', 'rowpull')[k % 2])
    a.face(150, 'sus'); b.arms(150, 'up'); b.face(170, 'shock')
    a.arms(228, 'pour'); a.face(228, 'smug'); b.arms(228, 'hang'); b.face(250, 'happy')
    life.shadows(chars)
    X['rain'] = weather.Rain(); X['sea'] = weather.Waves((0, 2.2), z=-1.0); X['front'] = weather.Waves((0, -1.6), z=-1.9, layers=1)
    X['s1'], X['s2'], X['s3'] = weather.Splash('s1'), weather.Splash('s2'), weather.Splash('s3')
    X['pour'] = weather.Stream(tag='pour')

def pose(f):
    for i, ch in enumerate(chars):
        ch.pose(f); life.liven(ch, f, i)
    storm = max(0, min(1, (f - 40)/40)) - max(0, min(1, (f - 225)/30))
    X['rain'].pose(f, storm); h = .7 + 2.0*storm
    X['sea'].pose(f, h, 1 + storm); X['front'].pose(f, .5 + .8*storm, 1 + storm)
    X['s1'].pose(f, 112, (1.75, -.9, -.1), 1.2); X['s2'].pose(f, 168, (-1.15, -1.0, -.25), 1.2); X['s3'].pose(f, 198, (1.15, -1.0, -.25), 1.3)
    a = chars[0]
    hand = (a.x + (718 - 370)*a.H/1600 + .12, -.05, (1563 - 640)*a.H/1600)
    X['pour'].pose(f, hand, (hand[0] + .55, -.05, 0), min(1, (f - 236)/14) if f >= 236 else 0)
    look.apply()
    if f < 225: moods.apply('day', 'storm', (f - 40)/40)
    else: moods.apply('storm', 'gold', (f - 225)/30)
    moods.lightning(f, 70, 112, 186)
    C.apply(cam, f)
