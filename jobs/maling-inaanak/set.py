import math, os, bpy
from toon import *
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'art','p')

def card(name,h,loc=(0,0,0)):
    """flat cut-out prop, centred on loc, h tall"""
    img=bpy.data.images.load(f'{ART}/{name}.png',check_existing=True); w=h*img.size[0]/img.size[1]
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    uv=me.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    m=bpy.data.materials.get('c_'+name)
    if not m:
        m=bpy.data.materials.new('c_'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
        out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); cl=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); tx=N('ShaderNodeTexImage')
        tx.image=img; tx.extension='CLIP'; L=nt.links.new
        L(tx.outputs['Color'],em.inputs['Color']); L(tx.outputs['Alpha'],mx.inputs['Fac']); L(cl.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface'])
    me.materials.append(m); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); o.location=loc; o.visible_shadow=False
    return o

def build():
    wall=mat('kwall',(150,205,190)); tile=mat('ktile',(240,232,215)); floor=mat('kfloor',(196,120,85)); floor2=mat('kfloor2',(222,160,115))
    wood=mat('kwood',(190,125,70)); wood2=mat('kwood2',(150,92,52)); steel=mat('ksteel',(185,200,210),.4); dk=mat('kdark',(45,30,40))
    cur=mat('kcur',(240,180,60)); sky=mat('ksky',(175,222,255),glow=.5); frame=mat('kframe',(250,245,235))
    box((0,1.3,3),(16,.2,8),wall,line=0)
    box((0,.5,-.1),(16,14,.2),floor,line=0)
    for i in range(-8,9):
        for j in range(-6,3):
            if (i+j)%2: box((i*.8,j*.8,.002),(.8,.8,.002),floor2,line=0)
    for i in range(-12,13):                     # backsplash tiles
        for j in range(3): box((i*.42,1.19,2.2+j*.42),(.39,.02,.39),tile,line=0)
    # sink counter with an open, curtained space under it
    for x in (-1.0,1.0): box((x,.15,.9),(.3,1.0,1.8),wood)
    box((0,.15,1.91),(2.45,1.15,.22),wood2)
    box((0,.72,.9),(1.75,.05,1.8),dk,line=0)
    box((0,.1,2.04),(1.0,.6,.05),steel)
    stroke([(0,.45,2.0),(0,.45,2.45),(0,.2,2.5),(0,.1,2.35)],.045,steel)
    curt=[]
    for s in (-1,1):
        p=pivot((s*.82,-.4,1.78))
        for k in range(3): ball((s*(.82-k*.09),-.4-.01*k,1.2),(.07,.05,.58),cur,p)
        curt.append(p)
    box((0,-.4,1.79),(1.75,.05,.06),steel)
    for x in (-2.25,2.25):
        box((x,.35,.85),(2.0,.8,1.7),wood); box((x,.35,1.76),(2.1,.9,.14),wood2)
        for dx in (-.5,.5): box((x+dx,-.08,.85),(.85,.04,1.4),wood2); ball((x+dx*.4,-.14,.95),(.05,.05,.05),steel)
    # window, parol
    box((-.9,1.17,3.75),(1.5,.04,1.5),sky,line=0)
    for x,z,sx,sz in ((-.9,4.53,1.65,.1),(-.9,2.97,1.65,.1),(-1.68,3.75,.1,1.65),(-.12,3.75,.1,1.65),(-.9,3.75,.05,1.5)): box((x,1.12,z),(sx,.08,sz),frame)
    card('parol',1.15,(-.9,1.02,3.75))
    box((1.1,1.1,3.55),(1.3,.3,.08),wood2)
    for x,c in ((.75,(235,90,70)),(1.1,(250,200,70)),(1.45,(90,150,220))):
        cone((x,1.08,3.6),(x,1.08,4.0),.13,.11,mat(f'jar{x}',c))
    # front door, right side
    box((4.6,1.12,1.7),(1.5,.1,3.4),wood2); ball((4.05,1.0,1.6),(.09,.09,.09),steel)
    return curt
