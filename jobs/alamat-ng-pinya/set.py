"""Set for Alamat ng Pinya, built from scratch: kitchen (x=0), sleeping corner (12), kubo yard (24), backyard (36), table (48)."""
import math, os, random, bpy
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

def mesh(pts,m,name='m'):
    me=bpy.data.meshes.new(name); me.from_pydata(pts,[],[tuple(range(len(pts)))]); me.materials.append(m)
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o

def build():
    random.seed(11)
    bam=mat('pbam',(205,165,95)); bam2=mat('pbam2',(178,138,75)); wood=mat('pwood',(145,95,55)); floor=mat('pfloor',(190,140,85)); floor2=mat('pfloor2',(165,118,70))
    nipa=mat('pnipa',(170,135,70)); nipa2=mat('pnipa2',(135,105,55)); clay=mat('pclay',(175,105,70)); grass=mat('pgrass',(120,170,80)); soil=mat('psoil',(130,90,60))
    frame=mat('pframe',(120,78,45)); skyw=mat('pwin',(255,214,150),glow=.6); coco=mat('pcoco',(110,70,40)); garlic=mat('pgarlic',(240,232,215)); hill=mat('phill',(100,150,95))
    mtbl=mat('ptbl',(160,105,60))

    def interior(x0):
        box((x0,1.6,2.5),(10,.2,7),bam2,line=0)
        for i in range(-13,14): box((x0+i*.34,1.47,2.5),(.27,.06,7),bam,line=.012)
        for z in (.55,3.85): box((x0,1.40,z),(9,.08,.14),wood,line=.012)
        box((x0,-2.4,-.12),(11,8,.2),floor2,line=0)
        for i in range(-12,13): box((x0+i*.42,-2.4,-.01),(.34,8,.02),floor,line=0)
    def window(x,z):
        box((x,1.38,z),(1.15,.04,1.05),skyw,line=0)
        for dx,dz,sx,sz in ((0,.55,1.3,.1),(0,-.55,1.3,.1),(-.62,0,.1,1.2),(.62,0,.1,1.2),(0,0,.05,1.05),(0,0,1.15,.05)): box((x+dx,1.33,z+dz),(sx,.07,sz),frame,line=.012)

    # kitchen
    interior(0); window(-.55,2.75)
    box((1.45,.9,.42),(1.1,.8,.84),clay)                      # dapugan
    for k in range(3): cone((1.15+k*.28,.3,.05),(1.3+k*.25,.75,.2),.09,.09,wood)
    card('flame',.34,(1.25,.46,.3)); card('flame',.26,(1.5,.47,.26)); card('palayok',.62,(1.45,.75,1.12))
    box((-1.5,1.2,1.85),(1.2,.4,.09),wood)
    for i,x in enumerate((-1.8,-1.45,-1.12)): ball((x,1.18,2.03),(.15,.15,.14),coco if i!=1 else clay)
    ball((-1.55,.85,.45),(.42,.42,.46),clay); cone((-1.55,.85,.86),(-1.55,.85,1.05),.2,.24,clay)
    for k in range(7): ball((.85+.04*(k%2),1.3,3.3-k*.14),(.09,.08,.08),garlic,line=.012)

    # sleeping corner with papag
    interior(12); window(12.6,2.9)
    box((12,.45,.92),(3.1,1.1,.16),bam)
    for i in range(-7,8): box((12+i*.2,-.11,.92),(.03,.02,.16),wood,line=0)
    for x in (10.55,13.45):
        for y in (0,.9): box((x,y,.42),(.15,.15,.84),wood)
    box((12,-.08,.42),(2.85,.02,.84),mat('punder',(62,40,30)),line=0)
    ball((12.95,.55,1.22),(.5,.3,.22),garlic)
    box((10.3,1.2,2.3),(.9,.3,.08),wood); card('palayok',.45,(10.3,1.05,2.56))

    # yard and bahay-kubo
    for x0 in (24,36):
        box((x0,-1,-.12),(11,30,.2),grass,line=0)
        for k in range(90):
            x=x0+random.uniform(-4,4); y=random.uniform(-3,6)
            cone((x,y,0),(x+random.uniform(-.04,.04),y,random.uniform(.08,.17)),.035,0,hill,line=0,verts=5)
        for dx,dz,r in ((-4,-.6,3.2),(0,-1.4,3.0),(4.2,-.5,3.3)): ball((x0+dx,14,dz),(r,1,r*.9),hill,line=0)
    for x in (22.7,23.55,24.45,25.3): box((x,2.3,.4),(.16,.16,.8),wood)
    box((24,2.6,.82),(3.1,1.2,.14),wood)
    box((24,2.8,1.65),(2.8,.8,1.55),bam2)
    for i in range(-6,7): box((24+i*.215,2.37,1.65),(.17,.05,1.55),bam,line=.012)
    box((23.45,2.31,1.5),(.62,.04,1.2),mat('pdoor',(70,48,35)),line=.015)
    box((24.65,2.31,1.85),(.72,.04,.6),skyw,line=.015)
    mesh([(21.9,1.7,2.28),(26.1,1.7,2.28),(25.2,2.9,3.75),(22.8,2.9,3.75)],nipa,'roof')
    for row in range(5):
        u=row/5; y=1.68+1.2*u; z=2.28+1.47*u; half=2.1-.9*u
        n=int(half*2/.17)
        for k in range(n+1):
            x=24-half+k*half*2/n+random.uniform(-.03,.03)
            stroke([(x,y-.03,z),(x+random.uniform(-.04,.04),y+.14,z+.2)],.028,nipa2 if (k+row)%2 else nipa)
        stroke([(24-half,y-.03,z),(24+half,y-.03,z)],.035,nipa2)
    stroke([(22.75,2.9,3.78),(25.25,2.9,3.78)],.09,wood)
    for x,h,y in ((21.9,2.6,3.2),(26.6,3.0,3.4),(29.0,2.6,2.0),(34.4,2.6,1.9),(37.7,3.0,2.3)): card('saging',h,(x,y,h/2-.1))

    # backyard: bamboo fence, soil bed
    for i in range(-14,15):
        x=36+i*.3; cone((x,1.5,0),(x,1.5,1.15+.07*(i%2)),.075,.07,bam if i%3 else bam2)
    for z in (.4,.9): box((36,1.42,z),(8.6,.06,.09),wood)
    ball((36,0,0),(1.05,.7,.16),soil)
    for k in range(14): ball((36+random.uniform(-1.2,1.2),random.uniform(-.8,.5),.04),(.09,.07,.05),soil,line=.01)

    # table with plate
    interior(48); window(47.2,2.6)
    box((48,.0,.72),(2.8,1.5,.14),mtbl)
    for x in (46.8,49.2):
        for y in (-.55,.55): box((x,y,.33),(.16,.16,.66),wood)
