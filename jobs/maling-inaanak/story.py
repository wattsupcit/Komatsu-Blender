"""Nagtago si Ninong sa Maling Inaanak. 71.55 s, no SRT (times from pauses)."""
import math, os, random
import bpy
import sets, rig, camera, life, look, heavy
import importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('jobset',HERE+'/set.py'); js=importlib.util.module_from_spec(spec); spec.loader.exec_module(js)
TOTAL = 2146
T=lambda s:int(round(s*30))
# (start s, whip frames, camera from (x,distance,height), to, roll)
SHOTS=[
 (0,0,(.55,8.2,1.25),(.6,7.4,1.15),0),      # hook: duwende asking
 (4.64,8,(0,9.0,1.75),(0,7.6,1.55),0),    # kitchen, hiding
 (8.71,8,(0,5.6,1.3),(0,5.0,1.3),0),      # wallet
 (13.62,8,(0,7.4,1.55),(0,6.0,1.35),0),   # knock
 (18.36,8,(.4,7.6,1.3),(.4,7.0,1.25),-2),
 (20.71,8,(1.45,3.4,.55),(1.45,3.1,.52),0),  # duwende reveal
 (27.26,8,(.4,7.8,1.25),(.4,7.2,1.2),0),
 (32.35,8,(.5,7.4,1.1),(.5,6.8,1.05),0), # piso
 (34.49,6,(1.45,3.1,.52),(1.45,2.8,.5),0),
 (36.82,6,(0,6.0,1.3),(0,5.4,1.3),0),
 (39.42,6,(1.45,3.0,.52),(1.45,2.6,.5),4), # menacing
 (41.82,8,(0,8.6,1.6),(0,8.0,1.55),0),    # things vanish
 (47.97,6,(0,6.2,2.0),(0,5.7,2.05),0),   # eyebrow
 (50.02,8,(.35,8.8,1.4),(.35,8.2,1.35),0),
 (55.44,8,(1.45,3.4,.55),(1.45,3.1,.52),0),
 (56.86,8,(0,8.6,1.6),(0,8.2,1.55),0),    # things return
 (60.77,8,(0,6.6,1.5),(0,6.0,1.45),0),    # relief
 (63.67,8,(0,6.0,1.1),(0,4.6,1.05),0),    # rustle
 (66.45,8,(0,8.0,1.3),(0,11.5,1.7),0),    # the siblings
]
BEATS=[(T(s),w,a,b,r) for s,w,a,b,r in SHOTS]
SHAKES=[(T(13.62),.05,12),(T(16.61),.02,10),(T(40.25),.06,20),(T(47.97),.07,14),(T(70.18),.09,30)]
C=camera.Camera(BEATS,SHAKES,total=TOTAL)
chars=[]; P={}; curt=[]; sibs=[]

def setup():
    global cam
    cam=sets.stage(); look.setup(0)
    curt[:]=js.build()
    rig.ROOT=HERE+'/art/chars'
    boy=rig.Char('boy',0,y=.15,H=3.15); elf=rig.Char('elf',.85,y=-.9,H=.95)
    # duwende has bare legs (no shorts)
    im=bpy.data.images.load(rig.ROOT+'/poses/plain.png')
    for k in ('stand','wide'):
        o=elf.legs[k][0]; m=o.data.materials[0].copy(); o.data.materials[0]=m
        next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE').image=im
    chars[:]=[boy,elf]
    f=lambda s:T(s)
    for s,a,fc in [(0,'cheek','shock'),(4.64,'cheek','sus' if False else 'shock'),(8.71,'hang','deadpan'),(13.62,'cheek','shock'),(18.36,'cheek','shock'),
                   (27.26,'cheek','blink'),(29.69,'hang','deadpan'),(32.35,'point','smug'),(34.49,'hang','deadpan'),(36.82,'hang','shock'),
                   (41.82,'up','shock'),(47.97,'cheek','sus'),(50.02,'hang','deadpan'),(51.47,'point','deadpan'),(56.86,'hang','shock'),
                   (60.77,'hip','happy'),(63.67,'hang','deadpan'),(65.0,'cheek','shock'),(70.18,'up','shock')]:
        boy.arms(f(s),a); boy.face(f(s),fc)
    for s,a,fc in [(0,'point','happy'),(18.36,'hang','happy'),(22.36,'point','happy'),(32.35,'point','happy'),(34.49,'hang','deadpan'),
                   (37.83,'hang','sus'),(39.42,'hip','sus'),(41.82,'hip','smug'),(50.02,'hang','sus'),(55.44,'up','happy'),(60.77,'hang','smug'),(66.45,'point','happy')]:
        elf.arms(f(s),a); elf.face(f(s),fc)
    elf.talk(f(19.23),f(19.83)).talk(f(39.42),f(41.15)).talk(f(70.18),f(71.38))
    for s in (2,7,12,25,30,35,44,53,58,62): boy.blink(f(s)); elf.blink(f(s+1))
    elf.hop(f(22.36),.15).hop(f(55.44),.3).hop(f(56.3),.2).hop(f(70.18),.2)
    boy.hop(f(18.6),.18).hop(f(65.0),.15)
    life.shadows(chars)
    for n,h in (('wallet',.5),('coin',.22),('bill',.34),('remote',.55),('ham',.6),('slippers',.45),('sweat',.17),('knock',.42),('psst',.3),('mano',.42)):
        P[n]=js.card(n,h)
    random.seed(7)
    spots=[(c,r) for r in range(11) for c in range(-3,5)]
    for k,(c,r) in enumerate(spots):
        x=c*.33-.2+(r%2)*.16+random.uniform(-.05,.05); y=-.55-r*.33
        if abs(x-.9)<.22 and -1.1<y<-.7: continue
        o=js.card('sib',.95,(x,y,.47)); sibs.append((o,x,y,T(66.45)+r*6+random.randint(0,20),random.random()*6))
    heavy.TEXTURED={'kwall':(5,.92,1.06,.15),'kwood':(9,.8,1.12,.25),'kwood2':(9,.8,1.12,.25),'kfloor':(7,.88,1.08,.2)}
    heavy.setup(cam)

