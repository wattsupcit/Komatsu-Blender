"""Takbong Zigzag Laban sa Amalanhig. Voice 63.95 s, no SRT (times from pauses)."""
import math, os
import bpy
import sets, rig, camera, life, look, heavy
from toon import lin
import importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('jobset',HERE+'/set.py'); js=importlib.util.module_from_spec(spec); spec.loader.exec_module(js)
TOTAL = 1918
T=lambda s:int(round(s*30))
# (start s, whip frames, camera from (x,distance,height), to, roll)
SHOTS=[
 (0,0,(0,7.2,1.75),(0,6.2,1.85),0),        # hook: Lolo up in the coffin
 (3.90,8,(0,10.6,1.8),(0,9.4,1.65),0),     # the wake
 (7.67,6,(0,9.4,1.9),(0,8.8,1.9),0),       # midnight
 (9.33,8,(-.65,6.6,1.7),(-.65,5.8,1.75),0),# Dodong snacks
 (13.87,6,(0,10.2,1.5),(0,9.4,1.5),0),   # lid opens
 (16.44,4,(.1,9.6,1.75),(.1,9.0,1.8),0), # Lolo sits up
 (17.74,0,(.35,4.6,2.55),(.35,4.0,2.6),-3),# face, fangs
 (20.32,6,(.35,6.6,1.9),(.35,6.0,1.9),3),  # fingers
 (22.29,6,(.1,5.6,2.0),(.1,5.1,2.05),0),   # Lola
 (24.68,8,(0,9.4,1.7),(0,8.4,1.7),0),      # lore
 (28.34,8,(0,9.2,1.5),(0,8.4,1.5),0),      # tickle
 (32.16,8,(8.0,10.0,1.6),(8.0,10.0,1.6),0),# run
 (34.83,8,(10.6,9.0,1.55),(11.0,8.6,1.55),0),# stiff Lolo
 (37.32,8,(12.6,6.2,1.9),(12.6,5.8,1.9),0),# Lola: zigzag
 (41.43,8,(13.6,10.2,1.7),(14.2,9.8,1.6),0),# zigzag
 (44.55,6,(15.1,9.8,1.35),(15.1,9.4,1.3),0),# pig pen
 (46.60,8,(14.8,7.6,1.5),(14.8,6.4,1.6),0),# angry
 (49.53,8,(13.0,6.4,1.9),(13.0,6.0,1.9),0),# Lola: river
 (53.16,8,(28.1,10.4,2.0),(28.3,9.8,1.9),0),# jump
 (55.76,6,(28.7,6.8,1.8),(28.7,6.2,1.75),0),# laughing
 (58.59,8,(27.3,8.4,2.15),(27.3,7.4,2.2),0),# barong off
 (61.32,0,(27.3,5.6,2.65),(27.3,5.2,2.7),0),# goggles
 (62.55,6,(28.0,10.0,2.0),(28.4,9.0,1.8),0),# dive
]
BEATS=[(T(s),w,a,b,r) for s,w,a,b,r in SHOTS]
SHAKES=[(T(13.87),.05,14),(T(16.44),.04,10),(T(22.29),.04,10),(T(44.8),.14,22),(T(53.9),.05,12),(T(63.2),.1,18)]
C=camera.Camera(BEATS,SHAKES,total=TOTAL)
chars=[]; P={}; lid=[]

