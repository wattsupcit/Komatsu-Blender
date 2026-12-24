"""10 new glossy fable characters + sheets (8-frame walk cycle and 7 expressions each), in the approved fable-kit style."""
import sys, os, copy
sys.argv = [sys.argv[0], '/home/claude/oil/cast10/layers']
exec(open('/home/claude/oil/castlib.py').read())
from PIL import Image, ImageDraw, ImageFont
LA['fwd'] = ('M232,660 C170,720 120,800 110,880', (108, 892))
RA['fwd'] = ('M560,650 C620,720 660,800 668,880', (670, 892))
for k in ('stand', 'a', 'b', 'wide'): R(legs(k), f'legs_{k}')

def SHEEN(col, rim='#FFE2B8'):
    return (f'<path d="M180,700 C160,800 166,930 200,1040" stroke="{col}" stroke-width="30" fill="none" opacity="0.6" stroke-linecap="round" filter="url(#b8)"/>'
            '<path d="M196,720 C186,800 188,880 204,960" stroke="#FFFFFF" stroke-width="9" fill="none" opacity="0.75" stroke-linecap="round"/>'
            f'<path d="M560,720 C600,820 600,940 570,1050" stroke="{rim}" stroke-width="14" fill="none" opacity="0.45" stroke-linecap="round" filter="url(#b8)"/>'
            '<path d="M250,640 C330,610 420,610 500,640" stroke="#FFFFFF" stroke-width="16" fill="none" opacity="0.35" filter="url(#b8)"/>')
def GLOSS(x0, y0, x1, y1, col='#FFFFFF', w=20):   # glossy highlight streak for hats/props
    mx, my = (x0 + x1) / 2 - 20, (y0 + y1) / 2 - 30
    return (f'<path d="M{x0},{y0} Q{mx},{my} {x1},{y1}" stroke="{col}" stroke-width="{w}" fill="none" opacity="0.6" stroke-linecap="round" filter="url(#b8)"/>'
            f'<path d="M{x0 + 8},{y0 - 4} Q{mx + 6},{my + 4} {x1 - 8},{y1 + 2}" stroke="#FFFFFF" stroke-width="{w * 0.38:.0f}" fill="none" opacity="0.85" stroke-linecap="round"/>')
def btns(xs, ys, col, r=15): return ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" {SO(6)}/><circle cx="{x - 4}" cy="{y - 4}" r="4" fill="#FFF6D8"/>' for y in ys for x in xs)
def beard(top, col, dcol, length=780, width=1.0):
    cx = 374
    def X(x): return cx + (x - cx) * width
    p = (f"M{X(140)},{top} C{X(150)},{top + 100} {X(200)},{top + 190} {X(260)},{top + 240} C{X(300)},{length - 60} {X(340)},{length - 20} {cx},{length} "
         f"C{X(408)},{length - 20} {X(450)},{length - 60} {X(488)},{top + 240} C{X(548)},{top + 190} {X(600)},{top + 100} {X(612)},{top} "
         f"C{X(560)},{top + 60} {X(500)},{top + 80} {X(470)},{top + 70} C{X(430)},{top + 96} {X(320)},{top + 98} {X(282)},{top + 72} C{X(250)},{top + 84} {X(190)},{top + 60} {X(140)},{top} Z")
    cid = f'bd{abs(hash((top, col))) % 99999}'
    st = ''.join(f'<path d="M{X(x)},{top + 80 + (i % 3) * 14} C{X(x) + 6},{top + 150} {X(x) - 4},{top + 200} {X(x) + (i % 3 - 1) * 8},{length - 40 + (i % 4) * 10}" fill="none" stroke="{dcol}" stroke-width="7" stroke-linecap="round" opacity="0.8"/>' for i, x in enumerate(range(212, 560, 26)))
    return (f'<clipPath id="{cid}"><path d="{p}"/></clipPath><path d="{p}" fill="{col}" {SO(13)}/><g clip-path="url(#{cid})">{st}'
            f'<path d="M{X(160)},{top + 50} C{X(210)},{top + 180} {X(300)},{top + 260} {cx},{length - 40}" stroke="#FFFFFF" stroke-width="18" fill="none" opacity="0.45" stroke-linecap="round"/></g>')
