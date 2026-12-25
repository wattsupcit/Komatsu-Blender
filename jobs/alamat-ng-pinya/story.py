"""Ang Batang Nagkaroon ng Isandaang Mata. 69.07 s, no SRT (times from pauses)."""
import math, os
import bpy
import sets, rig, camera, life, look, heavy
from toon import lin, mat, ball, cone
import importlib.util
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('jobset',HERE+'/set.py'); js=importlib.util.module_from_spec(spec); spec.loader.exec_module(js)
TOTAL = 2072
T=lambda s:int(round(s*30))
# start s, camera from (x, distance, height), to
SHOTS=[
 (0,(0,8.2,1.35),(0,7.2,1.35)),            # 1 hook
 (4.49,(24,10.5,2.1),(24,8.8,1.75)),       # 2 kubo, Aling Rosa
 (9.26,(0,9.2,1.45),(0,8.7,1.4)),          # 3 unica hija
 (11.84,(0,7.6,1.35),(0,7.0,1.3)),         # 4 walis
 (15.96,(12,8.2,1.65),(12,7.2,1.75)),      # 5 sick
 (19.34,(12,9.0,1.6),(11.95,8.6,1.6)),     # 6 lugaw
 (22.59,(0,7.8,1.3),(0,7.4,1.25)),         # 7 palayok
 (24.89,(.05,7.7,1.2),(.05,7.4,1.15)),     # 8 right in front
 (26.23,(0,7.2,1.3),(0,6.8,1.25)),         # 9 bigas
 (28.15,(.02,6.5,1.2),(.02,6.2,1.2)),      # 10 already holding it
 (29.40,(0,7.0,1.35),(0,6.7,1.35)),        # 11 sandok
 (31.54,(24,9.5,3.1),(24,9.0,3.15)),       # 12 roof
 (32.73,(12.1,10.0,1.35),(12.1,9.2,1.3)),  # 13 under the bed
 (34.10,(26.6,12.6,1.5),(26.6,11.9,1.5)),  # 14 carabao ear
 (36.65,(.05,9.7,1.45),(.05,9.2,1.4)),         # 15 Nanay stands
 (38.45,(-.2,8.4,1.8),(-.2,7.9,1.85)),     # 16 the curse
 (42.13,(0,7.6,1.2),(0,6.6,1.05)),          # 17 hush, poof
 (44.73,(0,8.2,1.35),(0,7.4,1.3)),         # 18 gone
 (46.33,(24,10.0,1.8),(24,9.4,1.75)),      # 19 searching
 (49.00,(36,6.5,1.1),(36,5.2,.9)),         # 20 sprout
 (52.11,(36,7.4,1.35),(36,6.6,1.3)),       # 21 pineapple
 (55.96,(36,6.6,1.08),(36,6.2,1.08)),        # 22 eyes
 (56.39,(36,9.2,1.45),(36,8.6,1.4)),       # 23 Pinang?
 (60.59,(36,9.2,1.4),(36,8.9,1.4)),        # 24 pinya
 (63.82,(36,6.6,1.12),(36,6.1,1.08)),       # 25 sees everything
 (66.77,(48,6.6,1.75),(48,5.6,1.75)),      # 26 merienda
]
BEATS=[(T(s),0,a,b,0) for s,a,b in SHOTS]
SHAKES=[(T(1.83),.04,12),(T(38.45),.08,24),(T(40.33),.06,20),(T(43.68),.05,12),(T(55.96),.06,16),(T(68.4),.05,14)]
C=camera.Camera(BEATS,SHAKES,total=TOTAL)
CUTS={b[0] for b in BEATS}
chars=[]; P={}; GRADE=[]; BG=[]

def shot(t): return max(i for i,s in enumerate(SHOTS) if i==0 or T(t)>=T(s[0]))+1

