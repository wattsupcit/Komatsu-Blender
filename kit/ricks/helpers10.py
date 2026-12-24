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