def moust(col, y=428):
    return (f'<path d="M226,{y} C262,{y - 36} 326,{y - 34} 372,{y - 10} C418,{y - 34} 482,{y - 36} 520,{y} C484,{y + 24} 420,{y + 20} 372,{y + 8} C324,{y + 22} 262,{y + 24} 226,{y}Z" fill="{col}" {SO(10)}/>'
            f'<path d="M262,{y - 8} q40,-12 80,4 M404,{y - 6} q40,-14 80,-4" stroke="#FFFFFF" stroke-width="6" fill="none" opacity="0.5" stroke-linecap="round"/>')
def sides(col): return f'<path d="M100,230 C104,310 118,360 146,396 C150,340 170,290 206,252Z" fill="{col}"/><path d="M640,230 C640,310 630,360 606,396 C600,340 584,290 548,252Z" fill="{col}"/>'
def top_hair(col, h=250): return f'<path d="M100,200 L650,200 L650,{h} C520,{h - 24} 240,{h - 24} 100,{h + 6}Z" fill="{col}"/>'

C = []
# 1 KING: red robe with ermine collar, gold chain, jewelled crown, curly grey beard
C.append(dict(name='king', title='KING', bounce='#F6D6C8', body=('#E2463C', '#C8342C', '#B42A24', '#8A1C1C', '#741616'),
    clothes=SHEEN('#FF9A8A') + f'<path d="M372,640 V1110" stroke="#E8B84A" stroke-width="14"/>' + btns((372,), (820, 900, 980), '#E8B84A', 13)
            + f'<path d="M120,1010 C260,1024 470,1020 610,1006 L610,1060 C470,1074 260,1076 130,1066Z" fill="#F4EEDD"/>' + ''.join(f'<path d="M{x},1030 l6,16 l6,-16Z" fill="{INK}"/>' for x in range(150, 600, 44)),
    over=f'<path d="M222,650 C280,610 470,610 530,650 C540,720 210,720 222,650Z" fill="#F7F2E6" {SO(11)}/>' + ''.join(f'<path d="M{x},664 l7,18 l7,-18Z" fill="{INK}"/>' for x in range(252, 510, 36))
         + f'<path d="M270,700 C320,800 430,800 480,700" stroke="#E8B84A" stroke-width="12" fill="none" stroke-dasharray="4 14" stroke-linecap="round"/><circle cx="375" cy="800" r="34" fill="#E8B84A" {SO(9)}/><circle cx="375" cy="800" r="14" fill="#D8463C"/>' + GLOSS(352, 790, 392, 778, '#FFF1B8', 10),
    inhead=FACE_GLOW + top_hair('#BFB8C6', 262) + sides('#BFB8C6'),
    face=beard(470, '#CFCAD4', '#8E8898', 760) + moust('#DAD6DE', 432),
    hat='<g transform="translate(0 -40)">' + f'<path d="M160,250 L150,90 L240,170 L300,40 L372,150 L444,40 L504,170 L594,90 L586,250 Z" fill="#F2C24A" {SO(14)}/>'
        f'<path d="M150,230 C300,212 450,212 596,230 L596,284 C450,266 300,266 150,284Z" fill="#E0A818" {SO(12)}/>'
        + ''.join(f'<circle cx="{x}" cy="257" r="16" fill="{c}" {SO(6)}/>' for x, c in ((230, '#2E58B8'), (372, '#D8463C'), (514, '#3AA860')))
        + ''.join(f'<circle cx="{x}" cy="{y}" r="17" fill="#FFF6E0" {SO(7)}/>' for x, y in ((150, 90), (300, 40), (444, 40), (594, 90)))
        + GLOSS(190, 220, 260, 120, '#FFF1B8', 18) + '</g>'))