def setup():
    global cam
    cam=sets.stage(); look.setup(0)
    js.build()
    grey=mat('pkalabaw',(105,100,115))
    ball((27.35,.45,.72),(.85,.45,.5),grey)
    for x in (26.8,27.2,27.65,28.0): cone((x,.35,0),(x,.35,.55),.11,.14,grey)
    rig.ROOT=HERE+'/art/chars'
    rosa=rig.Char('rosa',0,y=-.2,H=3.15); pin=rig.Char('pinang',0,y=-.35,H=2.5)
    chars[:]=[rosa,pin]
    for s,a,f in [(0,'hang','deadpan'),(4.9,'up','happy'),(6.9,'hip','happy'),(9.26,'cheek','happy'),(15.96,'hang','blink'),(17.21,'cheek','blink'),
                  (19.34,'point','blink'),(20.6,'point','deadpan'),(32.73,'cheek','blink'),(36.65,'hip','sus'),(38.45,'up','sus'),(42.13,'hip','sus'),
                  (44.73,'cheek','shock'),(46.33,'hang','smug'),(56.39,'cheek','shock'),(58.99,'cheek','smug'),(60.59,'hang','smug'),(62.4,'up','happy')]:
        rosa.arms(T(s),a); rosa.face(T(s),f)
    for s,a,f in [(0,'cheek','sus'),(2.6,'cheek','shock'),(9.26,'hang','happy'),(10.72,'hip','happy'),(11.84,'hang','smug'),(13.43,'cheek','sus'),
                  (19.34,'hang','smug'),(22.59,'up','sus'),(24.89,'hang','sus'),(26.23,'hang','sus'),(28.15,'hang','blink'),(29.40,'point','sus'),
                  (31.54,'cheek','sus'),(32.73,'hang','shock'),(34.10,'hang','sus'),(35.98,'hang','happy'),(36.65,'hang','smug'),(38.45,'hang','shock'),
                  (42.13,'cheek','shock'),(43.0,'up','shock')]:
        pin.arms(T(s),a); pin.face(T(s),f)
    rosa.talk(T(19.34),T(21.95)).talk(T(46.4),T(48.3)).talk(T(58.01),T(58.56))
    pin.talk(T(22.59),T(24.41)).talk(T(26.23),T(27.8)).talk(T(29.40),T(31.1))
    x=rosa.walk(T(46.33),23.35,24.5); rosa.walk(x+4,24.5,23.7,speed=.8)
    for s in (3.5,7,10,13,18,23,27,33,37,57,61): rosa.blink(T(s)); pin.blink(T(s+.4))
    rosa.hop(T(7.93),.18).hop(T(36.65),.15).hop(T(62.4),.15)
    pin.hop(T(10.72),.22).hop(T(29.4),.12)
    life.shadows(chars)
    def add(key,name,h): P[key]=js.card(name,h)
    for i in range(12): add(f'eye{i}','eye',.27)
    for n,h in (('walis',1.8),('q',.5),('arrow',.62),('palayok',.72),('bigas',.82),('sandok',.8),('blanket',.95),('cloth',.16),('sweat',.2),('lugaw',.8),
                ('carabao',1.9),('carabao_side',1.9),('anger',.42),('poof',2.2),('ribbon',.24),('moon',.8),('sprout',.9),('leaves',.75),('pinya_word',.5),('slices',.55),('fork',.75)):
        add(n,n,h)
    for i in range(3): add(f'heart{i}','heart',.26); add(f'spark{i}','spark',.3)
    for n in ('pine','pine_closed','pine_eyes','pine_left','pine_right','pine_down'): add(n,n,2.2)
    GRADE[:]=[n for n in bpy.context.scene.node_tree.nodes if n.type=='COLORBALANCE']
    BG[:]=[n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND']
    heavy.TEXTURED={'pbam':(7,.85,1.12,.2),'pbam2':(7,.85,1.1,.2),'pfloor':(6,.85,1.12,.2),'pfloor2':(6,.85,1.1,.2),
                    'pnipa':(14,.7,1.25,.4),'pgrass':(3,.75,1.2,.3),'psoil':(9,.7,1.2,.4),'pclay':(8,.85,1.1,.2),'ptbl':(8,.8,1.15,.25)}
    heavy.setup(cam)

def cards(ch):
    return [o for d in (ch.legs,ch.arm,ch.head) for o,_ in d.values()]+[ch.body[0]]+[o for o,_ in ch.cycle]

def put(key,x,y,z,s=1.0,rot=0.0):
    o=P[key]; o.hide_render=False; o.location=(x,y,z); o.scale=(s,1,s); o.rotation_euler=(0,math.radians(rot),0)

def pop(f,s,n=7):
    u=(f-T(s))/n
    return 0.0 if u<0 else 1.0 if u>=1 else u*(1+1.3*(1-u))

def place(ch,i,f,st):
    """st = None (not in shot) or (x, y, raise, lean degrees, facing)"""
    blob=bpy.data.objects['shadow_'+ch.name]
    if st is None:
        ch.pose(f); life.liven(ch,f,i)
        for o in cards(ch): o.hide_render=True
        blob.hide_render=True; return
    x,y,dz,ang,face=st
    walking=any(a<=f<b for a,b,_,_ in ch.walks)
    ch.x,ch.y,ch.facing=x,y,face
    keep=ch.walks
    if not walking: ch.walks=[]
    ch.pose(f); life.liven(ch,f,i)
    ch.walks=keep
    blob.hide_render=bool(dz or ang)
    if dz or ang:
        c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); cx=ch.body[0].location.x
        for o in cards(ch):
            dx,h=o.location.x-cx,o.location.z
            o.location.x=cx+dx*c+h*s; o.location.z=dz-dx*s+h*c
            o.rotation_euler.y+=math.radians(ang)