def setup():
    global cam
    cam=sets.stage(); look.setup(0); js.build()
    rig.ROOT=HERE+'/art/chars'
    chars[:]=[rig.Char('dodong',-.65,H=2.9),rig.Char('lolo',.35,y=.3,H=3.05),rig.Char('lola',.75,H=2.7),rig.Char('swim',27.3,H=3.05)]
    life.shadows(chars)
    for n,h in (('coffee',.42),('biscuit',.26),('clock',.8),('amalanhig',.42),('kili',.4),('zigzag',.42),('ilog',.42),('bogsh',.6),('lo',.4),('pig',.8),('cert',.56),('splash',1.2),('sweat',.18),('barong',1.0)):
        P[n]=js.card(n,h,tag='p_'+n)
    P['splash2']=js.card('splash',1.2,tag='p_splash2')
    # coffin on a draped bier
    cl=js.mat if hasattr(js,'mat') else None
    import toon
    wd=toon.mat('coffin',(135,70,40),.35); dr=toon.mat('drape',(225,222,232)); gold=toon.mat('gold',(225,180,60),.3,.2)
    toon.box((.35,-.05,.55),(1.5,.55,1.1),dr)
    toon.box((.35,-.08,1.24),(1.75,.62,.3),wd); toon.box((.35,-.4,1.24),(1.5,.02,.05),gold,line=0)
    p=toon.pivot((.35,.55,1.4)); toon.box((.35,.24,1.45),(1.8,.64,.12),wd,p); toon.box((.35,.24,1.52),(.08,.45,.02),gold,p,line=0); toon.box((.35,.24,1.52),(.35,.08,.02),gold,p,line=0)
    lid.append(p)
    d,l,g,s=chars
    f=T
    for ch,ev in ((d,[(0,'hang','deadpan'),(9.33,'cheek','happy'),(13.87,'cheek','shock'),(28.34,'up','shock'),(30.0,'up','happy'),(32.16,'up','shock'),(37.32,'hang','shock'),(44.8,'hip','happy'),(46.6,'cheek','shock'),(55.76,'up','happy'),(56.94,'hip','smug'),(58.59,'hang','sus'),(61.32,'cheek','shock'),(62.8,'up','shock')]),
                  (l,[(0,'up','happy'),(16.44,'hip','deadpan'),(17.74,'point','happy'),(20.32,'up','smug'),(24.68,'point','sus'),(28.34,'up','happy'),(32.16,'point','happy'),(41.43,'point','smug'),(44.8,'hang','blink'),(46.6,'up','sus'),(58.59,'cheek','smug')]),
                  (g,[(0,'hang','deadpan'),(13.87,'cheek','shock'),(22.29,'up','shock'),(24.68,'point','sus'),(28.34,'cheek','sus'),(37.32,'point','shock'),(49.53,'point','shock')]),
                  (s,[(0,'hip','smug'),(62.55,'up','happy')])):
        for t,a,fc in ev: ch.arms(f(t),a); ch.face(f(t),fc)
    for ch,a,b in ((g,22.3,24.18),(g,24.68,31.6),(g,37.32,41.0),(g,49.53,52.7),(d,56.94,58.0)): ch.talk(f(a),f(b))
    for t in (2,8,12,26,35,47,52,57):
        for i,ch in enumerate(chars): ch.blink(f(t+i*.2))
    d.hop(f(13.87),.3).hop(f(55.8),.15); g.hop(f(22.29),.25).hop(f(49.53),.15); l.hop(f(47.9),.2)
    heavy.TEXTURED={'soil':(6,.8,1.15,.4),'ngrass':(8,.75,1.2,.4),'bam':(12,.8,1.15,.2),'nipa':(14,.6,1.35,.5),'nipa2':(14,.6,1.35,.5),'nwood':(9,.8,1.12,.25),'water':(2,.75,1.4,.6)}
    heavy.setup(cam)
    for n in S_nodes():
        if n.type=='MIX_RGB' and n.blend_type=='MIX': n.inputs[2].default_value=lin((40,60,110))

def S_nodes(): return bpy.context.scene.node_tree.nodes
def cards(ch): return [o for d in (ch.legs,ch.arm,ch.head) for o,_ in d.values()]+[ch.body[0]]+[o for o,_ in ch.cycle]
def put(n,on,x=0,y=0,z=0,k=1,rot=0):
    o=P[n]; o.hide_render=not on
    if on: o.location=(x,y,z); o.scale=(k,1,k); o.rotation_euler=(0,rot,0)
def pop(f,t): return min(1,.4+(f-T(t))/8)
def lerp(a,b,t,t0,t1): u=max(0,min(1,(t-t0)/(t1-t0))); return a+(b-a)*u
def zz(t,t0,period=.7): p=((t-t0)/period)%1; return 4*abs(p-.5)-1