# 2 QUEEN: violet gown, pearl necklace, tiara, long auburn hair
C.append(dict(name='queen', title='QUEEN', bounce='#EAD6F6', body=('#A060D0', '#8A4AC0', '#7A3EAE', '#5A2888', '#4A2076'),
    clothes=SHEEN('#E8C0FF') + f'<path d="M300,610 C330,720 420,720 452,610" fill="#F4E7F8" {SO(8)}/>' + f'<path d="M210,840 C300,880 450,880 540,840" stroke="#F2C24A" stroke-width="12" fill="none"/>'
            + ''.join(f'<path d="M{x},880 C{x + 20},960 {x - 10},1040 {x + 10},1120" stroke="#6A2E98" stroke-width="8" fill="none" opacity="0.7"/>' for x in range(200, 560, 60)),
    over=''.join(f'<circle cx="{372 + 130 * __import__("math").cos(a / 10 * 3.1416)}" cy="{650 + 60 * __import__("math").sin(a / 10 * 3.1416)}" r="13" fill="#FFFDF6" {SO(5)}/>' for a in range(1, 10)),
    behind=f'<path d="M100,300 C60,520 90,760 170,860 C230,800 220,620 260,520 C480,520 520,620 510,860 C600,760 680,520 640,300 C600,160 160,160 100,300Z" fill="#B24A2A" {SO(13)}/>'
           f'<path d="M120,380 C110,560 140,700 180,800 M620,380 C640,560 610,700 560,800" stroke="#E07A50" stroke-width="12" fill="none" opacity="0.8" stroke-linecap="round"/>',
    inhead=FACE_GLOW + f'<path d="M100,200 L650,200 L650,300 C560,240 440,250 380,300 C320,240 190,240 100,320Z" fill="#B24A2A"/><path d="M200,240 C260,226 330,230 372,270" stroke="#E07A50" stroke-width="10" fill="none" stroke-linecap="round"/>',
    hat='<g transform="translate(0 -30)">' + f'<path d="M230,236 L250,150 L300,200 L372,110 L444,200 L494,150 L514,236 C430,222 320,222 230,236Z" fill="#E8EEF6" {SO(11)}/>'
        f'<circle cx="372" cy="176" r="18" fill="#6AC0F0" {SO(6)}/><circle cx="300" cy="208" r="10" fill="#F08AB0" {SO(5)}/><circle cx="444" cy="208" r="10" fill="#F08AB0" {SO(5)}/>' + GLOSS(262, 220, 330, 150, '#FFFFFF', 12) + '</g>'))
# 3 KNIGHT: steel armour, red tabard with gold lion, helmet with plume
C.append(dict(name='knight', title='KNIGHT', bounce='#DCE2EE', body=('#E4E8F0', '#C8CEDA', '#AEB6C6', '#808A9E', '#6A748A'),
    clothes=SHEEN('#FFFFFF', '#FFFFFF') + f'<path d="M260,640 L490,640 L520,1120 L230,1120Z" fill="#C8342C" {SO(9)}/><path d="M372,760 l30,40 l-10,50 l40,30 l-60,0 l-20,40 l-20,-40 l-60,0 l40,-30 l-10,-50Z" fill="#F2C24A" {SO(7)}/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#5A6478"/>' for x in (160, 590) for y in (720, 820, 920, 1020))
            + '<path d="M120,980 C260,994 470,990 610,976" stroke="#5A6478" stroke-width="8" fill="none"/>',
    over=f'<path d="M190,640 C160,610 120,630 112,690 C150,700 200,690 230,668Z" fill="#C8CEDA" {SO(10)}/><path d="M560,640 C590,610 630,630 638,690 C600,700 550,690 520,668Z" fill="#C8CEDA" {SO(10)}/>',
    inhead=FACE_GLOW + top_hair('#5A4030', 250),
    behind=f'<path d="M560,60 C660,0 720,80 690,200 C660,150 620,120 580,130Z" fill="#D8463C" {SO(12)}/><path d="M590,70 C640,50 670,90 664,150" stroke="#FF9A8A" stroke-width="10" fill="none" stroke-linecap="round"/>',
    hat=f'<path d="M110,330 C80,120 220,40 374,40 C528,40 666,120 638,330 L600,330 C610,240 560,200 374,200 C190,200 140,240 150,330Z" fill="#B8C0CE" {SO(14)}/>'
        f'<path d="M374,40 V200" stroke="#7A8498" stroke-width="12"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#5A6478"/>' for x, y in ((180, 230), (568, 230), (140, 300), (608, 300)))
        + GLOSS(170, 230, 300, 80, '#FFFFFF', 22)))