def eyes_ring(f,t0,cx,lift=0):
    spots=[(-.68,.5),(.68,.7),(-.7,1.25),(.7,1.45),(-.66,2.0),(.66,2.15),(-.42,2.55),(.42,2.6),(0,2.68),(-.7,.0+.15),(.7,.2),(-.2,2.35)]
    for i,(x,z) in enumerate(spots[:11]):
        k=pop(f,t0+i*.09)
        if k: put(f'eye{i}',cx+x,-.6,lift+z*(1-lift/2.7)+.03*math.sin(f*.12+i),k,8*math.sin(f*.07+i*2))

def mood(t):
    gain,sky=(1.03,1.0,.96),(105,180,245)
    if 15.96<=t<22.59 or 32.73<=t<34.10: gain=(.96,.97,.99)
    if 38.45<=t<42.13: gain,sky=(1.18,.82,.72),(200,90,70)
    if 42.13<=t<46.33: gain,sky=(.72,.78,1.0),(90,110,160)
    if 46.33<=t<52.11: gain,sky=(1.0,.82,.86),(235,140,115)
    if 52.11<=t<56.39: gain,sky=(1.1,.98,.8),(250,175,100)
    if 56.39<=t<63.82: gain,sky=(1.04,.9,.9),(240,155,120)
    if t>=63.82: gain,sky=(1.06,1.03,.96),(110,190,250)
    for g in GRADE: g.gain=gain
    BG[0].inputs['Color'].default_value=lin(sky)
    nt=bpy.context.scene.node_tree
    for nd in nt.nodes:
        if nd.type=='MIX_RGB' and nd.blend_type=='MIX': nd.inputs[2].default_value=lin(sky)
        if nd.type=='MATH' and nd.operation=='MULTIPLY': nd.inputs[1].default_value=.22

