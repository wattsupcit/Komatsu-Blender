"""Draw the gesture arms (and one in-between each) into kit/chars/poses. Needs cairosvg."""
import io, math, os, re, cairosvg
INK = '#2B1F2D'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chars', 'poses')
L = dict(hang='232,660 160,716 84,820 78,910 74,990 92,1056 112,1104', hip='232,660 150,700 52,790 46,860 52,930 120,985 178,1004',
         up='232,660 140,690 20,640 -30,520 -55,460 -70,400 -75,340', cheek='232,660 150,720 30,650 50,540 60,490 80,465 105,445',
         point='232,660 160,650 90,630 20,610 -30,597 -70,585 -110,575')
R = dict(hang='560,650 612,730 646,830 650,910 654,990 632,1050 606,1100', hip='560,650 630,690 700,760 704,840 700,915 640,975 566,1000',
         up='560,650 650,680 760,630 805,510 825,450 835,390 838,330', cheek='560,650 700,690 760,600 700,520 670,485 640,465 600,455')
R['point'] = R['hip']
pts = lambda s: [tuple(map(float, p.split(','))) for p in s.split()]

def draw(name, l, r, prop=''):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="1600" viewBox="-242.75 -120 1225.5 1720"><ellipse cx="240" cy="682" rx="38" ry="50" fill="{INK}"/>'
    for p in (l, r):
        a = ' '.join(f'{x},{y}' for x, y in p)
        s += f'<path d="M{a.split()[0]} C{" ".join(a.split()[1:])}" fill="none" stroke="{INK}" stroke-width="38" stroke-linecap="round" stroke-linejoin="round"/>'
        s += f'<circle cx="{p[-1][0]}" cy="{p[-1][1]}" r="31" fill="{INK}"/>'
    cairosvg.svg2png(bytestring=(s + prop + '</svg>').encode(), write_to=f'{OUT}/g_{name}.png')

mid = lambda a, b: [((x+u)/2, (y+v)/2) for (x, y), (u, v) in zip(pts(a), pts(b))]
for k in ('hip', 'up', 'cheek', 'point'):
    draw(k, pts(L[k]), pts(R[k])); draw(k + '_mid', mid(L['hang'], L[k]), mid(R['hang'], R[k]))

# rowing and pouring (hand positions from the Ricks kit), with a simple oar / jug drawn under the hands
L.update(row='232,660 330,700 470,760 560,820 560,820 560,820 566,826', rowpull='232,660 220,760 280,860 380,890 380,890 380,890 392,892', pour=L['hip'])
R.update(row='560,650 620,700 650,760 650,830 650,830 650,830 650,846', rowpull='560,650 520,740 470,820 470,890 470,890 470,890 472,900', pour='560,650 640,686 690,676 700,640 706,626 712,614 718,604')
def oar(l, r):
    (ax, ay), (bx, by) = pts(L[l])[-1], pts(R[r])[-1]; dx, dy = bx-ax, by-ay; n = (dx*dx+dy*dy)**.5; dx, dy = dx/n, dy/n
    x0, y0, x1, y1 = ax-dx*70, ay-dy*70, bx+dx*330, by+dy*330
    return (f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{INK}" stroke-width="40" stroke-linecap="round"/><path d="M{x0},{y0} L{x1},{y1}" stroke="#A8703F" stroke-width="22" stroke-linecap="round"/>'
            f'<ellipse cx="{x1}" cy="{y1}" rx="78" ry="34" transform="rotate({math.degrees(math.atan2(dy,dx))} {x1} {y1})" fill="#A8703F" stroke="{INK}" stroke-width="12"/>')
JUG = f'<g transform="rotate(62 735 600)"><path d="M680,560 Q660,680 735,690 Q810,680 790,560 L765,530 L765,495 L705,495 L705,530 Z" fill="#C9653B" stroke="{INK}" stroke-width="13" stroke-linejoin="round"/></g>'
for k, prop in (('row', oar('row', 'row')), ('rowpull', oar('rowpull', 'rowpull')), ('pour', JUG)):
    draw(k, pts(L[k]), pts(R[k]), prop); draw(k + '_mid', mid(L['hang'], L[k]), mid(R['hang'], R[k]), '')