# 4 FARMER: plaid shirt, denim overalls, straw hat, straw in mouth
plaid = ''.join(f'<path d="M100,{y} h560" stroke="#7A1C18" stroke-width="10" opacity="0.6"/>' for y in range(600, 1140, 46)) + ''.join(f'<path d="M{x},600 v540" stroke="#7A1C18" stroke-width="10" opacity="0.6"/>' for x in range(120, 660, 46))
C.append(dict(name='farmer', title='FARMER', bounce='#F2E2C8', body=('#E0503C', '#C8402E', '#B43628', '#8A2620', '#74201A'),
    clothes=plaid + f'<path d="M200,820 H550 L566,1140 H184Z" fill="#3E68B8" {SO(9)}/>' + SHEEN('#9AC0FF')
            + f'<path d="M230,620 L250,830 M520,620 L500,830" stroke="#3E68B8" stroke-width="34"/><path d="M230,620 L250,830 M520,620 L500,830" stroke="#2A4E96" stroke-width="5" stroke-dasharray="12 10"/>'
            + btns((252, 498), (826,), '#E8B84A', 14) + f'<path d="M300,880 h150 v90 h-150Z" fill="none" stroke="#2A4E96" stroke-width="8"/><path d="M300,880 h150 v90 h-150Z" fill="none" stroke="#F2C24A" stroke-width="3" stroke-dasharray="8 8"/>',
    inhead=FACE_GLOW + top_hair('#8A5A2E', 252) + sides('#8A5A2E'),
    face=f'<path d="M444,470 L560,430" stroke="{INK}" stroke-width="16" stroke-linecap="round"/><path d="M444,470 L560,430" stroke="#F2C24A" stroke-width="8" stroke-linecap="round"/>',
    hat=f'<path d="M30,250 C120,200 260,190 374,190 C488,190 628,200 718,250 C640,290 108,290 30,250Z" fill="#EAC86A" {SO(13)}/>'
        f'<path d="M190,236 C180,120 270,70 374,70 C478,70 568,120 558,236Z" fill="#F2D27A" {SO(13)}/><path d="M192,206 C300,190 450,190 556,206 L556,236 C450,222 300,222 192,236Z" fill="#C8342C"/>'
        + ''.join(f'<path d="M{x},{100 + abs(x - 374) // 6} l10,100" stroke="#C8A040" stroke-width="5" stroke-linecap="round"/>' for x in range(220, 540, 34)) + GLOSS(220, 180, 300, 90, '#FFF6D8', 16)))
# 5 BLACKSMITH: leather apron, rolled sleeves, bald glossy head, thick black beard
C.append(dict(name='smith', title='BLACKSMITH', bounce='#F2D8C0', body=('#5A5A6A', '#4A4A5A', '#3E3E4E', '#2C2C38', '#24242E'),
    clothes=SHEEN('#B8B8D0') + f'<path d="M200,640 H550 L580,1140 H170Z" fill="#8A5A34" {SO(10)}/><path d="M200,640 L250,600 M550,640 L500,600" stroke="#6A4022" stroke-width="16"/>'
            f'<path d="M260,860 h230 v110 h-230Z" fill="#6E4428" {SO(7)}/><path d="M300,880 v60 M340,880 v60" stroke="#C8C8D4" stroke-width="10" stroke-linecap="round"/><circle cx="440" cy="910" r="20" fill="none" stroke="#C8C8D4" stroke-width="8"/>'
            + ''.join(f'<circle cx="{x}" cy="{y}" r="16" fill="#1E1A22" opacity="0.35"/>' for x, y in ((240, 760), (480, 1040), (520, 760))) + SHEEN('#FFD0A0'),
    inhead=FACE_GLOW + sides('#1E1A22') + '<ellipse cx="300" cy="250" rx="90" ry="30" fill="#FFFFFF" opacity="0.9" filter="url(#b8)"/>',
    face=beard(480, '#2A2228', '#4A4048', 790, 1.05) + moust('#2A2228', 436) + f'<ellipse cx="480" cy="300" rx="30" ry="14" fill="#5A5060" opacity="0.5"/>'))
