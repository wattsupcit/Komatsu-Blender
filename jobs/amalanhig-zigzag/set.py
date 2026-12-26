"""Night barrio in Iloilo: wake at the bahay kubo (x=0), pig pen yard (x=14), river (x=28)."""
import math, os, random
import bpy
from toon import *
ART=os.path.join(os.path.dirname(os.path.abspath(__file__)),'art','p')
def card(name,h,loc=(0,0,0),tag=None):
    img=bpy.data.images.load(f'{ART}/{name}.png',check_existing=True); w=h*img.size[0]/img.size[1]
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    uv=me.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    m=bpy.data.materials.new('c_'+name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
    out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); cl=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); tx=N('ShaderNodeTexImage')
    tx.image=img; tx.extension='CLIP'; L=nt.links.new
    L(tx.outputs['Color'],em.inputs['Color']); L(tx.outputs['Alpha'],mx.inputs['Fac']); L(cl.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface'])
    me.materials.append(m); o=bpy.data.objects.new(tag or name,me); S.collection.objects.link(o); o.location=loc; o.visible_shadow=False
    return o
def lamp(loc,energy,color):
    l=bpy.data.lights.new('lamp','POINT'); l.energy=energy; l.color=color; l.shadow_soft_size=.2
    o=bpy.data.objects.new('lamp',l); S.collection.objects.link(o); o.location=loc
def build():
    random.seed(4)
    soil=mat('soil',(105,92,78)); grass=mat('ngrass',(58,105,80)); bam=mat('bam',(160,135,70)); bam2=mat('bam2',(120,96,52))
    nipa=mat('nipa',(135,105,60)); nipa2=mat('nipa2',(105,80,48)); wood=mat('nwood',(120,70,40)); cloth=mat('cloth',(235,232,225))
    win=mat('nwin',(255,190,80),glow=1.6); moon=mat('moon',(255,246,210),glow=1.3); star=mat('star',(255,255,230),glow=2)
    flame=mat('flame',(255,170,50),glow=4); leaf=mat('nleaf',(40,110,70)); trunk=mat('ntrunk',(95,110,60))
    water=mat('water',(40,90,150),.25); foam=mat('foam',(170,215,245),glow=.6); mud=mat('mud',(82,55,40),.4); rock=mat('rock',(105,110,125)); hill=mat('hill',(28,48,70))
    box((14,1,-.1),(22,16,.2),soil,line=0); box((11,6,-.05),(46,9,.2),grass,line=0)
    for x in range(-6,36,5): ball((x,12,0),(4,1,1.6+random.random()),hill,line=0)
    for k in range(110): ball((random.uniform(-6,36),14,random.uniform(3,10)),(.025,.025,.025),star,line=0)
    for x in (1.0,14.9,28.7): ball((x,11,4.9),(.75,.2,.75),moon,line=0)
    # bahay kubo behind the wake
    for x in (-2.2,-.75,.75,2.2): box((x,2.4,.55),(.16,.16,1.1),bam2)
    box((0,2.7,2.05),(4.7,.3,1.9),bam)
    for i in range(-11,12): box((i*.2,2.53,2.05),(.03,.02,1.85),bam2,line=0)
    for x in (-1.25,1.25): box((x,2.5,2.2),(.8,.05,.75),win); box((x,2.46,2.2),(.05,.03,.75),bam2,line=0); box((x,2.46,2.2),(.8,.03,.05),bam2,line=0)
    for k in range(5): box((0,2.55-k*.03,3.1+k*.24),(5.4-k*.85,.5,.27),nipa if k%2 else nipa2)
    for i in range(13):   # white mourning bunting
        x=-2.2+i*.37; cone((x,2.3,2.98-.1*math.sin(i/12*math.pi)),(x,2.3,2.72-.1*math.sin(i/12*math.pi)),.12,0,cloth,line=.01)
    for x in (-1.7,1.7): lamp((x,1.6,2.2),45,(1,.6,.25))
    for x in (-1.05,1.05):
        cone((x,.55,0),(x,.55,1.25),.06,.06,wood); cone((x,.55,1.25),(x,.55,1.5),.055,.05,cloth); ball((x,.55,1.6),(.045,.045,.1),flame,line=0); lamp((x,.3,1.65),16,(1,.55,.2))
    # pig pen
    box((15.2,.6,.02),(2.2,2.2,.03),mud,line=0)
    for x in (14.25,14.75,15.25,15.75,16.25): box((x,.95,.45),(.1,.1,.9),wood)
    for z in (.35,.7): box((15.25,.95,z),(2.2,.07,.1),wood)
    pen=pivot((14.2,.1,0))
    for y in (-.25,.25,.75): box((14.2,y,.4),(.1,.1,.8),wood,pen)
    for z in (.3,.62): box((14.2,.25,z),(.07,1.2,.1),wood,pen)
    # banana plants, coconut trunks
    for x,y in ((-3,3.5),(3.1,3.2),(11.6,2.6),(13.2,4),(16.6,2.8),(26,2.5),(30.6,2.8),(32,4)):
        cone((x,y,0),(x+.1,y,2.1),.14,.08,trunk)
        for a in range(6):
            an=a*1.05+x; e=(x+.1+math.cos(an)*1.0,y+math.sin(an)*.35,2.1+abs(math.sin(an*1.7))*.7)
            ball(((x+.1+e[0])/2,(y+e[1])/2,(2.1+e[2])/2),(.6,.06,.22),leaf).rotation_euler=(0,-math.atan2(e[2]-2.1,e[0]-x-.1),0)
    # river: bank on the left, water to the right
    box((26.3,.3,.425),(2.9,2.4,.85),soil)
    box((31.4,1.4,-.12),(7.3,4.4,1.76),water,line=0)
    for r in range(9):
        y=-.6+r*.45
        for x in (28.1,29.0,29.9,30.8):
            xx=x+random.uniform(-.25,.25); stroke([(xx-.18,y,.775),(xx,y,.8),(xx+.18,y,.775)],.012,foam)
    for x,y in ((27.75,-.95),(27.8,1.9),(31,2.6),(27.6,2.8)): ball((x,y,.6),(.32,.3,.22),rock)
    for x in (26.0,26.25,30.9,31.2): cone((x,2.2,.3),(x+.12,2.2,3.8),.06,.04,bam)