def pose(f):
    rosa,pin=chars; t=f/30; n=shot(t)
    for o in P.values(): o.hide_render=True
    r=p=None
    wob=lambda a,w=.15: a*math.sin(f*w)
    if n==1:
        p=(0,-.35,0,0,-1 if .6<=t<1.2 else 1)
        eyes_ring(f,1.83,0)
    elif n==2: r=(24,-.2,0,0,1)
    elif n==3:
        r=(-.45,-.2,0,0,1); p=(.5,-.35,0,0,1)
        for i,(x,z) in enumerate(((.3,2.35),(.72,2.55),(.52,2.8))):
            k=pop(f,9.6+i*.25)
            if k: put(f'heart{i}',x,-.6,z+.05*math.sin(f*.2+i),k)
    elif n==4:
        p=(-.1,-.35,0,0,1); put('walis',.40,-.55,1.2,1,180+wob(6,.2))
        if t>=13.43: put('q',-.62,-.6,2.35,pop(f,13.43))
    elif n in (5,6):
        x=12 if n==5 else 12.45
        r=(x,.02,.2,7,1)
        put('blanket',x,-.45,.86)
        put('cloth',x+.3,-.5,2.47,1,8)
        if n==5: put('sweat',x+.52,-.5,2.25-.2*((f%36)/36))
        else:
            p=(11.55,-.55,0,0,1)
            if t>=20.1: put('lugaw',11.55,-.7,2.65,pop(f,20.1))
    elif n in (7,8):
        p=(-.35,-.35,0,0,-1); put('palayok',.45,-.55,.36)
        if n==7: put('q',-.68,-.6,2.3,pop(f,22.9))
        else: put('arrow',.45,-.7,1.2+.08*abs(math.sin(f*.3)),pop(f,24.89,5))
    elif n in (9,10):
        p=(-.05,-.3,0,0,1); put('bigas',0,-.55,.72,1,wob(3,.3))
        if n==9: put('q',-.6,-.6,2.25,pop(f,26.6))
        else: put('arrow',.45+.05*abs(math.sin(f*.3)),-.7,.72,pop(f,28.15,5)*.8,90)
    elif n==11:
        p=(-.05,-.35,0,0,1); put('sandok',.5,-.75,1.95+(.28*math.sin(math.pi*(f-T(29.4))/10) if f-T(29.4)<10 else 0),1,35)
    elif n==12: p=(24,1.0,2.42,0,-1 if t>=32.1 else 1)
    elif n==13:
        r=(12,.02,.2,7,1); p=(12.1+wob(.35,.2),-.45,-1.32,0,-1 if t<33.4 else 1)
        put('blanket',12,-.3,1.18,.85); put('cloth',12.3,-.4,2.47,1,8)
    elif n==14:
        p=(25.5,-.25,0,32+wob(3,.25),1)
        put('carabao_side' if t>=35.98 else 'carabao',27.0,-.12,1.25,1,wob(2,.1))
    elif n==15: r=(-.45,-.2,0,0,1); p=(.52,-.35,0,0,1)
    elif n==16:
        r=(-.2,-.2,0,0,1)
        for x,z,s0 in ((-.7,2.65,38.6),(.3,2.75,38.9)):
            k=pop(f,s0)
            if k: put('anger',x,-.6,z,k*(1+.12*math.sin(f*.7)))
        if t>=40.33: eyes_ring(f,40.33,-.2,.45)
    elif n==17:
        if t<43.9: p=(0,-.35,0,wob(4,1.6) if t>=43.0 else 0,1)
        if t>=43.68:
            k=pop(f,43.68,6); put('poof',0,-.8,1.15+.3*max(0,t-44.1),k*max(.05,1-max(0,t-44.15)*1.7))
            if t>=44.2: put('ribbon',0,-.6,.14); put('sandok',.42,-.55,.1,1,82)
    elif n==18:
        r=(-.5,-.2,0,0,1); put('ribbon',.25,-.6,.14); put('sandok',.55,-.5,.1,1,82)
    elif n==19:
        a,b=rosa.walks[1][0],rosa.walks[1][1]
        r=(23.35 if f<rosa.walks[0][0] else 24.5 if f<a else 23.7,-.2,0,0,1 if f<a else -1)
        put('moon',22.9,6,3.7)
    elif n==20:
        k=.18+.82*min(1,max(0,(t-49.3)/2.4))
        put('sprout',36,-.3,.12+.42*k,k,wob(3,.1))
        put('leaves',36,-.2,.32,.45+.3*k)
    elif n in (21,22):
        eyes=t>=55.96
        k=pop(f,52.11,10) if not eyes else 1+.1*max(0,1-(t-55.96)*4)
        put('pine_eyes' if eyes else 'pine',36,-.25,.1+1.04*k,k,wob(1.5,.09))
        put('leaves',36,-.12,.3)
        if 53.07<=t<55.9:
            for i,(x,z) in enumerate(((35.5,2.05),(36.55,2.2),(36.45,1.55))):
                q=pop(f,53.07+i*.2)
                if q: put(f'spark{i}',x,-.6,z,q*(.8+.3*math.sin(f*.4+i*2)),f*3%360)
    elif n in (23,24):
        r=(35.65,-.2,0,8 if 60.59<=t<62.4 else 0,1)
        e='pine_closed' if 60.59<=t<61.9 else 'pine_left' if t>=58.56 else 'pine_eyes'
        put(e,36.44,-.25,1.14,1,wob(1.5,.09)); put('leaves',36.44,-.12,.3)
        if t>=62.4: put('pinya_word',36,-.9,2.62,pop(f,62.4))
    elif n==25:
        e='pine_left' if 64.3<=t<65.0 else 'pine_right' if 65.0<=t<65.7 else 'pine_down' if 65.7<=t<66.2 else 'pine_eyes'
        if 63.82<=t<64.3: e='pine_closed'
        put(e,36,-.25,1.14,1,wob(1.5,.09)); put('leaves',36,-.12,.3)
    else:
        e='pine_down' if 67.76<=t<68.4 else 'pine_eyes'
        put(e,48,.3,.79+.945*(2.0/2.2),2.0/2.2,wob(1.2,.09))
        put('slices',47.97,-.45,.88)
        lift=max(0,min(1,(t-67.9)/.5))
        put('fork',48.28+.08*lift,-.6,1.3+.3*lift,1,35)
    place(rosa,0,f,r); place(pin,1,f,p)
    if n==19 and any(a<=f<b for a,b,_,_ in rosa.walks):     # keep crying while walking
        o=rosa.head['smug'][0]; o.hide_render=False
    if os.environ.get('EMPTY'):
        for o in list(P.values())+cards(rosa)+cards(pin): o.hide_render=True
        for c in chars: bpy.data.objects['shadow_'+c.name].hide_render=True
    look.apply()
    sun=bpy.data.lights['sun']; sun.color=(1.0,.86,.68); sun.energy=2.3
    mood(t)
    bpy.data.objects['fill'].location.x=SHOTS[n-1][1][0]-3
    heavy.apply(cam,C,f)
    if f in CUTS or f+1 in CUTS: bpy.context.scene.render.use_motion_blur=False
    cam.data.dof.aperture_fstop=2.0