# 6 BAKER: white jacket dusted with flour, pink apron, tall toque, curly moustache
C.append(dict(name='baker', title='BAKER', bounce='#F6E6EE', body=('#FFFFFF', '#FAF6FA', '#EEE6F0', '#D4C8DE', '#C4B6D2'),
    clothes=SHEEN('#FFFFFF', '#FFD8E6') + f'<path d="M210,820 H540 L560,1140 H190Z" fill="#F4A6C0" {SO(9)}/><path d="M240,860 h270" stroke="#FFFFFF" stroke-width="10" stroke-dasharray="20 14"/>'
            + btns((310, 440), (700, 770), '#E8DCC8', 12) + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="0.85"/>' for x, y, r in ((260, 950, 18), (300, 1000, 10), (470, 980, 22), (420, 1060, 12))),
    over=f'<path d="M286,650 L378,720 L470,646 L452,700 L400,760 L380,720 L352,764 L300,700Z" fill="#E0463C" {SO(10)}/>',
    inhead=FACE_GLOW + sides('#6B3A22'),
    face=f'<path d="M230,428 C270,400 330,404 372,424 C414,404 474,400 514,428 C540,400 560,430 540,450 C520,440 500,450 470,446 C430,456 314,456 274,446 C244,450 224,440 204,450 C184,430 204,400 230,428Z" fill="#6B3A22" {SO(8)}/>',
    hat=f'<path d="M150,250 C40,180 100,20 230,50 C270,-60 470,-60 510,50 C640,20 700,180 594,250Z" fill="#FFFFFF" {SO(14)}/><path d="M160,236 L170,300 L580,300 L586,236Z" fill="#F7F3F8" {SO(13)}/>'
        f'<path d="M260,40 C250,120 260,190 280,230 M480,40 C490,120 480,190 460,230" stroke="#D6CCE0" stroke-width="8" fill="none" stroke-linecap="round"/>' + GLOSS(160, 160, 230, 50, '#FFFFFF', 22)))
# 7 MONK: brown robe, hood around neck, rope belt, tonsure, wooden cross
C.append(dict(name='monk', title='MONK', bounce='#F0E2CC', body=('#A87A4E', '#94683E', '#845A34', '#634226', '#52361E'),
    clothes=SHEEN('#E8C898') + f'<path d="M120,960 C260,974 470,970 610,956" stroke="#E8D2A0" stroke-width="18" fill="none"/><path d="M420,966 C430,1020 410,1070 420,1110 M450,966 C470,1020 460,1060 470,1100" stroke="#E8D2A0" stroke-width="12" fill="none" stroke-linecap="round"/>'
            + ''.join(f'<path d="M{x},700 C{x + 10},850 {x - 10},950 {x},1120" stroke="#6A4A2C" stroke-width="7" fill="none" opacity="0.6"/>' for x in (250, 372, 500)),
    over=f'<path d="M200,640 C200,700 300,740 372,740 C444,740 544,700 544,640 C520,690 420,700 372,700 C324,700 224,690 200,640Z" fill="#7A5432" {SO(11)}/>'
         f'<path d="M372,760 V860 M340,790 H404" stroke="{INK}" stroke-width="26" stroke-linecap="round"/><path d="M372,760 V860 M340,790 H404" stroke="#C8925A" stroke-width="12" stroke-linecap="round"/>',
    inhead=FACE_GLOW + f'<path d="M100,260 C140,300 160,330 170,380 C180,320 220,290 270,270 C200,250 140,250 100,260Z" fill="#6A4A30"/><path d="M650,260 C610,300 590,330 580,380 C570,320 530,290 480,270 C550,250 610,250 650,260Z" fill="#6A4A30"/>'
           '<ellipse cx="320" cy="260" rx="110" ry="26" fill="#FFFFFF" opacity="0.9" filter="url(#b8)"/>'))
