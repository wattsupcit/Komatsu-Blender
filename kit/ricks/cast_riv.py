import sys, copy
OUTDIR = sys.argv[1]
sys.argv = [sys.argv[0], OUTDIR]
exec(open('/home/claude/oil/castlib.py').read())
LA['fwd'] = ('M232,660 C170,720 120,800 110,880', (108, 892)); RA['fwd'] = ('M560,650 C620,720 660,800 668,880', (670, 892))
LA['point'] = ('M232,660 C170,650 100,610 40,566', (36, 562))
exec(open('/home/claude/oil/helpers10.py').read())
riv = dict(name='riv', bounce='#F2C8C8', body=('#A8283A', '#92202E', '#821A28', '#5E121C', '#4E0E16'),
    clothes=SHEEN('#FF8A9A') + f'<path d="M300,600 L372,760 L452,600Z" fill="#F4EEDD" {SO(8)}/><path d="M296,604 L330,1110 M452,604 L420,1110" stroke="#4E0E16" stroke-width="12" fill="none"/>'
            + btns((300, 446), (800, 880, 960), '#E8B84A', 17)
            + f'<path d="M120,1030 C260,1044 470,1040 610,1026 L610,1080 C470,1094 260,1096 130,1086Z" fill="#1E1A22"/><rect x="340" y="1026" width="64" height="58" rx="8" fill="#C8C8D4" {SO(7)}/>',
    over=f'<path d="M232,646 C190,640 150,660 140,690 C180,700 220,690 248,672Z" fill="#E8B84A" {SO(8)}/><path d="M518,646 C560,640 600,660 612,690 C572,700 532,690 504,672Z" fill="#E8B84A" {SO(8)}/>',
    inhead=FACE_GLOW + top_hair('#1E1A22', 252) + sides('#1E1A22'),
    face=beard(486, '#2A2228', '#4A4048', 740, 0.92) + moust('#2A2228', 434) + f'<circle cx="622" cy="470" r="16" fill="none" stroke="#E8B84A" stroke-width="7"/>',
    hat='<g transform="translate(0 -46)">' + f'<path d="M40,270 C100,120 250,160 374,70 C498,160 648,120 708,270 C560,236 190,236 40,270Z" fill="#1E1A26" {SO(14)}/>'
        f'<path d="M48,262 C190,228 560,228 700,262" stroke="#E8B84A" stroke-width="12" fill="none" stroke-linecap="round"/>'
        f'<path d="M330,170 l44,-40 l44,40 l-44,40Z" fill="#F4EEDD" {SO(8)}/>' + GLOSS(140, 220, 300, 130, '#8A86A8', 20) + '</g>')
HN2 = dict(HN); HN2.pop('panic')
POSES = dict(hang=('hang', 'hang'), hip=('hip', 'hip'), up=('up', 'up'), cheek=('cheek', 'cheek'), point=('point', 'hip'), walkA=('fwd', 'hang'), walkB=('hang', 'fwd'))
make('riv', riv, HN2, POSES, seed=777)
c = copy.deepcopy(dict(riv, pose='none')); c.update(expr='shock', face=riv['face'] + TEETH + drop(170, 300, 1.1) + drop(610, 260, 0.9))
R(split(gen.char(c))[1], 'riv_h_panic', 778, 0.55)
# sailor needs walk poses for rowing
for pn, a in dict(walkA=('fwd', 'hang'), walkB=('hang', 'fwd')).items(): R(arms(*a), f'sail_a_{pn}', 204, 0.8)
# hue-shifted rower bodies from the sailor
import numpy as np
from PIL import Image
def hue_copy(src, dst, shift):
    im = Image.open(f'{OUTDIR}/{src}_body.png').convert('RGBA'); a = np.asarray(im)
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float); m = hsv[..., 1] > 70
    hsv[..., 0] = np.where(m, (hsv[..., 0] + shift * 255) % 255, hsv[..., 0])
    rgb = np.asarray(Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB'))
    Image.fromarray(np.dstack([rgb, a[..., 3]]).astype('uint8'), 'RGBA').save(f'{OUTDIR}/{dst}_body.png')
hue_copy('sail', 'rowA', 0.33); hue_copy('sail', 'rowB', 0.55)
im = Image.open(f'{OUTDIR}/legs_stand.png').copy()
for n in ('riv_body', 'riv_a_point', 'riv_h_happy'): im.alpha_composite(Image.open(f'{OUTDIR}/{n}.png'))
bg = Image.new('RGBA', im.size, '#5A6890'); bg.alpha_composite(im); bg.convert('RGB').resize((370, 800)).save('/home/claude/oil/riv_prev.jpg')
print('ok')