def pose(f):
    d,l,g,s=chars; t=f/30
    show={ch.name:True for ch in chars}; lift={ch.name:0.0 for ch in chars}; tilt=0
    for ch in chars: ch.walks=[]; ch.facing=1
    def run(ch): ch.walks=[(0,TOTAL,ch.x,ch.x)]
    show['swim']=False
    if t<32.16:
        d.x,d.y=-.65,-.1; g.x,g.y=.8,.45; l.x,l.y=.35,.3
        if t<3.9: show['dodong']=show['lola']=False; lift['lolo']=lerp(-.3,.35,t,0,.8)
        elif t<16.44: show['lolo']=False
        elif t<24.68: lift['lolo']=lerp(-1.1,.35,t,16.44,16.95)
        else: lift['lolo']=.35
        if 9.33<=t<13.87: show['lola']=False
        if 17.74<=t<22.29: show['dodong']=show['lola']=False
        if 22.29<=t<24.68: g.x,g.y=.1,-.75; show['dodong']=False; show['lolo']=False
        if 28.34<=t: l.x,l.y,lift['lolo']=.45,-.7,0; d.x=-.5; d.y=-.7; g.x,g.y=1.0,1.2
    elif t<37.32:
        show['lola']=False
        if t<34.83:
            d.x,d.y=lerp(7.3,9.3,t,32.16,34.8),-.3; run(d); l.x,l.y=lerp(6.0,7.7,t,33.6,34.8),.2
            lift['lolo']=.18*abs(math.sin(f*.32))
        else:
            show['dodong']=False; l.x,l.y=lerp(9.9,11.4,t,34.83,37.3),0; lift['lolo']=.22*abs(math.sin(f*.32))
    elif t<41.43:
        g.x,g.y=12.6,-.3; show['dodong']=show['lolo']=False
    elif t<49.53:
        g.x,g.y=12.4,.3; show['lola']=False; l.y=0
        if t<44.8:
            d.x=13.5+.65*zz(t,41.43,1.1); d.y=-.7; run(d); d.facing=1 if zz(t+.05,41.43,1.1)>zz(t,41.43,1.1) else -1
            l.x=lerp(12.4,15.1,t,42.78,44.8); lift['lolo']=.2*abs(math.sin(f*.32))
        else:
            d.x,d.y=14.25,-.7; l.x=14.7; l.y=.2
            if t<46.6: tilt=lerp(0,.5,t,44.8,45.1); lift['lolo']=lerp(0,-.45,t,44.8,45.1); show['dodong']=t>=45.8
            else: tilt=lerp(.5,0,t,46.6,47.0); lift['lolo']=lerp(-.45,0,t,46.6,47.0); l.y=-.2; l.x=14.9; d.x=14.25
    elif t<53.16:
        g.x,g.y=13.0,-.3; show['dodong']=show['lolo']=False
    else:
        show['lola']=False
        d.x,d.y=28.75,-.15; l.x,l.y=27.3,-.1; lift['lolo']=.85; lift['swim']=.85
        if t<53.9:
            u=(t-53.16)/.74; d.x=lerp(27.7,28.75,t,53.16,53.9); lift['dodong']=.85*(1-u)-.3*u+1.1*math.sin(math.pi*u)
        else: lift['dodong']=-.3+.04*math.sin(f*.18)
        if t<55.76: show['lolo']=False
        if 55.76<=t<58.59: show['lolo']=False
        if t>=61.32: show['lolo']=False; show['swim']=True; s.x,s.y=27.3,-.1
        if t>=62.8:
            u=min(1,(t-62.8)/.6); s.x=lerp(27.3,28.35,t,62.8,63.4); lift['swim']=.85*(1-u)-.35*u+1.2*math.sin(math.pi*u); tilt=u*(1-u)*3
    for i,ch in enumerate(chars):
        ch.pose(f); life.liven(ch,f,i)
        if ch.walks:    # walk drawings have a plain face: lay the current expression on top
            fc=ch._now('face',f)[1]
            if fc!='deadpan': ch.head[fc][0].hide_render=False
        for o in cards(ch):
            o.location.z+=lift[ch.name]
            if not show[ch.name]: o.hide_render=True
            if tilt and ch.name in ('lolo','swim'):
                dz=o.location.z-lift[ch.name]; o.location.x+=math.sin(tilt)*dz; o.location.z=lift[ch.name]+math.cos(tilt)*dz; o.rotation_euler.y+=tilt
        b=bpy.data.objects['shadow_'+ch.name]; b.hide_render=not show[ch.name] or lift[ch.name]>.3 or t>=53.16
    # coffin lid and props
    lid[0].rotation_euler=(math.radians(-105)*(1 if t<3.9 else lerp(0,1,t,13.87,14.3)),0,0)
    if 13.87>t>=9.33 or False: pass
    put('coffee',3.9<=t<13.87,d.x-.38,d.y-.12,1.05)
    put('biscuit',9.33<=t<13.87,d.x+.28,d.y-.15,1.62+.12*math.sin(f*.4),1 if (f//9)%5 else .6)
    put('clock',7.67<=t<9.33,0,.6,3.0,pop(f,7.67),.08*math.sin(f*.5))
    put('amalanhig',22.29<=t<24.68,.1,-.9,2.78,pop(f,22.29),.05*math.sin(f*.8))
    put('kili',(30.0<=t<32.16) or (20.32<=t<22.29),.0 if t>25 else .35,-1.0,2.7 if t>25 else 2.85,pop(f,30.0 if t>25 else 20.32),.08*math.sin(f*.9))
    put('zigzag',37.32<=t<39.6,12.6,-.7,2.95,pop(f,37.32))
    put('ilog',49.53<=t<51.5,13.0,-.7,2.95,pop(f,49.53))
    put('lo',56.94<=t<58.59,28.7,-.8,2.85,pop(f,56.94))
    put('bogsh',44.8<=t<45.8,15.0,-1.0,2.1,pop(f,44.8),.15)
    put('pig',41.43<=t<49.53,15.75 if t<44.8 else lerp(15.6,15.55,t,44.8,45),.4 if t<44.8 else -.5,.42+(.9*abs(math.sin((t-44.8)*5))*max(0,1-(t-44.8)/1.2) if t>=44.8 else 0))
    put('sweat',(13.87<=t<16.44),d.x+.4,d.y-.2,2.55-.2*((f%30)/30))
    put('barong',59.3<=t<61.32,lerp(27.3,26.7,t,59.3,60.6),-.5,lerp(2.0,2.9,t,59.3,59.9) if t<59.9 else lerp(2.9,1.3,t,59.9,60.8),1,lerp(0,-2.4,t,59.3,60.8))
    if 59.3<=t<61.32:   # barong gone: show the sando underneath
        for o,_ in [l.body]+l.cycle: o.hide_render=True
        s_b=s.body[0]; s_b.hide_render=False; s_b.location=(l.x,l.y,.85); s_b.scale=(1,1,1); s_b.rotation_euler=(0,0,0)
        for o,_ in [l.arm['cheek'],l.head['smug'],l.legs['stand']]: o.hide_render=False
    put('cert',61.6<=t<62.8,27.3,-.75,2.22,pop(f,61.6),.06*math.sin(f*.3))
    put('splash',53.9<=t<54.5,28.75,-.75,1.15,pop(f,53.9))
    put('splash2',63.3<=t,28.5,-.9,.95,min(1.25,pop(f,63.3)*1.25))
    look.apply()
    sun=bpy.data.lights['sun']; sun.color=(.55,.68,1.0); sun.energy=1.5
    w=bpy.context.scene.world.node_tree.nodes
    bgs=[n for n in w if n.type=='BACKGROUND']; bgs[0].inputs['Color'].default_value=lin((18,30,70)); bgs[1].inputs['Color'].default_value=lin((110,130,190)); bgs[1].inputs['Strength'].default_value=.7
    bpy.data.objects['fill'].location.x=C.state(f)[0]-3
    heavy.apply(cam,C,f)
    cam.data.dof.aperture_fstop=2.2
    if os.environ.get('EMPTY'):
        for o in bpy.data.objects:
            if o.name.split('_')[0].split('.')[0] in ('dodong','lolo','lola','swim','shadow','p'): o.hide_render=True