# 8 MERCHANT: green velvet coat, gold trims, coin purse, feathered beret, twirly moustache
C.append(dict(name='merch', title='MERCHANT', bounce='#E0F0D8', body=('#3AA868', '#2E9058', '#26804C', '#1A5E38', '#144E2E'),
    clothes=SHEEN('#A8F0C0') + f'<path d="M300,600 L372,760 L452,600Z" fill="#F4E7B8" {SO(8)}/><path d="M290,610 L270,1120 M460,610 L480,1120" stroke="#E8B84A" stroke-width="14"/>'
            f'<path d="M120,980 C260,994 470,990 610,976 L610,1030 C470,1044 260,1046 130,1036Z" fill="#6A3A22"/><path d="M500,1000 C470,1060 490,1110 540,1110 C590,1110 600,1060 570,1000Z" fill="#C8A060" {SO(8)}/><path d="M512,1006 h52" stroke="{INK}" stroke-width="8"/><text x="526" y="1084" font-size="40" font-family="sans-serif" font-weight="bold" fill="#6A4A22">$</text>'
            + btns((300, 444), (800, 880), '#E8B84A', 13),
    inhead=FACE_GLOW + top_hair('#2A1D1F', 252) + sides('#2A1D1F'),
    face=f'<path d="M372,440 C330,420 280,430 250,456 C232,470 236,494 256,490 M376,440 C418,420 468,430 498,456 C516,470 512,494 492,490" fill="none" stroke="{INK}" stroke-width="13" stroke-linecap="round"/>'
         f'<path d="M366,520 l8,34 l10,-34Z" fill="{INK}"/>',
    hat=f'<path d="M90,250 C60,150 200,90 380,96 C560,100 690,160 640,250 C520,226 220,226 90,250Z" fill="#8A2E3C" {SO(14)}/>'
        f'<path d="M520,140 C600,30 690,10 720,40 C680,60 620,110 560,170Z" fill="#F2E6C8" {SO(10)}/><path d="M540,150 C600,80 660,50 700,40" stroke="#C8B898" stroke-width="5" fill="none"/>'
        f'<path d="M96,236 C240,212 520,212 640,236 L640,262 C520,240 240,240 96,262Z" fill="#E8B84A" {SO(9)}/>' + GLOSS(150, 200, 280, 120, '#FFB8C8', 18)))
# 9 SCHOLAR: tweed vest, bow tie, round glasses, wild white hair, book
C.append(dict(name='scholar', title='SCHOLAR', bounce='#ECE6DA', glasses=True, body=('#C8A878', '#B49464', '#A08458', '#7A6040', '#664E34'),
    clothes=SHEEN('#FFE8C0') + f'<path d="M300,600 L372,760 L452,600Z" fill="#F7F3EC" {SO(8)}/><path d="M290,610 L372,820 L460,610" fill="none" stroke="{INK}" stroke-width="8"/>'
            + ''.join(f'<path d="M{x},640 v480" stroke="#8A6E48" stroke-width="5" opacity="0.6"/><path d="M100,{y} h560" stroke="#8A6E48" stroke-width="5" opacity="0.5"/>' for x, y in zip(range(140, 640, 60), range(700, 1140, 55)))
            + btns((372,), (860, 940, 1020), '#4A3A2A', 12) + f'<path d="M450,840 h70 M450,856 h60" stroke="#E8B84A" stroke-width="6"/>',
    over=f'<path d="M318,640 L372,666 L318,694Z M426,640 L372,666 L426,694Z" fill="#2E58B8" {SO(9)}/><circle cx="372" cy="666" r="14" fill="#2E58B8" {SO(7)}/>',
    behind=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F4F4F8" {SO(11)}/>' for x, y, r in ((120, 300, 70), (110, 400, 60), (630, 300, 70), (640, 400, 60), (200, 210, 70), (550, 210, 70), (372, 180, 80))),
    inhead=FACE_GLOW + sides('#F0F0F6')))
# 10 FISHERMAN: yellow oilskin coat, sou'wester hat, red beard, pipe
C.append(dict(name='fisher', title='FISHERMAN', bounce='#FFF2C8', body=('#FFD848', '#F8C830', '#F0B820', '#C89012', '#B07C0E'),
    clothes=SHEEN('#FFFFFF', '#FFF6C0') + f'<path d="M372,640 V1120" stroke="#B07C0E" stroke-width="10"/>' + ''.join(f'<path d="M{x},{y} h40" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>' for x in (330,) for y in (760, 860, 960, 1060))
            + f'<path d="M180,880 h110 v90 h-110Z M460,880 h110 v90 h-110Z" fill="none" stroke="#B07C0E" stroke-width="8"/>',
    inhead=FACE_GLOW + sides('#C85A2A'),
    face=beard(486, '#D86A34', '#A0441E', 760, 0.95) + moust('#E07A40', 436)
         + f'<path d="M470,490 L560,520" stroke="{INK}" stroke-width="18" stroke-linecap="round"/><path d="M548,500 h46 v40 c0,20 -46,20 -46,0Z" fill="#6A3A22" {SO(9)}/>',
    hat=f'<path d="M40,300 C80,220 200,200 260,210 C250,110 320,60 400,64 C520,70 590,140 600,220 C680,230 720,270 712,320 C600,280 200,270 40,300Z" fill="#FFD040" {SO(14)}/>'
        f'<path d="M260,210 C380,196 500,200 600,220" stroke="#C89012" stroke-width="10" fill="none"/>' + GLOSS(290, 170, 360, 90, '#FFFFFF', 18)))