def put(n,a,b,f,x,y,z,pop=True,rot=0):
    o=P[n]; on=a<=f<b; o.hide_render=not on
    if on:
        k=min(1,.4+(f-a)/8) if pop else 1
        o.location=(x,y,z); o.scale=(k,1,k); o.rotation_euler=(0,rot,0)

def pose(f):
    boy,elf=chars; t=f/30
    # boy hides under the sink except when things vanish and return
    out=(41.82<=t<63.67)
    boy.y=-.6 if out else .15
    boy.x=-.25 if 50.02<=t<55.44 else 0
    closeup=(20.71<=t<27.26) or (34.49<=t<36.82) or (39.42<=t<41.82) or (55.44<=t<56.86)
    elf.x=1.45 if closeup else .9
    for i,ch in enumerate(chars):
        ch.pose(f); life.liven(ch,f,i)
    if not out:
        tremble=.012*math.sin(f*2.4) if 13.62<=t<20.7 else 0
        for d in (boy.legs,boy.arm,boy.head):
            for o,_ in d.values(): o.location.z-=.9; o.location.x+=tremble
        for o,_ in [boy.body]+boy.cycle: o.location.z-=.9; o.location.x+=tremble
        bpy.data.objects['shadow_boy'].hide_render=True
    else: bpy.data.objects['shadow_boy'].hide_render=False
    gone=not (4.64<=t<18.36) or t<4.64
    hide_elf=(4.64<=t<18.36) or (63.67<=t<66.45) or (60.77<=t<63.67) or (36.82<=t<39.42) or (47.97<=t<50.02)
    if hide_elf:
        for d in (elf.legs,elf.arm,elf.head):
            for o,_ in d.values(): o.hide_render=True
        for o,_ in [elf.body]+elf.cycle: o.hide_render=True
    bpy.data.objects['shadow_elf'].hide_render=hide_elf
    put('sweat',T(0),T(8.71),f,.38,-.45,1.45-.15*((f%30)/30),False) if t<8.71 else put('sweat',T(13.62),T(20.7),f,.38,-.45,1.45-.15*((f%30)/30),False)
    put('wallet',T(8.71),T(13.62),f,0,-.55,.55)
    if 11.23<=t<13.62: put('coin',T(11.23),T(13.62),f,.3,-.6,.85,rot=math.sin(f*.3)*.3)
    elif 32.35<=t<36.82: put('coin',T(32.35),T(36.82),f,.68 if t>=33 else .35+(f-T(32.35))/20*.33,-1.0,.45 if t>=33 else .75,False)
    else: put('coin',0,0,f,0,0,0)
    put('knock',T(13.62),T(15.27),f,.3,-.6,2.05)
    put('psst',T(19.23),T(20.71),f,.68,-1.0,.95)
    # things vanish one by one, then come back
    for n,a,gonea,back,x,z in (('slippers',41.82,44.78,57.0,-.7,.62),('remote',41.82,45.83,58.17,.7,.75),('ham',41.82,46.62,59.2,0,3.02)):
        if a<=t<gonea: put(n,T(a),T(gonea),f,x,-.75,z+.03*math.sin(f*.15),False)
        elif back<=t<60.77: put(n,T(back),T(60.77),f,x,-.75,z)
        else: put(n,0,0,f,0,0,0)
    if 51.47<=t<55.44: put('bill',T(51.47),T(55.44),f,.45,-.95,.82,rot=.12*math.sin(f*.2))
    elif 55.44<=t<56.86: put('bill',T(55.44),T(56.86),f,1.45,-.85,.2,False,rot=.2*math.sin(f*.5))
    else: put('bill',0,0,f,0,0,0)
    put('mano',T(70.18),TOTAL,f,0,-1.2,2.3)
    for i,p in enumerate(curt):
        shake=math.sin(f*1.3+i*3)*.14 if 63.67<=t<66.45 else 0
        p.rotation_euler=(0,shake,0)
    for o,x,y,start,ph in sibs:
        o.hide_render=f<start
        if f>=start:
            u=min(1,(f-start)/9)
            o.location=(x*u,.2+(y-.2)*u,.47+.25*math.sin(math.pi*u)+.03*abs(math.sin(f*.2+ph)))
    look.apply()
    sun=bpy.data.lights['sun']; sun.color=(1.0,.88,.72); sun.energy=2.4   # bright Christmas morning
    heavy.apply(cam,C,f)
    if os.environ.get('EMPTY'):      # empty-set still for the picture sheet
        for o in bpy.data.objects:
            if o.name.split('.')[0].split('_')[0] in ('boy','elf','shadow','sib','sweat','wallet','coin','bill','remote','ham','slippers','knock','psst','mano'): o.hide_render=True
    cam.data.dof.aperture_fstop=2.0
    if closeup: cam.data.dof.focus_distance=C.state(f)[1]-.9