HN2 = dict(HN); HN2.pop('panic')
POSES = dict(hang=('hang', 'hang'), hip=('hip', 'hip'), up=('up', 'up'), cheek=('cheek', 'cheek'), hip1=('hip', 'hang'), walkA=('fwd', 'hang'), walkB=('hang', 'fwd'))
for i, sp in enumerate(C):
    make(sp['name'], sp, HN2, POSES, seed=300 + i * 10)
    c = copy.deepcopy(dict(sp, pose='none')); c.update(expr='shock', face=sp.get('face', '') + TEETH + drop(170, 300, 1.1) + drop(610, 260, 0.9) + drop(640, 400, 0.7))
    R(split(gen.char(c))[1], f'{sp["name"]}_h_panic', 301 + i * 10, 0.55)
print('layers done')

# ---------------- sheets ----------------
L = OUT
FB = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(sz, w='ExtraBold'):
    f = ImageFont.truetype(FB, sz); f.set_variation_by_name(w); return f
def comp(tag, h, a, lg='stand', bob=0):
    im = Image.new('RGBA', (1110, 2400 + 40), (0, 0, 0, 0))
    lgi = Image.open(f'{L}/legs_{lg}.png'); im.alpha_composite(lgi, (0, 40))
    for n in (f'{tag}_body', f'{tag}_a_{a}', f'{tag}_h_{h}'): im.alpha_composite(Image.open(f'{L}/{n}.png'), (0, 40 - bob))
    return im
BG = (62, 104, 112); PANEL = (54, 92, 100)
EXPR = [('deadpan', 'DEADPAN', 'hang'), ('blink', 'BLINK', 'hang'), ('sus', 'SUSPICIOUS', 'hip'), ('smug', 'SMUG', 'hip'), ('shock', 'SHOCK', 'cheek'), ('happy', 'HAPPY', 'up'), ('panic', 'PANIC', 'up')]
WALK = [('a', 'walkA', 0), ('stand', 'walkA', 18), ('b', 'walkB', 0), ('stand', 'walkB', 18)] * 2
CW_, CH_ = 270, 584
os.makedirs('/home/claude/oil/cast10/sheets', exist_ok=True)
sheets = []
for sp in C:
    tag = sp['name']; S = Image.new('RGB', (2400, 1420), BG); d = ImageDraw.Draw(S)
    d.rounded_rectangle([20, 20, 2380, 1400], 30, fill=PANEL)
    d.text((60, 46), sp['title'], font=font(64), fill=(255, 255, 255))
    d.text((2340, 70), 'WALK CYCLE  8 FRAMES', font=font(30, 'Bold'), fill=(220, 232, 236), anchor='rm')
    for i, (lg, ar, bob) in enumerate(WALK):
        im = comp(tag, 'deadpan', ar, lg, bob).resize((CW_, int(CW_ * 2440 / 1110)))
        S.paste(im, (60 + i * 290, 110), im); d.text((60 + i * 290 + CW_ // 2, 700), str(i + 1), font=font(26, 'Bold'), fill=(200, 216, 220), anchor='mm')
    for i, (h, lab, ar) in enumerate(EXPR):
        im = comp(tag, h, ar).resize((300, int(300 * 2440 / 1110)))
        S.paste(im.crop((0, 0, 300, 600)), (70 + i * 330, 740), im.crop((0, 0, 300, 600)))
        d.text((70 + i * 330 + 150, 1370), lab, font=font(26, 'Bold'), fill=(255, 255, 255), anchor='mm')
    S.save(f'/home/claude/oil/cast10/sheets/{tag}_sheet.jpg', quality=92); sheets.append(S)
ALL = Image.new('RGB', (2400 * 2, 1420 * 5), BG)
for i, S in enumerate(sheets): ALL.paste(S, ((i % 2) * 2400, (i // 2) * 1420))
ALL.save('/home/claude/oil/cast10/all_sheets_glow.jpg', quality=90)
ALL.resize((1600, 2367)).save('/home/claude/oil/cast10/all_small.jpg', quality=88)
print('sheets done')
