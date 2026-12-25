"""Every clay picture in the app, modelled. One job a picture; `pack.py` cuts them for the app.

    CLAY_WORK=/tmp/kidtropy-clay python skin.py        # once: the thumbprints
    CLAY_WORK=/tmp/kidtropy-clay python shapes.py         # whatever is not made yet
    CLAY_WORK=/tmp/kidtropy-clay python shapes.py star a_*  # these again
    python pack.py

A picture is drawn in a square 240 by 240: x runs from -120 to 120, z (up) from 0 to 240, and
y is the depth, smaller toward the eye.
"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clay import *

YEL,YD='#ffb700','#ee8a00'; BLU,BLD='#2f86d6','#1f63ad'; GRN,GRD='#63b43e','#4b9a30'; CREAM='#fff0d2'; DARK='#43302b'; CHOC='#3b2114'
RED,REDD='#e2383b','#b8262c'; PINK='#f0709b'; ORG='#ff7d1c'; PUR='#8d5bd0'; TEAL='#1fa79c'; GR2='#3fae6a'; WOOD='#d99a5b'; GLASS='#c9e9f5'; GREY='#a9a49c'; WHITE='#fffaf0'
RB=[RED,ORG,'#ffb700',GR2,BLU,PUR,PINK]
INK=dict(bump=.2,rough=.35,lump=0,voxel=1.2)
want=sys.argv[1:]
def job(name,x=-142,z=-20,w=284,h=284,q=1.15,**k):
    def d(f):
        if want and not any(name==a or (a.endswith('*') and name.startswith(a[:-1])) for a in want): return f
        if not want and os.path.exists(OUT+name+'.png'): return f
        reset(); random.seed(sum(map(ord,name))); f(); shoot(name,x,z,w,h,q,**k); return f
    return d
def on(x,z,cx,cz,cy,rx,ry,rz): return cy-ry*math.sqrt(max(0,1-((x-cx)/rx)**2-((z-cz)/rz)**2))   # the front of an egg
def egg(cx,cz,cy,rx,ry,rz,rot=0): return ball(cx,cz,1,cy,rx,ry,rz,rot)
def spot(x,z,r,y,c,sz=1,sx=1,rot=0): return clay(ball(x,z,r,y,sx,.35,sz,rot),c,lump=1.2,voxel=1.8)
def smile(x,z,r,y,a=.5,t=3.6,c=DARK): return clay(cap([(x-r,z+r*a,y),(x,z-r*a*.45,y-1),(x+r,z+r*a,y)],t),c,**INK)
def eye(x,z,r,y,dx=0,dz=0):
    clay(ball(x,z,r,y,1,.7,1),WHITE,lump=.5,bump=.3,rough=.35,voxel=1.4)
    clay(ball(x+dx,z+dz,r*.6,y-r*.52,1,.5,1),'#1d100c',lump=0,bump=.05,rough=.16,voxel=1)
    clay(ball(x+dx-r*.2,z+dz+r*.24,r*.17,y-r*.84,1,.5,1),'#ffffff',lump=0,bump=0,voxel=.8)
def eyes(e,z,r,y,dx=0,dz=0,x=0):
    for s in (-1,1): eye(x+s*e,z,r,y,dx,dz)
def nose(x,z,y,r=11,c=DARK): clay(ball(x,z,r,y,1.3,.7,.85),c,lump=.3,bump=.3,rough=.35,voxel=1.4)
def cheeks(e,z,y,c=PINK,r=12):
    for s in (-1,1): clay(ball(s*e,z,r,y,1,.4,.8),c,lump=.4,voxel=1.6)
def wheel(x,z,r,y=-34,hub=CREAM,depth=34,tread=False):
    clay(slab([(x+math.cos(i*math.pi/6)*r,z+math.sin(i*math.pi/6)*r) for i in range(12)],depth,min(11,r*.34),y=y),DARK,lump=1.2)
    if tread:
        for i in range(14): a=i*math.pi/7; clay(box(x+math.cos(a)*r,z+math.sin(a)*r,9,11,depth+2,3.5,y=y,rot=a),DARK,lump=.4,voxel=1.6,smooth=2)
    clay(ball(x,z,r*.46,y-depth/2+2,1,.5,1),hub,lump=.8,voxel=1.6)
def star(cx,cz,r1,r2,n=5): return [(cx+math.sin(i*math.pi/n)*(r2 if i%2 else r1),cz+math.cos(i*math.pi/n)*(r2 if i%2 else r1)) for i in range(2*n)]
def turn(a,cx,cz):  # points round a middle
    c,s=math.cos(a),math.sin(a); return lambda u,v:(cx+u*c-v*s,cz+u*s+v*c)
def tilt(a,cx=0,cz=120):  # everything made so far, turned
    from mathutils import Matrix
    M=Matrix.Translation((cx/U,0,cz/U))@Matrix.Rotation(-a,4,'Y')@Matrix.Translation((-cx/U,0,-cz/U))
    for o in bpy.context.scene.objects:
        if o.type=='MESH': o.data.transform(M); o.data.update()

def tri(a,b,c,r=14,d=60,y=0):  # a triangle with round corners
    m=((a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3); P=[]
    for p in (a,b,c): l=math.dist(p,m); P.append((p[0]+(m[0]-p[0])*r*1.7/l,p[1]+(m[1]-p[1])*r*1.7/l))
    return [*cap([P[0],P[1]],r,y=y,smooth=False),*cap([P[1],P[2]],r,y=y,smooth=False),*cap([P[2],P[0]],r,y=y,smooth=False),slab(P,min(d,r*1.9),4,y=y,smooth=False)]
# ------------------------------------------------------------ home: the games, the themes, the sections
@job('star')
def _(): clay(slab(star(0,112,112,53),58,20,smooth=False),YEL,lump=2.2,smooth=12,voxel=2.4)
@job('lock')
def _():
    clay(cap([(-44,110,8),(-44,168,8),(-31,200,8),(0,214,8),(31,200,8),(44,168,8),(44,110,8)],15),GREY,lump=1.4)
    clay(box(0,68,168,128,76,28),YEL,lump=2.8); clay(ball(0,82,20,-40,1,.4,1),DARK,lump=.5,voxel=1.6); clay(slab([(-8,80),(8,80),(15,38),(-15,38)],12,4,y=-41,smooth=False),DARK,lump=.4,voxel=1.4)
@job('house')
def _():
    clay(box(58,168,30,72,34,8,y=10),RED,lump=1.2); clay(box(0,68,168,128,90,16),CREAM,lump=2.4)
    clay([*cap([(-104,112,-6),(0,202,-6)],19),*cap([(0,202,-6),(104,112,-6)],19)],RED,lump=1.6); clay(slab([(-84,116),(84,116),(0,192)],80,8,smooth=False),CREAM,lump=1)
    clay(box(-34,44,48,82,20,10,y=-46),BLD,lump=1); clay(ball(-20,44,5,-60),YEL,lump=.2,voxel=1.2)
    clay(box(38,70,50,48,18,9,y=-44),GLASS,lump=.8); clay(cap([(38,48,-55),(38,92,-55)],4),WOOD,lump=.3); clay(cap([(15,70,-55),(61,70,-55)],4),WOOD,lump=.3)
@job('rainbow')
def _():
    for i,c in enumerate(RB[:6]):
        r=112-i*13.500; clay(cap([(math.cos(a)*r,46+math.sin(a)*r*1.18,0) for a in [math.pi*k/12 for k in range(13)]],8.4),c,lump=1,voxel=1.8)
    for s in (-1,1): clay([ball(s*76,40,34,-14,1.2,.8,.95),ball(s*104,34,24,-14),ball(s*50,32,24,-14),ball(s*84,58,26,-14)],'#fffaf0',lump=2.4,smooth=8)
def crayon(c,d,x=0,z=0,a=0,k=1,y=0):
    n=len(bpy.context.scene.objects); P=lambda q,w:(x+q*k,z+w*k)
    os_=[clay(box(x,z-18*k,58*k,150*k,56*k,13*k,y=y),c,lump=1.6)]
    os_+=[clay(slab([P(-24,54),P(24,54),P(10,104),P(-10,104)],42*k,9*k,y=y,smooth=False),c,lump=1,voxel=1.8,smooth=9)]
    for w in (-72,34): os_+=[clay(cap([(x-28*k,z+w*k,y-25*k),(x,z+w*k,y-32*k),(x+28*k,z+w*k,y-25*k)],6*k),d,lump=.6)]
    from mathutils import Matrix
    M=Matrix.Translation((x/U,0,(z-80*k)/U))@Matrix.Rotation(-a,4,'Y')@Matrix.Translation((-x/U,0,-(z-80*k)/U))
    for o in os_: o.data.transform(M)
@job('crayons')
def _(): crayon(BLU,BLD,-26,96,.42,1,20); crayon(YEL,'#e08f00',26,96,-.42,1,20); crayon(RED,REDD,0,108,0,1.1,-40)
@job('note')
def _():
    clay([*cap([(-46,58),(-46,196)],11),*cap([(70,78),(70,218)],11),*cap([(-46,190),(70,214)],20),*cap([(-46,176),(70,200)],16)],PUR,lump=1.4)
    for x,z in ((-70,46),(46,66)): clay(ball(x,z,42,-8,1.12,.8,.84,rot=.3),PUR,lump=2)
def mic(tilted=True):
    clay(cap([(0,14),(0,128)],[20,33]),BLU,lump=1.8); clay(box(0,142,92,24,86,10),YEL,lump=1.2); clay(ball(0,188,54),'#d9d4cc',lump=1.4)
    for k in range(-3,4):
        q=lambda r:math.sqrt(max(4,r*r-(k*15)**2)); clay(cap([(-q(52),188+k*15,-6),(0,188+k*15,-q(53)-1),(q(52),188+k*15,-6)],3),'#8b847a',lump=.2,voxel=1.4)
@job('mic')
def _(): mic(); tilt(-.5)
SK,SKD='#ffc23a','#f0a21a'
@job('point')
def _():
    clay([*cap([(-22,96,0),(-22,214,0)],25)],SK,lump=1.6); clay([ball(14,72,72,10,1.05,.62,.86),*cap([(-40,96,0),(-88,112,-8)],[30,20])],SK,lump=2,smooth=10)
    for i,x in enumerate((26,64,94)): clay([*cap([(x,124-i*13,-20),(x-3,74-i*3,-40)],[24-i*2,20-i*2])],SK,lump=1.2)
    clay(cap([(-52,20,0),(60,20,0)],24),BLU,lump=1.4)
def block(ch,c,x,z,s=100,y=0):
    clay(box(x,z,s,s,s*.8,15,y=y),c,lump=2.2); clay(text(ch,s*.86,20,5,y=y-s*.42,x=x,z=z-s*.32,fat=-1),CREAM,voxel=1.2,smooth=3,lump=.4,bump=.6)
@job('numbers')
def _(): block('1',BLU,-56,54); block('2',RED,56,54); block('3',GR2,0,162)
@job('letters')
def _():
    for ch,c,x,z in (('A',RED,0,118),('B',BLU,-56,6),('C',YEL,58,6)): clay(text(ch,140,50,11,x=x,z=z,fat=-2),c,voxel=1.8,smooth=5,lump=2.4)
@job('palette')
def _():
    clay(slab([(-108,104),(-86,178),(-10,214),(76,190),(110,126),(92,72),(40,78),(18,62),(26,30),(-14,14),(-78,38)],36,14,hole=[(44,112),(62,126),(80,112),(62,96)]),WOOD,lump=2.4)
    for x,z,c in ((-66,92,RED),(-60,146,YEL),(-8,176,GR2),(50,164,BLU),(-28,52,PUR)): clay(ball(x,z,24,-20,1,.6,.95),c,lump=1.6)
@job('bone')
def _():
    P=turn(.75,0,114); o=cap([P(-62,0),P(62,0)],23)
    for u in (-76,76):
        for v in (-25,25): o.append(ball(*P(u,v),32))
    clay(o,CREAM,lump=2.6)
@job('flag')
def _():
    clay(cap([(-86,8,6),(-86,226,6)],10),WOOD,lump=1); clay(ball(-86,230,15,6),RED,lump=.6)
    f=lambda x:10*math.sin(x/34)
    for i in range(5):
        for j in range(4):
            x=-58+i*37; clay(box(x,190-j*34+f(i*37),37,34,24,6,y=-6+6*math.sin(i*1.2)),CHOC if (i+j)%2 else WHITE,lump=.8,voxel=1.6,smooth=3)
@job('racecar',z=-60)
def _():
    clay([slab([(-112,40),(-108,78),(-52,84),(0,92),(62,78),(116,56),(116,34),(54,24),(-54,24)],84,17)],RED,lump=2.4); clay(slab([(-42,80),(-30,114),(6,122),(40,84)],62,14),GLASS,lump=1.2); clay(cap([(-94,76),(-94,108)],7),DARK,lump=.4); clay(box(-94,110,46,15,100,6),YEL,lump=1)
    clay(ball(-2,57,24,-40,1,.3,1),CREAM,lump=.8); clay(text('1',40,10,3,y=-50,x=-3,z=43,fat=-.5),DARK,voxel=1,smooth=3,lump=.2); wheel(-66,32,35); wheel(72,32,35)
@job('controller')
def _():
    clay([egg(0,132,0,86,34,48),*cap([(-70,130),(-88,64)],[46,28]),*cap([(70,130),(88,64)],[46,28])],PUR,lump=2.4,smooth=16)
    clay([box(-54,136,54,20,14,6,y=-48),box(-54,136,20,54,14,6,y=-48)],DARK,lump=.6,voxel=1.6)
    for a,c in ((0,RED),(1,YEL),(2,GR2),(3,BLU)): clay(ball(56+math.cos(a*math.pi/2)*21,136+math.sin(a*math.pi/2)*21,11.5,-46,1,.7,1),c,lump=.5,voxel=1.5)
@job('target')
def _():
    disc=lambda r,y,c,d: clay(slab([(math.cos(i*math.pi/8)*r-8,108+math.sin(i*math.pi/8)*r) for i in range(16)],d,10,y=y),c,lump=1.4)
    disc(104,0,RED,40); disc(74,-14,WHITE,30); disc(46,-24,RED,28); disc(19,-32,YEL,24)
    clay(cap([(-8,108,-52),(84,196,-60)],8),DARK,lump=.4)
    clay([slab([(58,170),(66,212),(100,244),(104,206)],14,5,y=-60,smooth=False),slab([(58,170),(96,178),(130,212),(104,206)],14,5,y=-62,smooth=False)],BLU,lump=.6,smooth=5,voxel=1.6)
def book(x,z,w,h,c,d,y=0):
    clay(box(x+6,z,w-16,h-16,80,5,y=y),'#fff6e2',lump=.8); clay([box(x,z+h/2-5,w,12,94,5,y=y),box(x,z-h/2+5,w,12,94,5,y=y),box(x-w/2+7,z,16,h,94,7,y=y)],c,lump=1.2,voxel=1.8)
    clay(cap([(x-w/2+1,z-h*.18,y-49),(x-w/2+1,z+h*.18,y-49)],5),d,lump=.3)
@job('books')
def _():
    book(4,30,206,56,BLU,YEL); book(-10,90,184,56,RED,YEL); book(10,150,176,52,GR2,YEL); clay(ball(8,204,28,-6,1.05,1,.94),RED,lump=1.4); clay(cap([(8,226,-6),(14,240,-6)],4.5),CHOC,lump=.2); clay(ball(28,238,12,-8,1.3,.5,.6,rot=.4),GRN,lump=.4)
@job('toolbox')
def _():
    clay(cap([(-48,150),(-48,190),(-36,204),(36,204),(48,190),(48,150)],13),DARK,lump=1); clay(box(0,58,224,112,90,20),RED,lump=2.6); clay(box(0,138,228,48,94,18),REDD,lump=2)
    for x in (-62,62): clay(box(x,112,34,42,18,8,y=-48),YEL,lump=.8)
@job('check')
def _(): clay(box(0,112,212,212,70,40),GR2,lump=3,voxel=2.8); clay(cap([(-56,110,-44),(-18,70,-46),(60,156,-44)],17,smooth=False),WHITE,lump=1)
@job('truck')
def _():
    clay(box(-4,50,224,24,80,10),DARK,lump=1); clay(box(-38,128,150,140,96,20),YEL,lump=2.8); clay(box(-38,128,104,18,12,6,y=-48),YD,lump=.6); clay(box(-38,92,104,18,12,6,y=-48),YD,lump=.6); clay(box(-38,164,104,18,12,6,y=-48),YD,lump=.6)
    clay(slab([(42,52),(42,150),(56,162),(84,160),(100,118),(116,104),(118,60),(100,50)],94,18),RED,lump=2.2); clay(slab([(56,112),(56,146),(80,146),(92,112)],16,6,y=-46,smooth=False),GLASS,lump=.6,smooth=7,voxel=1.6)
    clay(ball(112,74,10,-40),'#ffe07a',lump=.3); wheel(-66,34,33,hub='#d9d4cc'); wheel(66,34,33,hub='#d9d4cc')
def digger():
    clay(slab([(-94,10),(0,6),(66,10),(84,34),(64,58),(0,62),(-94,58),(-112,34)],90,18),DARK,lump=1.6)
    for x in (-84,-48,-12,24,58): clay(ball(x,34,14,-46,1,.5,1),CREAM,lump=.6,voxel=1.6)
    clay(slab([(-116,72),(-116,118),(-80,126),(20,122),(38,108),(38,72)],96,16),YEL,lump=2.4); clay(slab([(-116,72),(-118,120),(-96,126),(-92,72)],104,9),YD,lump=1.2)
    clay(slab([(-62,118),(-58,192),(4,192),(20,118)],84,14),YEL,lump=2); clay(slab([(-46,128),(-44,176),(-2,176),(8,128)],18,7,y=-40,smooth=False),GLASS,lump=.6,smooth=7,voxel=1.6); clay(box(-28,197,84,14,92,6),YD,lump=1)
    clay(cap([(22,104,-30),(62,206,-30),(74,212,-30),(104,164,-30)],[17,14,13,11],smooth=False),YEL,lump=1.4); clay(cap([(104,164,-30),(100,108,-30)],[11,9]),YD,lump=.8)
    clay(slab([(72,108),(120,112),(118,72),(96,54),(68,66)],64,11,y=-30),RED,lump=1.6)
    for x in (74,88,102): clay(cap([(x-2,64,-56),(x-8,50,-58)],[6,3],smooth=False),CREAM,lump=.3,voxel=1.3)
@job('digger')
def _(): digger()
def trex(c=GRN,d=GRD):
    clay([egg(-4,98,0,54,46,62,rot=.35),*cap([(-24,74,6),(-74,58,10),(-112,84,14)],[42,26,8]),*cap([(8,130,0),(26,176,0)],[40,36])],c,lump=2.4,voxel=2.4,smooth=12)
    clay([egg(36,188,-6,50,42,40),egg(76,176,-6,42,36,28)],c,lump=2,smooth=10)
    clay(egg(14,92,-34,30,20,46,rot=.25),'#d6ec9a',lump=1.2)
    for s,x in ((1,-6),(-1,26)): clay([ball(x-2,52,30,-30*s,1,.8,1.1),*cap([(x,44,-32*s),(x+2,18,-34*s)],20),ball(x+12,12,20,-38*s,1.35,1,.7)],c if s>0 else d,lump=1.4)
    clay(cap([(42,118,-34),(66,112,-44),(74,122,-46)],[11,9,7]),d,lump=.6)
    for x,z,r in ((-34,132,10),(-52,104,8),(-14,160,9),(8,212,8),(-84,72,7)): spot(x,z,r,-22 if x>-60 else -8,d)
    clay(cap([(112,166,-26),(84,160,-38),(56,164,-44),(44,174,-44)],4),'#2f5a1f',**INK)
    for x in (100,84,68): clay(slab([(x-6,163),(x+6,163),(x,151)],8,2.500,y=-42,smooth=False),WHITE,lump=0,voxel=1,smooth=2)
    clay(ball(104,190,4.5,-30),'#2f6b1e',**INK); eye(46,206,16,-42,3,0)
@job('trex')
def _(): trex()
@job('tractor')
def _():
    clay(cap([(56,120),(56,178)],9),DARK,lump=.5); clay(slab([(-30,62),(-30,118),(80,122),(104,112),(108,72),(96,58)],82,18),GRN,lump=2.4); clay(slab([(-84,70),(-90,112),(-64,130),(-10,126),(4,96),(-6,62)],88,16),GRN,lump=2)
    clay(slab([(-72,120),(-62,204),(10,204),(18,120)],78,12),GLASS,lump=1.4); clay(box(-26,208,108,20,90,9),RED,lump=1.4)
    for x in (-68,16): clay(cap([(x,122,-36),(x*.94-1,200,-36)],7),GRN,lump=.5)
    for z in (92,104): clay(cap([(56,z,-40),(90,z,-40)],3.500),GRD,lump=.3,voxel=1.3)
    clay(ball(106,96,9,-30),'#ffe07a',lump=.3); wheel(-50,58,56,hub=YEL,depth=40,tread=True); wheel(74,34,34,hub=YEL)
# ------------------------------------------------------------ faces
def ears(e,z,r,c,ci,y=0,sz=1):
    for s in (-1,1): clay(ball(s*e,z,r,y,1,.6,sz),c,lump=1); clay(ball(s*e,z-r*.06,r*.56,y-r*.45,1,.5,sz),ci,lump=.5,voxel=1.6)
def cow():
    W='#fff4e2'; clay(egg(0,112,0,86,66,92),W,lump=2.6); h=lambda x,z:on(x,z,0,112,0,86,66,92)
    spot(46,142,44,h(46,142)+8,DARK,1.15)
    for s in (-1,1): clay(ball(s*100,146,30,10,1.1,.5,.8,rot=-s*.35),DARK if s>0 else W,lump=1); clay(ball(s*102,145,17,-3,1.1,.4,.66,rot=-s*.35),'#f39aa6',lump=.5); clay(cap([(s*38,186,6),(s*54,212,6),(s*48,232,6)],[13,11,6]),'#e9c98f',lump=.6)
    clay(cap([(-14,198,-14),(0,210,-18),(14,196,-14)],13),DARK,lump=.8); clay(egg(0,60,-42,72,42,46),'#f7a3b2',lump=1.6)
    for x in (-26,26): clay(ball(x,72,8,-82,1,.5,1.2),'#a34a5e',**INK)
    smile(0,44,26,-82,.45,3.8,'#8d3a4d'); eyes(34,132,19,-54,2,-2)
@job('cow')
def _(): cow()
@job('lion')
def _():
    M='#b5561b'
    for i in range(13): a=i*2*math.pi/13+math.pi/2; clay(ball(math.cos(a)*78,118+math.sin(a)*78,36,14,1,.8,1),M if i%2 else '#c9641f',lump=1.8)
    clay(ball(0,118,84,12,1,.5,1),M,lump=1); ears(62,182,24,'#ffb02e','#f7a3b2',-14); clay(egg(0,116,-8,70,54,68),'#ffb02e',lump=2)
    clay([ball(-20,88,27,-54,1,.7,.85),ball(20,88,27,-54,1,.7,.85)],CREAM,lump=1); nose(0,106,-74,14,CHOC); smile(-13,88,13,-76,.5,3.2); smile(13,88,13,-76,.5,3.2); eyes(30,140,17,-50,0,0)
@job('cowside')
def _():
    W='#fff4e2'; clay([egg(18,112,0,82,54,52),egg(50,118,0,52,54,50)],W,lump=2.4,smooth=10)
    for x,y in ((-34,-26),(80,-26)): clay(cap([(x,78,y),(x,30,y)],[21,17]),W,lump=1.2); clay(ball(x,14,20,y,1.1,1,.7),DARK,lump=.6)
    for x,y in ((-8,22),(60,22)): clay(cap([(x,78,y),(x,30,y)],[20,16]),'#e9dcc6',lump=1.2); clay(ball(x,16,19,y,1.1,1,.7),DARK,lump=.6)
    for x,z,r,sz in ((4,128,28,.85),(66,112,30,1),(38,78,15,.8)): spot(x,z,r,min(on(x,z,18,112,0,82,54,52),on(x,z,50,118,0,52,54,50) if abs(x-50)<50 else 9)+7,DARK,sz)
    clay(ball(34,58,24,-6,1.1,.8,.6),'#f7a3b2',lump=.8); clay(cap([(98,132,10),(116,112,12),(112,76,12)],[8,6,6]),W,lump=.5); clay(ball(112,68,12,12,.9,.9,1.2),DARK,lump=.6)
    clay(egg(-62,158,-22,46,38,46),W,lump=1.6); spot(-40,178,22,-54,DARK,1)
    for s in (-1,1): clay(ball(-62+s*52,180,17,-10,1.3,.5,.75,rot=-s*.3),DARK if s>0 else W,lump=.6); clay(cap([(-62+s*20,196,-14),(-62+s*28,214,-14)],[8,4]),'#e9c98f',lump=.4)
    clay(egg(-66,134,-50,40,26,25),'#f7a3b2',lump=1)
    for x in (-80,-54): clay(ball(x,140,5,-76,1,.5,1.2),'#a34a5e',**INK)
    smile(-66,124,13,-75,.45,3,'#8d3a4d'); eyes(18,170,12,-56,-1,-1,x=-64)
@job('crane')
def _():
    clay(box(-46,12,120,22,80,9),RED,lump=1.4)
    for x in (-68,-26): clay(cap([(x,20),(x,206)],8.5),YEL,lump=.6)
    for i in range(5): z=30+i*34; clay(cap([(-68,z,-4),(-26,z+32,-4)] if i%2 else [(-26,z,-4),(-68,z+32,-4)],6),YD,lump=.4)
    clay(cap([(-112,206),(112,206)],12),YEL,lump=1); clay(cap([(-47,238),(-110,212)],5),YD,lump=.2); clay(cap([(-47,238),(60,212)],5),YD,lump=.2); clay(cap([(-47,206),(-47,238)],9),YEL,lump=.5); clay(box(-102,186,30,36,44,8),DARK,lump=1)
    clay(box(-46,176,50,44,60,12,y=-12),YEL,lump=1.4); clay(box(-46,178,30,24,14,6,y=-42),GLASS,lump=.4,voxel=1.5)
    clay(cap([(66,200),(66,132)],4),DARK,lump=.2); clay(cap([(66,134),(38,104)],4),DARK,lump=.2); clay(cap([(66,134),(94,104)],4),DARK,lump=.2); clay(box(66,88,86,36,50,10),RED,lump=1.6)
@job('speaker')
def _():
    clay(slab([(-108,84),(-108,140),(-64,146),(-6,200),(4,192),(4,32),(-6,24),(-64,78)],64,16,smooth=False),BLU,lump=2,smooth=9)
    for r,a in ((40,.8),(74,.85),(108,.85)): clay(cap([(6+math.cos(t*a)*r,112+math.sin(t*a)*r*.95) for t in (-1,-.5,0,.5,1)],10.500),ORG if r<50 else YEL if r<90 else RED,lump=.8)
@job('play')
def _(): clay(tri((-96,0),(-96,224),(112,112),30),WHITE,lump=2.4,smooth=10,voxel=2.4)
@job('wordmark',-20,-46,1070,190,1.9)
def _():
    from fontTools.ttLib import TTFont
    F=TTFont(B+'/chango.ttf'); x=0; cols=(RED,BLU,YEL,GR2,PINK,ORG,PUR,TEAL)
    for ch,c in zip('Kidtropy',cols):
        w=F['hmtx'][F.getBestCmap()[ord(ch)]][0]/F['head'].unitsPerEm*166; clay(text(ch,166,50,11,x=x+w/2,fat=-3),c,voxel=1.6,smooth=5,lump=2.4); x+=w+2
# ------------------------------------------------------------ buttons
@job('right')
def _(): clay([tri((0,14),(0,210),(124,112),24),box(-48,112,150,74,64,24)],BLU,lump=2.4,smooth=12,voxel=2.4)
@job('left')
def _(): clay([tri((0,14),(0,210),(-124,112),24),box(48,112,150,74,64,24)],BLU,lump=2.4,smooth=12,voxel=2.4)
@job('thumb')
def _():
    clay([*cap([(-18,96,0),(-12,150,0),(8,206,0)],[34,30,25])],SK,lump=1.6); clay(ball(16,84,68,8,1.02,.6,.9),SK,lump=1.6)
    for i in range(4): clay(cap([(24,136-i*31,-28),(72-i*5,136-i*31,-30)],18-i),SK,lump=1)
    clay(box(-80,82,46,124,84,16),BLU,lump=2)
@job('bulb')
def _():
    clay([ball(0,140,78),slab([(-46,96),(46,96),(30,50),(-30,50)],64,14,smooth=False)],'#ffd23a',lump=2,smooth=14)
    for i,z in enumerate((44,27,11)): clay(cap([(-26+i*4,z,-22),(0,z-2,-32),(26-i*4,z,-22)],9.5),GREY,lump=.6)
    for a in (-1.35,-.7,0,.7,1.35): clay(cap([(math.sin(a)*94,140+math.cos(a)*94),(math.sin(a)*112,140+math.cos(a)*112)],8),ORG,lump=.3)
    clay(cap([(-46,150,-52),(-34,178,-52)],8),WHITE,lump=.2)
@job('question')
def _(): clay(text('?',290,64,15,x=0,z=4,fat=0),YEL,lump=3,voxel=2.4,smooth=6)
@job('search')
def _():
    clay(cap([(42,72,4),(98,18,4)],[19,22]),RED,lump=1.4); n=20
    clay(ball(-20,136,66,8,1,.2,1),GLASS,lump=1.2); clay(cap([(-20+math.cos(i*2*math.pi/n)*70,136+math.sin(i*2*math.pi/n)*70,-4) for i in range(n+1)],16),YEL,lump=1.4)
    clay(cap([(-54,152,-10),(-40,172,-12)],7),WHITE,lump=.2)
@job('ear')
def _():
    clay(slab([(-52,150),(-26,214),(34,222),(78,176),(70,112),(30,70),(16,24),(-24,14),(-46,48),(-44,100)],54,24),'#f2b184',lump=2.4)
    clay(cap([(-22,152,-30),(2,184,-32),(40,176,-32),(46,136,-32),(20,108,-32),(-2,88,-32)],10),'#d98a5b',lump=.8); clay(cap([(-22,152,-30),(2,146,-32),(14,128,-32)],8),'#d98a5b',lump=.6)
@job('pick')
def _():
    clay(cap([(0,6),(0,196)],13),WOOD,lump=1.4); clay(cap([(-108,132,-6),(-60,186,-6),(0,204,-6),(60,186,-6),(108,132,-6)],[6,17,22,17,6]),GREY,lump=1.4); clay(box(0,200,40,44,62,8,y=-6),DARK,lump=1); tilt(-.6)
@job('trophy')
def _():
    for s in (-1,1): clay(cap([(s*58,192),(s*100,190),(s*98,142),(s*48,116)],11),YD,lump=1)
    clay(slab([(-70,214),(70,214),(62,136),(26,92),(-26,92),(-62,136)],104,22,smooth=False),YEL,lump=2,smooth=12); clay(cap([(0,96),(0,48)],15),YEL,lump=1); clay(box(0,28,116,48,76,10),CHOC,lump=1.6); clay(slab(star(0,154,34,16),14,5,y=-56,smooth=False),WHITE,lump=.4,voxel=1.6)
def medal(ch,c,d):
    for s in (-1,1): clay(slab([(s*8,120),(s*46,120),(s*74,226),(s*28,226)],14,5,y=8 if s>0 else 0,smooth=False),RED if s>0 else BLU,lump=1)
    clay(slab([(math.cos(i*math.pi/7)*68,76+math.sin(i*math.pi/7)*68) for i in range(14)],34,12,y=-16),c,lump=1.6); clay(text(ch,104,16,5,y=-36,x=0,z=38,fat=-1),d,lump=.4,voxel=1.4)
@job('medal2')
def _(): medal('2','#d5d2cb','#77716a')
@job('medal3')
def _(): medal('3','#d98a4a','#8a4a1c')
def ring_arrow(c):
    P=lambda a,r=74:(math.cos(a)*r,112+math.sin(a)*r)
    for o in (0,math.pi):
        clay(cap([(*P(o+.35+t*.36),0) for t in range(6)],15),c,lump=1.4); a=o+2.22; q=P(a); t=(-math.sin(a),math.cos(a)); n=(math.cos(a),math.sin(a))
        clay(slab([(q[0]+n[0]*42,q[1]+n[1]*42),(q[0]-n[0]*42,q[1]-n[1]*42),(q[0]+t[0]*58,q[1]+t[1]*58)],38,11,smooth=False),c,lump=1,smooth=8)
@job('again')
def _(): ring_arrow(GR2)
@job('more')
def _(): ring_arrow(ORG)
@job('die')
def _():
    clay(box(0,112,196,196,120,34),RED,lump=2.8,voxel=2.6)
    for x,z in ((-50,62),(50,62),(0,112),(-50,162),(50,162)): clay(ball(x,z,20,-62,1,.4,1),WHITE,lump=.5,voxel=1.6)
@job('cross')
def _(): clay([*cap([(-68,44),(68,180)],25),*cap([(68,44),(-68,180)],25)],RED,lump=2.4,smooth=8)
# ------------------------------------------------------------ Practice, Learn, Tools, Quiz
@job('shapes')
def _():
    clay(slab([(-74,122),(74,122),(0,238)],50,15,smooth=False),YEL,lump=1.6,smooth=9); clay(box(-58,58,102,102,50,14),BLU,lump=1.8); clay(slab([(58+math.cos(i*math.pi/6)*54,56+math.sin(i*math.pi/6)*54) for i in range(12)],50,18),RED,lump=1.8)
@job('abacus')
def _():
    clay([*cap([(-104,20),(-104,212)],12),*cap([(104,20),(104,212)],12)],WOOD,lump=1.4); clay([*cap([(-104,20),(104,20)],13),*cap([(-104,212),(104,212)],13)],WOOD,lump=1.4)
    for z,c,xs in ((172,RED,(-76,-42,-8,74)),(118,YEL,(-76,40,74)),(64,BLU,(-76,-42,8,42,76))):
        clay(cap([(-100,z,0),(100,z,0)],5),GREY,lump=.2)
        for x in xs: clay(ball(x,z,24,-2,.72,.9,1),c,lump=.8)
@job('elephant')
def _():
    G='#8fa6bd'; clay(egg(16,112,0,86,56,66),G,lump=2.4)
    for x,y in ((-26,-30),(66,-30)): clay(cap([(x,70,y),(x,24,y)],[27,25]),G,lump=1.2); [clay(ball(x+k*13,12,7,y-22,1,.5,.8),CREAM,lump=.2,voxel=1.4) for k in (-1,0,1)]
    for x,y in ((2,24),(44,24)): clay(cap([(x,70,y),(x,26,y)],24),'#7a91a9',lump=1)
    clay(egg(-54,150,-24,52,44,50),G,lump=1.6); clay(ball(-16,154,46,-30,.85,.35,1.1),'#a9bdd0',lump=1.4); clay(ball(-14,152,30,-46,.8,.3,1.05),'#f0b3bd',lump=.8)
    clay(cap([(-82,132,-44),(-104,92,-46),(-102,50,-46),(-118,34,-46)],[24,19,14,11]),G,lump=1); clay(cap([(-78,112,-58),(-66,92,-62),(-78,80,-64)],[9,7,4]),WHITE,lump=.2); clay(cap([(98,130),(116,100),(112,76)],[7,6,8]),G,lump=.4); eye(-66,162,12,-64,-1,0)
@job('scale')
def _():
    clay(cap([(0,24),(0,190)],11),WOOD,lump=1); clay(box(0,16,116,30,80,12),WOOD,lump=1.4); clay(cap([(-96,150,-4),(0,190,-4),(96,214,-4)],10),YEL,lump=.8); clay(ball(0,190,17,-8),RED,lump=.6)
    for x,z,c in ((-88,86,BLU),(88,146,GR2)):
        for s in (-1,1): clay(cap([(x*1.05,z+66,-4),(x+s*32,z,-4)],3.5),GREY,lump=.1,voxel=1.4)
        clay(slab([(x-42,z+2),(x+42,z+2),(x+26,z-22),(x-26,z-22)],70,9,smooth=False),c,lump=1,smooth=8)
    clay(ball(-88,108,26,-4),RED,lump=1); clay(ball(88,162,14,-4),YEL,lump=.8)
@job('plus')
def _(): clay([box(0,112,196,66,62,22),box(0,112,66,196,62,22)],GR2,lump=2.6,smooth=10,voxel=2.4)
@job('minus')
def _(): clay(box(0,112,200,70,62,24),RED,lump=2.8,voxel=2.4)
@job('cube')
def _():
    clay(slab([(-84,24),(44,24),(44,152),(-84,152)],60,8,smooth=False),'#5fb4e8',lump=1.6); clay(slab([(-84,158),(44,158),(92,204),(-36,204)],60,8,smooth=False),'#a5dbf6',lump=1.4); clay(slab([(50,24),(98,70),(98,198),(50,152)],60,8,smooth=False),BLD,lump=1.4)
@job('openbook')
def _():
    clay(slab([(-116,40),(0,20),(116,40),(116,184),(0,164),(-116,184)],24,9,y=24,smooth=False),RED,lump=1.4)
    for s in (-1,1):
        clay(slab([(s*4,36),(s*56,56),(s*106,54),(s*106,196),(s*56,200),(s*4,176)],34,10,smooth=False),'#fff6e2',lump=1.4,smooth=9)
        for k in range(4): clay(cap([(s*22,150-k*27,-19),(s*56,163-k*27,-20),(s*88,162-k*27,-19)],5),(BLU,RED,GR2,YEL)[k] if s<0 else GREY,lump=.2,voxel=1.4)
@job('croissant')
def _():
    n=9
    for i in range(n):
        a=math.pi*(.02+.96*i/(n-1)); k=math.sin(a)**.8; clay(ball(math.cos(a)*84,66+math.sin(a)*84,20+34*k,-k*6,.62,.95,1.02,rot=a),'#e79a3c' if i%2 else '#d98328',lump=1.2)
@job('clock')
def _():
    disc=lambda r,y,c,d: clay(slab([(math.cos(i*math.pi/8)*r,116+math.sin(i*math.pi/8)*r) for i in range(16)],d,11,y=y),c,lump=1.6)
    disc(108,0,BLU,44); disc(84,-16,WHITE,26)
    for i in range(12): a=i*math.pi/6; clay(ball(math.sin(a)*68,116+math.cos(a)*68,8 if i%3==0 else 4.5,-30,1,.4,1),DARK if i%3==0 else GREY,lump=.1,voxel=1.2)
    clay(cap([(0,116,-36),(0,168,-36)],7),DARK,lump=.2); clay(cap([(0,116,-38),(40,116,-38)],9),RED,lump=.2); clay(ball(0,116,11,-42),RED,lump=.2)
@job('cards')
def _():
    clay(box(26,120,120,172,16,7,y=20,rot=-.25),BLU,lump=1); clay(box(-20,112,126,176,16,7,y=-4,rot=.12),WHITE,lump=1.2); clay(slab([(q[0]-20,q[1]) for q in star(0,112,48,23)],16,6,y=-16,smooth=False),RED,lump=.6)
@job('hundred')
def _():
    for ch,x,c in (('1',-84,RED),('0',-18,YEL),('0',68,BLU)): clay(text(ch,126,46,11,x=x,z=74,fat=-3),c,lump=2,voxel=1.8)
    clay(cap([(-96,44),(0,36),(96,46)],10),GR2,lump=1)
@job('ten')
def _():
    for ch,x,c in (('1',-62,RED),('0',36,BLU)): clay(text(ch,216,56,14,x=x,z=34,fat=-3),c,lump=2.4,voxel=2.2)
@job('pencil')
def _():
    clay(box(0,128,52,132,50,12),YEL,lump=1.4); clay(box(0,204,54,22,52,8),GREY,lump=.6); clay(ball(0,224,25,0,1.02,.95,.8),PINK,lump=.8); clay(slab([(-26,62),(26,62),(7,18),(-7,18)],46,8,smooth=False),'#f2cf9c',lump=.6,smooth=6); clay(slab([(-9,24),(9,24),(0,2)],16,4,smooth=False),DARK,lump=.2,voxel=1.4); tilt(-.62)
@job('croc')
def _(c=GRN,d=GRD):
    clay([egg(56,122,0,52,46,46),*cap([(40,134,0),(-84,122,0)],[34,24])],c,lump=1.8,smooth=10); clay([*cap([(56,86,4),(-76,46,4)],[24,17])],d,lump=1.4); clay(cap([(50,104,2),(-66,74,2)],[20,12]),'#a5263a',lump=.8)
    for i in range(5): x=-88+i*24; clay(slab([(x-9,106+i*1.5),(x+9,107+i*1.5),(x,84+i*1.5)],14,3,y=-24,smooth=False),WHITE,lump=0,voxel=1.4,smooth=3); clay(slab([(x-4,62+i*7),(x+13,65+i*7),(x+4,84+i*6)],14,3,y=-20,smooth=False),WHITE,lump=0,voxel=1.4,smooth=3)
    clay(ball(-96,140,10,-16),d,lump=.3); clay(ball(54,166,27,-14),c,lump=1); eye(50,170,17,-32,-3,0)
@job('ruler')
def _():
    clay(box(0,112,236,64,34,9),YEL,lump=1.4)
    for i in range(9): x=-96+i*24; h=30 if i%2==0 else 17; clay(cap([(x,142,-18),(x,142-h,-18)],4),DARK,lump=.1,voxel=1.3)
    tilt(.5)
@job('bricks')
def _():
    for r in range(4):
        for i in range(4):
            x0=-114+i*78-(39 if r%2 else 0); a=max(-114,x0); b=min(114,x0+72)
            if b-a>14: clay(box((a+b)/2,30+r*52,b-a,45,60,9),(RED,'#c94a2f','#d9563a')[(i+r)%3],lump=1.4)
# ------------------------------------------------------------ Colors and Race: three vehicles, each in the exact colors the questions name
COLORS=dict(red='#e53935',blue='#1e88e5',green='#43a047',yellow='#fdd835',orange='#fb8c00',purple='#8e24aa',pink='#f06292',black='#2f2f31',white='#fafafa',brown='#8d6e63')
def lamp(x,z,y=-40,c='#ffe07a',r=9): clay(ball(x,z,r,y,1,.8,1.1),c,lump=.2,voxel=1.4)
def v_car(c):
    clay([slab([(-114,44),(-116,84),(-104,98),(-66,102),(66,100),(106,90),(118,66),(116,44),(60,34),(-60,34)],98,20),slab([(-74,94),(-46,146),(28,148),(66,94)],86,18)],c,lump=2.2,smooth=8)
    clay(slab([(-50,102),(-34,134),(-8,134),(-8,102)],12,5,y=-44,smooth=False),GLASS,lump=.5,voxel=1.6); clay(slab([(6,102),(6,134),(22,134),(44,102)],12,5,y=-44,smooth=False),GLASS,lump=.5,voxel=1.6)
    clay(cap([(-12,78,-50),(4,78,-50)],4),DARK,lump=.1,voxel=1.4); lamp(110,74); lamp(-112,78,c='#ff6a5c',r=8); wheel(-62,36,34); wheel(64,36,34)
def v_truck(c):
    clay([slab([(-116,48),(-116,100),(-10,102),(-10,48)],98,13,smooth=False),slab([(-14,46),(-14,154),(6,168),(48,166),(66,154),(78,104),(108,98),(118,82),(118,48)],98,16,smooth=False)],c,lump=2,smooth=9)
    clay(cap([(-112,102,-40),(-18,102,-40)],8),c,lump=.8); clay(slab([(6,110),(6,148),(44,148),(58,110)],12,5,y=-47,smooth=False),GLASS,lump=.5,voxel=1.6); clay(cap([(8,88,-51),(24,88,-51)],4),DARK,lump=.1,voxel=1.4)
    clay(box(0,44,240,16,88,7),DARK,lump=.8); lamp(114,78); wheel(-66,36,35); wheel(68,36,35)
def v_race(c):
    clay([slab([(-116,42),(-112,82),(-54,88),(0,96),(62,80),(118,56),(118,36),(56,26),(-56,26)],84,17)],c,lump=2.2); clay(ball(-6,104,27,2,1,1,1),WHITE,lump=.8); clay(box(8,104,28,17,40,6,y=-10),DARK,lump=.4,voxel=1.5)
    clay(cap([(-94,78),(-94,112)],7),DARK,lump=.4); clay(box(-94,116,50,17,100,7),c,lump=1); clay(ball(-2,60,25,-40,1,.3,1),WHITE,lump=.7); clay(text('1',42,10,3,y=-50,x=-3,z=45,fat=-.5),DARK,voxel=1,smooth=3,lump=.2); wheel(-66,34,36); wheel(72,34,36)
for n,c in COLORS.items():
    job('car_'+n)(lambda c=c:v_car(c)); job('truck_'+n)(lambda c=c:v_truck(c)); job('race_'+n)(lambda c=c:v_race(c))
# ------------------------------------------------------------ the catalog: trucks and diggers
HUB='#d9d4cc'
def chassis(x0=-114,x1=114,z=46): clay(box((x0+x1)/2,z,x1-x0,20,82,9),DARK,lump=.8)
def cab(x,c,w=62,h=104,z=48):  # a flat fronted cab, facing right
    clay(slab([(x,z),(x,z+h),(x+w*.72,z+h),(x+w,z+h*.5),(x+w,z)],98,17,smooth=False),c,lump=1.8,smooth=9); clay(slab([(x+w*.3,z+h*.5),(x+w*.3,z+h*.84),(x+w*.66,z+h*.84),(x+w*.86,z+h*.5)],12,5,y=-47,smooth=False),GLASS,lump=.5,voxel=1.6); lamp(x+w-3,z+20)
def siren(x,z,cols=(BLU,)):
    for i,c in enumerate(cols): clay(box(x+(i-(len(cols)-1)/2)*24,z,24,20,44,8),c,lump=.5,voxel=1.6)
@job('firetruck')
def _():
    chassis(); clay(box(-34,92,162,84,98,15),RED,lump=2); cab(42,RED,72,106); clay(box(4,64,210,12,102,5),WHITE,lump=.6); siren(76,164)
    for x in (-88,-46): clay(box(x,96,34,34,12,6,y=-48),REDD,lump=.5)
    clay(ball(0,96,17,-48,1,.4,1),YEL,lump=.5)
    for z in (146,170): clay(cap([(-116,z,-26),(40,z+8,-26)],5.5),WHITE,lump=.4)
    for i in range(6): clay(cap([(-104+i*26,147+i*1.3,-26),(-104+i*26,171+i*1.3,-26)],4.5),WHITE,lump=.2)
    wheel(-64,34,33,hub=HUB); wheel(70,34,33,hub=HUB)
@job('police')
def _():
    clay([slab([(-114,44),(-116,84),(-104,98),(-66,102),(66,100),(106,90),(118,66),(116,44),(60,34),(-60,34)],98,20)],BLU,lump=2.2,smooth=8); clay(slab([(-74,94),(-46,146),(28,148),(66,94)],86,18),WHITE,lump=1.4,smooth=8); clay(box(-4,70,78,62,16,8,y=-46),WHITE,lump=.8)
    clay(slab([(-50,102),(-34,134),(-8,134),(-8,102)],12,5,y=-44,smooth=False),GLASS,lump=.5,voxel=1.6); clay(slab([(6,102),(6,134),(22,134),(44,102)],12,5,y=-44,smooth=False),GLASS,lump=.5,voxel=1.6)
    clay(slab(star(-4,70,23,10),10,3.5,y=-57,smooth=False),YEL,lump=.3,voxel=1.3); siren(-8,163,(RED,BLU)); lamp(110,74); wheel(-66,36,34); wheel(66,36,34)
@job('ambulance')
def _():
    chassis(); clay(box(-36,108,158,120,98,17),WHITE,lump=2.2); cab(40,WHITE,74,100); clay(box(-34,70,160,14,102,5),RED,lump=.6); clay([box(-40,122,62,20,12,5,y=-50),box(-40,122,20,62,12,5,y=-50)],RED,lump=.5,voxel=1.6); siren(4,172,(RED,)); wheel(-64,34,33,hub=HUB); wheel(70,34,33,hub=HUB)
def windows(xs,z,w,h,y=-48): [clay(box(x,z,w,h,14,6,y=y),GLASS,lump=.5,voxel=1.6) for x in xs]
@job('bus')
def _():
    clay(slab([(-116,40),(-116,164),(-100,174),(76,174),(92,160),(98,108),(118,98),(118,40)],98,17,smooth=False),YEL,lump=2.2,smooth=10); windows((-88,-46,-4),134,33,38); clay(slab([(28,106),(28,154),(70,154),(80,106)],14,6,y=-48,smooth=False),GLASS,lump=.5,voxel=1.6)
    for z in (70,94): clay(cap([(-112,z,-49),(100,z,-49)],4),DARK,lump=.2,voxel=1.5)
    lamp(114,74); wheel(-66,34,33,hub=HUB); wheel(66,34,33,hub=HUB)
@job('taxi')
def _():
    v_car(YEL); clay(box(-10,170,84,40,44,9),WHITE,lump=.5); clay(text('TAXI',27,8,2,y=-24,x=-10,z=163,fat=0),DARK,voxel=.8,smooth=2,lump=0)
    for i in range(12): clay(box(-78+i*14,64+(6 if i%2 else -6),14,12,8,2,y=-50),DARK,lump=.1,voxel=1.3,smooth=2)
@job('pickup')
def _(): v_truck(RED)
@job('semi')
def _():
    chassis(-118,118,40); clay(box(-46,120,142,138,96,14),BLU,lump=2.4); clay(box(-46,120,146,26,99,6),WHITE,lump=.8); clay(box(44,96,44,120,96,14),RED,lump=1.8); clay(slab([(56,40),(56,96),(104,92),(118,80),(118,40)],92,14,smooth=False),RED,lump=1.6,smooth=8); clay(box(50,124,26,34,12,6,y=-47),GLASS,lump=.4,voxel=1.6)
    clay(cap([(30,150,-38),(30,196,-38)],7),GREY,lump=.4); lamp(114,66)
    for x in (-96,-52,34,86): wheel(x,26,25,hub=HUB)
@job('garbage')
def _():
    chassis(); clay(slab([(-114,54),(-118,120),(-96,170),(-60,178),(26,176),(34,160),(34,54)],98,18,smooth=False),GRN,lump=2.2,smooth=10); clay(slab([(-120,52),(-120,122),(-88,122),(-76,52)],104,12,smooth=False),GRD,lump=1.2,smooth=8); cab(42,WHITE,74,104)
    P=lambda a,r:(-24+math.cos(a)*r,116+math.sin(a)*r)
    for k in range(3):
        a=k*2*math.pi/3+.4; clay(cap([(*P(a+t*.3,32),-50) for t in range(5)],7),WHITE,lump=.4,voxel=1.6); q=P(a+1.35,32); t=(-math.sin(a+1.35),math.cos(a+1.35)); n=(math.cos(a+1.35),math.sin(a+1.35)); clay(slab([(q[0]+n[0]*17,q[1]+n[1]*17),(q[0]-n[0]*17,q[1]-n[1]*17),(q[0]+t[0]*24,q[1]+t[1]*24)],14,4,y=-50,smooth=False),WHITE,lump=.2,voxel=1.4,smooth=4)
    wheel(-66,34,33,hub=HUB); wheel(72,34,33,hub=HUB)
@job('tow')
def _():
    chassis(); clay(slab([(-114,54),(-114,82),(30,92),(30,54)],96,12,smooth=False),ORG,lump=1.6,smooth=8); cab(26,ORG,86,112); siren(58,168,(YEL,)); clay(cap([(-14,86,-10),(-84,186,-10)],10),DARK,lump=.6); clay(cap([(-40,86,-10),(-84,186,-10)],7),GREY,lump=.5)
    clay(cap([(-86,184,-14),(-88,140,-14)],3.5),DARK,lump=.1,voxel=1.4); clay(cap([(-88,140,-14),(-88,124,-14),(-100,112,-14),(-112,122,-14)],6.5),RED,lump=.3,voxel=1.6); wheel(-66,34,33,hub=HUB); wheel(72,34,33,hub=HUB)
@job('monster')
def _():
    for s in (-64,64): clay(cap([(s,56),(s*.6,120)],9),GREY,lump=.4)
    clay(box(0,96,150,18,70,8),DARK,lump=.8); clay([slab([(-108,108),(-112,146),(-6,150),(98,146),(114,130),(112,108)],94,15,smooth=False),slab([(-40,142),(-32,196),(30,196),(52,142)],82,14,smooth=False)],PUR,lump=1.8,smooth=9); clay(slab([(-20,152),(-18,184),(22,184),(34,152)],12,5,y=-42,smooth=False),GLASS,lump=.4,voxel=1.6)
    clay([slab([(110,116),(60,110),(20,116),(-4,112),(8,124),(-16,130),(12,136),(50,132),(110,138)],10,3.5,y=-48,smooth=False)],ORG,lump=.4,voxel=1.5); wheel(-64,56,56,hub=YEL,depth=50,tread=True); wheel(64,56,56,hub=YEL,depth=50,tread=True)
@job('train')
def _():
    clay(box(0,44,220,18,80,8),DARK,lump=.8); clay(box(-66,116,92,122,96,14),RED,lump=2); clay(box(-66,184,112,20,106,9),DARK,lump=.8); clay(box(-66,134,50,48,14,7,y=-46),GLASS,lump=.4,voxel=1.6); clay([*cap([(-20,94),(88,94)],41)],BLU,lump=1.8)
    clay(slab([(44,120),(40,176),(34,196),(82,196),(76,176),(72,120)],48,12,smooth=False),DARK,lump=1,smooth=8); clay(ball(6,138,20,0,1,1,.9),YEL,lump=.6); clay(ball(118,96,16,-8),'#ffe07a',lump=.4); clay(slab([(96,28),(96,58),(122,28)],80,8,smooth=False),RED,lump=.8)
    wheel(-68,34,34,hub=RED); wheel(4,26,26,hub=RED); wheel(62,26,26,hub=RED); clay(cap([(-68,34,-60),(4,26,-56),(62,26,-56)],5,smooth=False),GREY,lump=.2)
def tracks(x0,x1,h=52,y=0,dep=92):
    r=h/2; clay(slab([(x0+r*.5,2),(x1-r*.5,2),(x1,r),(x1-r*.5,h),(x0+r*.5,h),(x0,r)],dep,17,y=y,smooth=False),DARK,lump=1.4,smooth=12); n=max(3,round((x1-x0)/34))
    for i in range(n): clay(ball(x0+r+(x1-x0-2*r)*i/(n-1),r,13,-dep/2+2+y,1,.5,1),CREAM,lump=.6,voxel=1.6)
@job('bulldozer')
def _():
    tracks(-100,52,60); clay(slab([(-98,62),(-98,112),(36,112),(56,98),(56,62)],84,16,smooth=False),YEL,lump=2,smooth=9); clay(slab([(-88,108),(-84,188),(-6,188),(4,108)],80,13,smooth=False),YEL,lump=1.6,smooth=8); clay(slab([(-68,120),(-66,172),(-22,172),(-14,120)],14,6,y=-38,smooth=False),GLASS,lump=.4,voxel=1.6); clay(box(-44,196,102,16,90,7),YD,lump=.8)
    clay(cap([(30,106,-16),(30,152,-16)],8),DARK,lump=.4); clay(cap([(-20,40,-52),(76,32,-52)],8),YD,lump=.6); clay(slab([(80,0),(68,30),(66,74),(80,118),(104,122),(94,76),(98,36),(124,2)],110,10),RED,lump=1.6)
@job('dumptruck')
def _():
    chassis(); clay(slab([(-120,128),(-88,68),(30,68),(34,150),(44,164),(20,164),(-8,142)],104,14,smooth=False),YEL,lump=2.2,smooth=8)
    for x in (-66,-36,-6): clay(cap([(x,78,-53),(x-(4 if x<-40 else 0),128,-53)],6),YD,lump=.4)
    clay([ball(-62,140,34,0,1.2,1,.7),ball(-22,150,34,0,1.2,1,.8),ball(-90,134,22,0,1.2,1,.6)],'#7f4a29',lump=4,lscale=24,smooth=3); cab(46,YEL,72,104); wheel(-68,34,34,hub=HUB); wheel(74,34,34,hub=HUB)
@job('mixer')
def _():
    chassis(); cab(48,BLU,70,104); clay(slab([(-114,54),(-106,96),(-88,96),(-88,54)],80,9,smooth=False),BLD,lump=.8); clay(slab([(24,54),(24,112),(42,112),(42,54)],80,8,smooth=False),BLD,lump=.8)
    P=turn(.36,-36,124); dr=[(-86,24),(-60,44),(-14,62),(24,60),(58,36),(66,20)]; o=[]; n=22   # the drum, fat in the middle and open at the back
    for i in range(n):
        u=-84+i*(150/(n-1)); k=0
        for (u0,r0),(u1,r1) in zip(dr,dr[1:]):
            if u0<=u<=u1: k=r0+(r1-r0)*(u-u0)/(u1-u0)
        x,z=P(-u,0); o.append(ball(x,z,max(16,k)))
    clay(o,WHITE,lump=1.6,smooth=12)
    for s0 in (-46,-4,36):
        pts=[]
        for t in range(9):
            v=-1+t/4; k=56 if abs(s0)<20 else 48; x,z=P(-(s0+v*14),v*k*.96); pts.append((x,z,-math.sqrt(max(0,k*k-(v*k*.96)**2))-3))
        clay(cap(pts,7.5),RED,lump=.4)
    x,z=P(88,0); clay(slab([(x-26,z+24),(x+16,z+30),(x+12,z-20),(x-14,z-24)],50,8,smooth=False),GREY,lump=.6); clay(cap([(-106,140,-10),(-120,100,-10)],8),GREY,lump=.4); wheel(-66,34,34,hub=HUB); wheel(76,34,34,hub=HUB)
@job('roller')
def _():
    clay(slab([(-104,62),(-108,112),(-20,116),(24,104),(24,62)],84,16,smooth=False),ORG,lump=1.8,smooth=9); clay(cap([(20,84,-40),(66,96,-44),(66,54,-46)],[10,10,9],smooth=False),ORG,lump=.8)
    for x in (-80,-6): clay(cap([(x,112,-30),(x,190,-30)],6.5),DARK,lump=.4)
    clay(box(-42,196,116,18,92,8),ORG,lump=1); clay(box(-60,124,36,18,50,8),DARK,lump=.6); clay(box(-76,140,14,42,50,6),DARK,lump=.6); clay(cap([(-14,112,-10),(-26,146,-10)],5),DARK,lump=.2)
    n=16; clay(slab([(66+math.cos(i*2*math.pi/n)*52,53+math.sin(i*2*math.pi/n)*52) for i in range(n)],96,10),GREY,lump=1.4); clay(ball(66,53,16,-46,1,.5,1),ORG,lump=.5); wheel(-66,44,43,hub=ORG,depth=44,tread=True)
@job('cone')
def _():
    clay(box(0,14,176,28,110,11),ORG,lump=1.4); clay([ball(0,24+i*4.4,66-i*1.26,0,1,.9,.5) for i in range(43)],ORG,lump=1,smooth=10)
    for z0,z1 in ((74,102),(136,160)): clay([ball(0,z,68-(z-24)/4.4*1.26,0,1,.92,.3) for z in range(z0,z1,5)],WHITE,lump=.6,smooth=8)
# ------------------------------------------------------------ dinosaurs
@job('longneck')
def _():
    c,d='#4aa3d8','#2f7fb4'; clay([egg(16,96,0,72,50,50),*cap([(-34,108,-4),(-62,150,-10),(-70,194,-14)],[36,25,20]),*cap([(70,86,8),(104,62,12),(122,36,16)],[34,18,7]),egg(-86,206,-18,36,27,25)],c,lump=2.2,smooth=12)
    for x,y in ((-18,-28),(50,-28)): clay(cap([(x,70,y),(x,20,y)],[25,22]),c,lump=1); [clay(ball(x-10+k*10,9,6,y-20,1,.5,.8),CREAM,lump=.1,voxel=1.4) for k in range(3)]
    for x,y in ((2,26),(68,24)): clay(cap([(x,66,y),(x,20,y)],[22,20]),d,lump=.8)
    for x,z,r in ((0,124,13),(34,128,10),(56,106,12),(20,96,9),(-56,136,8),(-64,172,7)): spot(x,z,r,on(x,z,16,96,0,72,50,50)+2 if x>-30 else -34,d)
    clay(cap([(-116,198,-32),(-98,194,-42),(-78,200,-44)],3.4),DARK,**INK); clay(ball(-114,212,3.6,-30),DARK,**INK); eye(-82,218,12,-40,-2,0)
@job('triceratops')
def _():
    c,d='#8d5bd0','#6b3fae'; clay([egg(36,92,4,66,48,48),*cap([(84,86,8),(112,64,10),(122,46,12)],[28,14,6])],c,lump=2,smooth=10)
    for x,y in ((6,-26),(72,-26)): clay(cap([(x,64,y),(x,20,y)],[24,22]),c,lump=1)
    for x,y in ((26,26),(84,22)): clay(cap([(x,62,y),(x,20,y)],20),d,lump=.8)
    n=11; fr=lambda r,a:(-34+math.cos(a)*r*.86,142+math.sin(a)*r)
    for i in range(n): a=-.9+i*(4.2/(n-1)); q=fr(70,a); clay(ball(q[0],q[1],13,-4,1,.7,1),YEL,lump=.4)
    clay(slab([fr(66,i*math.pi/8) for i in range(16)],26,11,y=-4),d,lump=1.4); clay([egg(-54,120,-34,46,38,38),egg(-92,104,-34,32,26,24)],c,lump=1.6,smooth=10); clay(slab([(-126,110),(-104,122),(-104,84),(-118,86)],34,9,y=-34),YEL,lump=.6)
    for x,x1,y in ((-54,-86,-62),(-22,-34,-56)): clay(cap([(x,146,y),((x+x1)/2-4,176,y-4),(x1,212,y-6)],[14,10,4]),CREAM,lump=.4)
    clay(cap([(-96,122,-44),(-108,142,-46)],[11,4]),CREAM,lump=.2); clay(cap([(-104,92,-58),(-82,90,-66),(-62,98,-70)],3.4),DARK,**INK); eye(-58,128,13,-66,-2,0)
@job('stegosaurus')
def _():
    c,d,p='#63b43e','#4b9a30',ORG
    for x,z,r in ((-66,104,20),(-40,132,30),(-4,146,40),(36,138,34),(68,110,24)): clay(slab([(x-r*.8,z-8),(x-r*.9,z+r*.7),(x,z+r*1.75),(x+r*.9,z+r*.7),(x+r*.8,z-8)],22,8,y=2,smooth=False),p,lump=1,smooth=8)
    clay([egg(0,94,0,76,50,48),*cap([(-56,84,-4),(-88,70,-12)],[32,24]),egg(-98,68,-16,28,22,20),*cap([(56,84,4),(92,58,8),(120,46,10)],[32,18,8])],c,lump=2,smooth=12)
    for x,y in ((-36,-28),(38,-28)): clay(cap([(x,64,y),(x,20,y)],[24,22]),c,lump=1); [clay(ball(x-10+k*10,9,6,y-20,1,.5,.8),CREAM,lump=.1,voxel=1.4) for k in range(3)]
    for x,y in ((-16,26),(56,24)): clay(cap([(x,60,y),(x,20,y)],20),d,lump=.8)
    for a,b in (((106,54),(112,88)),((118,50),(134,78))): clay(cap([(*a,-2),(*b,-4)],[7,3]),CREAM,lump=.1,voxel=1.4)
    for x,z,r in ((-20,104,11),(8,116,10),(28,96,12),(-2,82,8),(50,92,8)): spot(x,z,r,on(x,z,0,94,0,76,50,48)+2,d)
    clay(cap([(-120,62,-30),(-104,58,-38),(-88,64,-40)],3.2),DARK,**INK); eye(-94,78,10,-34,-1,0)
@job('pterodactyl')
def _():
    c,d='#ff8a3c','#d9601a'
    for s in (-1,1): clay(slab([(s*8,140),(s*48,186),(s*122,196),(s*104,150),(s*84,158),(s*72,112),(s*52,126),(s*34,84),(s*6,96)],20,8,y=10,smooth=False),d,lump=1.4,smooth=7); clay(cap([(s*10,142,0),(s*50,186,0),(s*122,198,4)],[12,11,6]),c,lump=.8)
    clay([egg(0,112,-6,32,30,50)],c,lump=1.6); clay(egg(0,104,-26,20,14,34),'#ffd9a0',lump=.8)
    for s in (-1,1): clay(cap([(s*12,70,-10),(s*16,42,-12)],[9,8]),c,lump=.3); clay([ball(s*16+k*8,36,6,-18) for k in (-1,0,1)],YEL,lump=.2,voxel=1.4)
    clay(egg(4,176,-24,32,28,28),c,lump=1.2,smooth=8); clay(cap([(22,192,-14),(46,220,-10),(60,236,-8)],[18,11,5]),RED,lump=.6); clay(slab([(-8,186),(-86,152),(-10,152)],26,9,y=-32,smooth=False),YEL,lump=.6,smooth=6); eye(8,184,12,-48,-2,-1)
@job('fossil')
def _():
    clay(slab([(-112,40),(-118,110),(-92,186),(-30,214),(50,210),(108,170),(118,90),(92,26),(10,10),(-70,14)],46,18),'#b08a66',lump=4,lscale=40); n=46; o=[]
    for i in range(n): t=i/(n-1)*4.7*math.pi; r=8+t*4.6; o.append(ball(4+math.cos(t)*r,108+math.sin(t)*r,7+t*.95,-22,1,.8,1))
    clay(o,'#f0dcb6',lump=.8,smooth=4)
    for i in range(14): t=2.6*math.pi+i*.47; r=8+t*4.6; clay(cap([(4+math.cos(t)*(r-10),108+math.sin(t)*(r-10),-38),(4+math.cos(t)*(r+11),108+math.sin(t)*(r+11),-36)],2.6),'#b08a66',lump=.1,voxel=1.3)
@job('egg')
def _():
    clay([ball(0,100,82,0,1,1,1.05),ball(0,146,62,0,1,1,1.14)],'#fdf0cf',lump=1.8,smooth=20)
    for x,z,r in ((-36,150,15),(24,176,11),(38,118,17),(-18,96,13),(-52,86,9),(10,52,14),(56,74,9),(-8,204,7)): spot(x,z,r,-math.sqrt(max(0,82**2-x*x-((z-112)*.78)**2))+4,GR2)
@job('gem')
def _():
    clay(slab([(-104,146),(-64,200),(64,200),(104,146),(0,14)],70,12,smooth=False),'#35b6d8',lump=.8,smooth=5)
    for p,c in ((((-100,146),(-62,196),(-34,146)),'#7fdcf0'),(((-62,196),(62,196),(34,146),(-34,146)),'#a8ecf8'),(((62,196),(100,146),(34,146)),'#5cc8e6'),(((-34,144),(34,144),(0,22)),'#5cc8e6')): clay(slab(list(p),16,3.5,y=-36,smooth=False),c,lump=.3,voxel=1.5,smooth=3)
@job('volcano')
def _():
    clay([slab([(-118,8),(-44,170),(44,170),(118,8)],110,26,smooth=False)],'#8a5a3a',lump=4.5,lscale=50,smooth=10); clay(ball(0,168,42,-8,1,.8,.35),'#ff5a1f',lump=1)
    clay([*cap([(-20,166,-46),(-26,120,-56),(-20,88,-60)],[14,13,11]),*cap([(18,166,-46),(22,104,-58),(16,56,-62)],[14,14,12]),*cap([(0,166,-48),(0,136,-54)],13)],'#ff5a1f',lump=1)
    clay([*cap([(0,172),(-2,206)],[20,15]),ball(-26,214,14),ball(24,222,13),ball(0,232,13)],YEL,lump=1.2); clay([ball(-50,196,8),ball(50,194,9)],'#ff5a1f',lump=.4)
# ------------------------------------------------------------ Music
BARS=['#ef5350','#ff9800','#ffc400','#66bb6a','#26c6da','#42a5f5','#7e57c2','#ec407a']   # BAR_COLORS in src/games/music-art.ts
@job('xylophone')
def _():
    clay(cap([(-116,146,14),(116,122,14)],10),WOOD,lump=1); clay(cap([(-116,52,14),(116,76,14)],10),WOOD,lump=1)
    for i,c in enumerate(BARS): clay(box(-101+i*28.8,99,25,176-i*13,30,9),c,lump=1,voxel=1.8)
    clay(cap([(2,150,-34),(96,224,-34)],6),CREAM,lump=.4); clay(ball(0,148,20,-34),RED,lump=.8)
def drum(c,trim,skin=CREAM,sticks=True,lace=True):
    clay(slab([(-94,20),(-94,130),(94,130),(94,20)],130,30,smooth=False),c,lump=2,smooth=10); clay(ball(0,132,98,0,1,.7,.26),skin,lump=1.2)
    for z in (22,116): clay(cap([(-92,z,-38),(0,z-3,-68),(92,z,-38)],9),trim,lump=.8)
    if lace: clay(cap([(-84,34,-60),(-50,106,-68),(-17,34,-72),(17,106,-72),(50,34,-68),(84,106,-60)],4.5,smooth=False),CREAM,lump=.2,voxel=1.5)
    if sticks:
        for s in (-1,1): clay([*cap([(s*18,150,-50),(s*92,206,-50)],7.5),ball(s*16,149,15,-50)],WOOD,lump=.6)
@job('drum')
def _(): drum(RED,YEL)
@job('tom')
def _():
    drum(GR2,YEL,sticks=False,lace=False)
    for x,y in ((-58,-58),(0,-68),(58,-58)): clay(cap([(x,40,y),(x,98,y)],6),CREAM,lump=.3)
    clay(ball(0,146,26,-34,1.2,.6,.5),'#d9b98a',lump=.5); clay([*cap([(16,158,-50),(88,222,-50)],8),ball(12,156,19,-50)],ORG,lump=.6)
@job('kick')
def _():
    disc=lambda r,y,c,d: clay(slab([(math.cos(i*math.pi/8)*r,118+math.sin(i*math.pi/8)*r) for i in range(16)],d,13,y=y),c,lump=1.6)
    for s in (-1,1): clay(cap([(s*62,40,-20),(s*86,6,-34)],8),GREY,lump=.4)
    disc(106,0,BLU,70); disc(82,-28,CREAM,30); clay(slab(star(0,116,56,26),18,7,y=-46,smooth=False),YEL,lump=.8,smooth=7)
def cymbal(z,tilt_=0,c=YEL,r=108): clay([ball(0,z,r,0,1,.5,.13,rot=tilt_),ball(0,z+8,30,-2,1,.7,.55)],c,lump=.8,smooth=8)
def stand(z):
    clay(cap([(0,12,10),(0,z,10)],7),GREY,lump=.3)
    for s in (-1,1): clay(cap([(0,50,8),(s*54,8,4)],7),GREY,lump=.3)
@job('hat')
def _(): stand(196); cymbal(134,0,YD); cymbal(166,0,YEL); clay(ball(0,196,11,0),DARK,lump=.2)
@job('crash')
def _():
    stand(140); cymbal(146,.3); clay(ball(-5,166,11,-4),DARK,lump=.2)
    for x,z,r in ((-84,206,27),(88,70,20)): clay(slab(star(x,z,r,r*.42,4),16,5,y=-30,smooth=False),WHITE,lump=.4,voxel=1.6)
def mitt(s,c):  # one clapping hand
    P=turn(-s*.32,s*50,96); f=lambda *l:[(*P(u,v),y) for u,v,y in l]
    clay([*cap(f((0,-50,0),(0,-10,0)),[27,34]),*cap(f((-20,0,-4),(-24,66,-4)),12),*cap(f((-4,4,-4),(-5,78,-4)),12.5),*cap(f((13,2,-4),(15,72,-4)),12),*cap(f((28,-6,-4),(35,48,-4)),11),*cap(f((-s*26,-32,-10),(-s*50,6,-14)),[14,12])],c,lump=1,smooth=5)
    clay([*cap(f((-20,-66,0),(20,-66,0)),17)],BLU if s<0 else RED,lump=.8)
@job('clap')
def _():
    mitt(-1,SK); mitt(1,SKD)
    for x,x1,z in ((0,0,214),(-34,-44,206),(34,44,206)): clay(cap([(x,z-12,-20),(x1,z+16,-20)],6.5),ORG,lump=.3)
@job('songs')
def _():
    clay([*cap([(-46,58),(-46,196)],11),*cap([(70,78),(70,218)],11),*cap([(-46,190),(70,214)],20),*cap([(-46,176),(70,200)],16)],BLU,lump=1.4)
    for x,z,c in ((-70,46,YEL),(46,66,RED)): clay(ball(x,z,42,-8,1.12,.8,.84,rot=.3),c,lump=2)
@job('piano')
def _():
    clay(box(0,98,232,164,54,18),RED,lump=2)
    for i in range(6): clay(box(-87+i*34.8,76,31,108,30,7,y=-22),WHITE,lump=.6,voxel=1.6)
    for i in (0,1,3,4): clay(box(-69.5+i*34.8,98,19,64,26,6,y=-38),DARK,lump=.4,voxel=1.6)
    clay(slab(star(0,158,17,8),12,4,y=-28,smooth=False),YEL,lump=.3,voxel=1.4)
@job('musicbox')
def _():
    clay(box(-8,54,180,100,90,16),PINK,lump=2); clay(box(-8,110,196,24,102,11),'#cf4a78',lump=1.2); clay(slab([(-92,122),(-78,176),(62,176),(76,122)],24,9,y=34,smooth=False),'#f7a8c4',lump=1.2)
    clay(cap([(82,54,-10),(112,54,-10),(112,90,-10)],6,smooth=False),GREY,lump=.2); clay(ball(112,96,13,-10),YEL,lump=.4); clay(slab(star(-8,54,32,15),16,5,y=-48,smooth=False),YEL,lump=.5)
    clay(ball(-26,136,14,0,1.2,.9,.9),PUR,lump=.4); clay(cap([(-14,138,0),(-14,206,0),(16,196,0)],5.5,smooth=False),PUR,lump=.2)
@job('steeldrum')
def _():
    clay([ball(0,96,104,0,1,.72,.62)],GREY,lump=1.6); clay(ball(0,120,104,-4,1,.8,.36),'#d8d5cf',lump=1.2)
    for x,z,r,c in ((-46,128,25,RED),(44,128,25,BLU),(0,106,22,YEL),(0,144,17,GR2)): clay(ball(x,z,r,on(x,z,0,120,-4,104,83,37)-3,1.1,.3,.5),c,lump=.4,voxel=1.6)
    clay(cap([(30,156,-60),(92,222,-60)],7),WOOD,lump=.4); clay(ball(28,154,16,-60),ORG,lump=.5)
@job('parrot',-96,-24,232,284)
def _():
    clay(cap([(-10,46,14),(-36,6,16)],[24,15]),BLU,lump=.8); clay(cap([(0,46,14),(-6,2,18)],[22,13]),RED,lump=.8); clay(egg(0,92,0,58,50,66),GR2,lump=2); clay(egg(16,84,-36,30,22,40),'#ffd95c',lump=1); clay(egg(-42,92,-24,24,30,50,rot=-.12),'#2b8a50',lump=1.2); clay(cap([(-52,62,-46),(-44,48,-46)],[13,6]),BLU,lump=.4)
    clay([egg(10,176,-6,52,46,48)],RED,lump=1.6); clay(ball(28,180,27,-38,1,.45,1),WHITE,lump=.6)
    for x,z,x1,z1 in ((-6,216,-26,236),(8,220,2,246),(20,218,28,240)): clay(cap([(x,z,0),(x1,z1,0)],[10,5]),RED,lump=.4)
    clay(cap([(-14,30,-38),(-14,20,-46)],8),ORG,lump=.2); clay(cap([(20,30,-38),(20,20,-46)],8),ORG,lump=.2); eye(28,186,15,-52,2,0)
    clay(slab([(50,204),(84,196),(102,164),(94,146),(82,162),(50,168)],38,12,y=-26),YEL,lump=.8,smooth=8)
@job('beak',-96,-24,232,284)
def _(): clay(slab([(48,166),(78,162),(84,148),(66,138),(48,146)],30,10,y=-24),YD,lump=.5,smooth=7)
@job('grid')
def _():
    for r in range(4):
        for c in range(4): on_=(r*3+c*5)%4==0 or (r==0 and c%2==0) or (r==2 and c==3); clay(box(-84+c*56,196-r*56,50,50,40 if on_ else 28,12),(BLU,RED,YEL,GR2)[r] if on_ else WHITE,lump=1.2,voxel=1.8)
@job('disco')
def _():
    clay(cap([(0,190),(0,240)],4),GREY,lump=.1); cs=(PINK,BLU,YEL,PUR,TEAL,WHITE,'#d8d5cf')
    clay(ball(0,104,88),GREY,lump=.4)
    for i in range(-4,5):
        la=i*.33; rz=math.cos(la)
        for j in range(-4,5):
            lo=j*.36/max(.3,rz)
            if abs(lo)<1.45: clay(box(math.sin(lo)*rz*92,104+math.sin(la)*92,27.6*.86*(math.cos(lo)*.86+.14),27.6*.92*(math.cos(la)*.8+.2),12,4,y=-math.cos(lo)*rz*92),cs[(i*3+j*5)%7],lump=.2,voxel=1.4,smooth=3)
    for x,z,r in ((-92,196,24),(94,40,20)): clay(slab(star(x,z,r,r*.42,4),14,5,y=-40,smooth=False),WHITE,lump=.3,voxel=1.6)
@job('bridge')
def _():
    clay(box(0,24,240,40,70,12),'#4fb4e8',lump=2.4)
    for s in (-1,1): clay(box(s*58,124,28,184,44,10),GREY,lump=1.4); clay(ball(s*58,222,16,0,1,1,.8),RED,lump=.6)
    clay(box(0,84,240,20,60,8),WOOD,lump=1.4); clay(cap([(-116,110,-30),(-58,208,-30),(-26,142,-30),(0,126,-30),(26,142,-30),(58,208,-30),(116,110,-30)],7),RED,lump=.4)
    for x in (-92,-26,0,26,92): clay(cap([(x,92,-30),(x,(152 if abs(x)>80 else 132 if x else 124),-30)],4.5),RED,lump=.1,voxel=1.5)
@job('spider')
def _():
    c='#5c6bc0'; clay(cap([(0,150),(0,240)],3.5),GREY,lump=.1,voxel=1.5)
    for s in (-1,1):
        for (a,b),(e,f) in (((64,150),(104,118)),((76,112),(116,72)),((72,82),(104,28)),((52,62),(66,8))): clay(cap([(s*24,100,-10),(s*a,b,-16),(s*e,f,-14)],[9,8,6]),'#3f4c96',lump=.3)
    clay(ball(0,96,56,0,1,.9,.94),c,lump=1.6); clay(ball(0,146,36,-16),'#7986cb',lump=1); eyes(15,152,13,-46,0,-1); smile(0,132,11,-51,.5,3)
@job('eraser')
def _(): clay(box(-44,112,104,92,60,16),PINK,lump=1.6); clay(box(48,112,112,96,64,12),BLU,lump=1.4); clay(cap([(16,80,-36),(16,144,-36)],5),WHITE,lump=.2); tilt(.5)
@job('go')
def _(): clay(tri((-96,0),(-96,224),(112,112),30),GR2,lump=2.4,smooth=10,voxel=2.4)
@job('pause')
def _():
    for s in (-1,1): clay(box(s*50,112,64,186,60,22),ORG,lump=2)
@job('stop')
def _(): clay(box(0,112,176,176,64,34),RED,lump=2.6,voxel=2.4)
# ------------------------------------------------------------ Draw
@job('undo')
def _(): clay([*cap([(-34,150,0),(20,150,0),(70,124,0),(74,84,0),(34,52,0),(-34,50,0)],21),*tri((-26,216),(-26,84),(-122,150),16,50)],YEL,lump=1.8,smooth=9)
@job('trash')
def _():
    clay(slab([(-78,164),(78,164),(62,10),(-62,10)],100,18,smooth=False),'#4fb4e8',lump=2,smooth=8)
    for x in (-32,0,32): clay(cap([(x,136,-54),(x*.86,40,-52)],7),BLU,lump=.3)
    clay(cap([(-24,196),(-20,216),(20,216),(24,196)],9),BLU,lump=.4); clay(box(0,180,190,28,110,12),BLU,lump=1.4)
@job('frame')
def _():
    clay(box(0,112,176,136,14,5,y=10),'#a9dcf5',lump=.6); clay(slab([(-88,50),(-88,82),(-46,118),(-12,84),(24,104),(88,66),(88,50)],14,5,y=-2),GRN,lump=.8); clay(ball(44,146,17,-2,1,.6,1),YEL,lump=.5)
    clay([*cap([(-98,40),(98,40)],18),*cap([(-98,184),(98,184)],18),*cap([(-98,40),(-98,184)],18),*cap([(98,40),(98,184)],18)],ORG,lump=1.6,smooth=8)
@job('share')
def _():
    clay(slab([(-78,18),(-78,116),(-42,116),(-42,52),(42,52),(42,116),(78,116),(78,18)],56,12,smooth=False),CREAM,lump=1.6,smooth=8); clay([*cap([(0,78,-6),(0,160,-6)],18),slab([(-54,150),(54,150),(0,228)],46,15,y=-6,smooth=False)],GR2,lump=1.6,smooth=9)
@job('newpage')
def _():
    clay(slab([(-78,10),(-78,216),(34,216),(80,170),(80,10)],22,7,smooth=False),WHITE,lump=1.8,smooth=6); clay(slab([(30,214),(34,166),(78,166)],16,5,y=-14,smooth=False),'#a9dcf5',lump=.6); clay([box(0,88,92,30,24,9,y=-20),box(0,88,30,92,24,9,y=-20)],GR2,lump=.8)
def crayon_big(c,d):
    clay(box(0,78,74,150,68,15),c,lump=1.8); clay(slab([(-31,148),(31,148),(13,214),(-13,214)],50,11,smooth=False),c,lump=1,voxel=1.8,smooth=9)
    clay(box(0,78,78,82,72,12),d,lump=1)
    for z in (52,104): clay(cap([(-26,z,-38),(0,z,-41),(26,z,-38)],4.5),c,lump=.2,voxel=1.4)
WAX=dict(red='#e53935',orange='#fb8c00',yellow='#fdd835',green='#43a047',lightblue='#4fc3f7',blue='#1e63d6',purple='#8e24aa',pink='#f06292',brown='#8d5a2b',gray='#9e9e9e',black='#2f2f38',white='#ffffff')   # PALETTE in src/games/draw-shared.ts
def dim(h,k): return '#'+''.join('%02x'%round(int(h[i:i+2],16)*k) for i in (1,3,5))
for n,c in WAX.items(): job('wax_'+n)(lambda c=c:crayon_big(c,dim(c,.8) if c!='#2f2f38' else '#55555f'))
@job('wax_rainbow')
def _():
    for k,c in enumerate(RB[::-1][1:]): clay(box(0,14+k*25,76-(k%2)*2,27,68,10),c,lump=1,voxel=1.8)
    clay(slab([(-31,152),(31,152),(13,214),(-13,214)],50,11,smooth=False),RED,lump=1,voxel=1.8,smooth=9)
@job('waxbox')
def _():
    for x,c,d,a in ((-66,RED,REDD,.16),(-22,YEL,YD,.05),(22,GR2,'#2d8a50',-.05),(66,BLU,BLD,-.16)): crayon(c,d,x,136,a,.9,14)
    clay(box(0,62,210,118,84,16),ORG,lump=2.2); clay(box(0,62,150,48,20,9,y=-40),CREAM,lump=.8); clay(cap([(-54,58,-54),(-30,72,-54),(-8,54,-54),(16,72,-54),(40,56,-54),(56,68,-54)],6),RED,lump=.2)
@job('sparkle')
def _():
    for x,z,r,c in ((-24,130,98,YEL),(76,58,54,PINK),(-78,34,28,BLU)): clay(slab(star(x,z,r,r*.36,4),r*.42,r*.13,smooth=False),c,lump=1,smooth=7,voxel=1.8)
@job('stamp')
def _():
    clay([ball(0,190,36),*cap([(0,170),(0,96)],[22,28])],ORG,lump=1.4,smooth=9); clay(box(0,78,188,44,80,13),WOOD,lump=1.6); clay(box(0,46,172,22,76,8),RED,lump=1); clay(cap([(-70,12),(70,12)],9),RED,lump=.4)
@job('neon')
def _(): clay(cap([(-98,64),(-56,154),(-14,96),(26,96),(60,170),(100,186)],20),'#19c9e6',lump=1.4); clay(cap([(-98,68,-18),(-56,158,-18),(-14,100,-18),(26,100,-18),(60,174,-18),(100,190,-18)],7),'#d9fbff',lump=.4)
@job('trail')
def _():
    for x,z in ((-108,14),(108,226)): clay(ball(x,z,8),GREY,lump=.2)
    for x,z,r,c in ((-72,52,46,YEL),(0,120,46,RED),(70,190,46,BLU)): clay(slab(star(x,z,r,r*.46),24,8,smooth=False),c,lump=.8,smooth=7,voxel=1.8)
@job('butterfly')
def _():
    for s in (-1,1):
        clay(ball(s*60,150,54,0,1,.4,.92,rot=s*.4),PINK,lump=1.6); clay(ball(s*48,74,40,0,1,.4,.9),ORG,lump=1.4); clay(ball(s*66,156,24,-21,1,.4,1),YEL,lump=.8); clay(ball(s*48,74,16,-15,1,.4,1),YEL,lump=.6); clay(cap([(s*5,176,-8),(s*20,206,-10),(s*36,212,-10)],5),DARK,lump=.3)
    clay(cap([(0,50),(0,170)],15,y=-8),DARK,lump=1)
@job('scene')
def _():
    clay(box(0,112,228,184,24,20),'#8fd0f2',lump=1.4); clay(ball(56,158,24,-14,1,.5,1),YEL,lump=.8); clay([ball(-52,160,17,-14,1.3,.5,.8),ball(-34,168,17,-14,1,.5,.9)],WHITE,lump=.8); clay(slab([(-108,26),(-108,78),(-76,100),(-42,104),(0,84),(34,86),(66,102),(108,78),(108,26)],26,9,y=-12,smooth=False),GRN,lump=1.4,smooth=9)
@job('squiggle')
def _():
    p=[(-102,52),(-74,132),(-44,180),(-14,136),(8,70),(38,50),(62,108),(84,178),(104,190)]
    for i,c in enumerate((RED,ORG,YEL,GR2,BLU,PUR,PINK,PINK)): a,b=p[i],p[i+1]; clay(cap([a,((a[0]+b[0])/2,(a[1]+b[1])/2),b],21),c,lump=1)
@job('ball')
def _(): clay(ball(0,112,104,0,1,.6,1),WHITE,lump=2)
# ------------------------------------------------------------ Dino Dig
@job('soil',0,0,600,600,1.07)
def _():
    random.seed(11)
    for k,(c,z0) in enumerate((('#8a5230',640),('#9d6337',470),('#75421f',330),('#8a5230',190),('#5f341d',84))):
        top=[(x,z0+13*math.sin(x/96+k*2.1)+7*math.sin(x/41+k*3)) for x in range(-60,700,30)]; clay(slab([(720,-80)]+top[::-1]+[(-80,-80)],50,16,y=-k*24,smooth=False),c,voxel=6,smooth=9,lump=5,lscale=70,tile=700)
    for i in range(30):
        x,z=random.uniform(10,590),random.uniform(14,520); k=sum(z<t for t in (470,330,190,84)); r=random.uniform(7,19); clay(ball(x,z,r,-k*24-24,1.25,.6,.85,random.uniform(-.4,.4)),random.choice(('#c99a6c','#4a2614','#b9aaa0','#dcc3a2')),lump=1.4)
    clay(cap([(-60,588),(180,592),(420,586),(660,592)],30,y=-130),'#5fb43a',voxel=5,smooth=6,lump=5,lscale=46)
    for i in range(46): x=random.uniform(4,596); l=random.uniform(12,24); clay(cap([(x,572,-150),(x+random.uniform(-7,7),566-l,-152)],7,r2=3,smooth=False),random.choice(('#74c74a','#4d9c2f','#5fb43a')),lump=.4,voxel=2.8,smooth=2)
def marker(tip):
    if not tip: clay(box(0,78,64,142,60,15),WHITE,lump=1.6); clay(slab([(-32,146),(32,146),(20,176),(-20,176)],52,8,smooth=False),GREY,lump=.8,smooth=6)
    clay([box(0,60,68,34,64,10),*tri((-20,166),(20,166),(8,226),9,34)],WHITE,lump=.8,smooth=6); tilt(-.55)
@job('marker')
def _(): marker(False)
@job('markertip')
def _(): marker(True)
# ------------------------------------------------------------ animals: faces, as big as the square allows, and a few whole
def pads(e,z,y,r,c=CREAM,sx=1.0): clay([ball(-e,z,r,y,sx,.6,.84),ball(e,z,r,y,sx,.6,.84)],c,lump=.8)
def cheek_smile(z,y,r=12): smile(-r,z,r,y,.5,3.2); smile(r,z,r,y,.5,3.2)
@job('dog')
def _():
    C='#c4803f'; K='#6d3f22'; clay(egg(0,112,0,84,64,92),C,lump=2.4); clay(ball(38,150,36,-44,1,.4,1.05),CREAM,lump=1.4)
    for s in (-1,1): clay([ball(s*86,166,30,-6,.9,.5,1),ball(s*100,118,32,-10,.8,.5,1.4)],K,lump=1.4,smooth=12)
    clay(ball(0,40,22,-62,.85,.5,1.2),PINK,lump=.6); pads(24,76,-58,34); nose(0,104,-86,21); cheek_smile(76,-82,14); eyes(36,146,18,-60,0,-1)
@job('cat')
def _():
    O='#ff9a2e'; S='#d9660a'; clay(egg(0,104,0,98,64,84),O,lump=2.4)
    for s in (-1,1): clay(slab([(s*20,170),(s*76,228),(s*98,130)],28,9,y=0,smooth=False),O,lump=1.2,smooth=9); clay(slab([(s*44,178),(s*72,208),(s*82,152)],12,4,y=-16,smooth=False),'#f7a3b2',lump=.4,smooth=6,voxel=1.6)
    for x in (-22,0,22): clay(cap([(x,184-abs(x)*.25,-26),(x*.8,154,-52)],6.5),S,lump=.6)
    for s in (-1,1):
        clay(cap([(s*96,112,-22),(s*76,108,-40)],6),S,lump=.4); clay(cap([(s*94,92,-24),(s*74,92,-42)],6),S,lump=.4)
        for z in (82,66): clay(cap([(s*46,z,-62),(s*108,z+(z-74)*1.3,-50)],3),CREAM,lump=.2,voxel=1.2)
    pads(18,70,-58,25); clay(ball(0,90,11,-80,1.25,.6,.8),PINK,lump=.3,voxel=1.4); cheek_smile(68,-74,12); eyes(38,122,19,-56,0,-1)
@job('pig')
def _():
    P='#f59bb0'; Q='#ea7793'; clay(egg(0,104,0,98,66,88),P,lump=2.6)
    for s in (-1,1): clay(slab([(s*28,172),(s*92,212),(s*90,134)],24,9,y=-24,smooth=False),Q,lump=1.2,smooth=9); clay(ball(s*66,82,15,-48,1,.4,.8),PINK,lump=.5)
    clay(egg(0,96,-64,44,24,34),Q,lump=1.4)
    for x in (-16,16): clay(ball(x,97,8,-87,1,.5,1.4),'#a34a5e',**INK)
    smile(0,46,22,-60,.5,4,'#8d3a4d'); eyes(40,138,18,-54,1,-1)
@job('horse')
def _():
    C,K='#a4622f','#3f2415'; clay([egg(4,142,0,58,52,60),egg(-22,78,-10,46,46,50),*cap([(38,120,10),(56,30,16)],[44,50])],C,lump=2,smooth=14); clay(egg(-34,56,-26,46,40,34),'#d8a873',lump=1.2)
    clay([*cap([(8,204,-10),(48,186,4),(82,136,10),(94,76,14),(92,22,16)],[17,23,24,24,20])],K,lump=3,lscale=30); clay(cap([(-4,204,-26),(-18,182,-44),(-22,160,-50)],[14,13,7]),K,lump=1)
    for x in (-14,36): clay(slab([(x-15,186),(x+15,186),(x+2,236)],20,8,y=-6,smooth=False),C,lump=.8,smooth=8)
    for x in (-56,-34): clay(ball(x,62,6.5,-64,.9,.5,1.3),'#7a4f30',**INK)
    clay(cap([(-62,42,-54),(-42,34,-62),(-20,40,-62)],3.4),'#7a4f30',**INK); eye(-14,132,16,-52,-2,-1)
@job('sheep')
def _():
    W='#fff8ea'; K='#4b3a35'; random.seed(3)
    for x,y in ((-6,-24),(62,-24)): clay(cap([(x,60,y),(x,14,y)],13),K,lump=.6)
    for x,y in ((18,18),(84,18)): clay(cap([(x,60,y),(x,16,y)],12),K,lump=.6)
    o=[egg(36,108,0,66,44,50)]
    for i in range(15): a=i*2*math.pi/15; o.append(ball(36+math.cos(a)*62,108+math.sin(a)*48,24,-4))
    for x,z in ((10,120),(44,134),(66,106),(24,92),(52,82),(-6,96)): o.append(ball(x,z,25,-30))
    clay(o,W,lump=2,smooth=5); clay(egg(-62,122,-34,34,30,46),K,lump=1.2)
    for s in (-1,1): clay(ball(-62+s*44,142,17,-26,1.3,.5,.7,rot=-s*.25),K,lump=.6)
    clay([ball(-62+k*20,166-abs(k)*4,18,-32) for k in (-1,0,1)],W,lump=1.2,smooth=4); eyes(14,130,11,-60,-1,-1,x=-64); smile(-64,100,10,-62,.5,3,'#e9b9ae')
@job('chicken')
def _():
    W='#fff8ea'; clay([ball(-22,204,17),ball(4,214,19),ball(28,202,16)],RED,lump=1); clay(egg(0,104,0,80,62,96),W,lump=2.4); clay(ball(0,58,20,-56,.75,.5,1.2),RED,lump=.8)
    clay(slab([(-26,106),(26,106),(0,74)],30,8,y=-66,smooth=False),ORG,lump=.6,smooth=7); clay(slab([(-26,104),(26,104),(0,122)],30,8,y=-66,smooth=False),YEL,lump=.6,smooth=7); eyes(36,138,17,-52,0,-1)
    for s in (-1,1): clay(ball(s*76,70,28,-6,.6,.7,1.2,rot=s*.3),'#ecdcc0',lump=1)
@job('chick')
def _():
    Y='#ffd23a'; clay(egg(0,106,0,92,66,92),Y,lump=2.6); clay([*cap([(0,192,-4),(-8,222,-4)],[9,5]),*cap([(2,192,-4),(12,220,-4)],[9,5])],Y,lump=.6)
    for s in (-1,1): clay(ball(s*90,84,26,-6,.55,.7,1.25,rot=s*.35),'#f5b400',lump=1); clay(cap([(s*30,16,-24),(s*30,8,-46)],[8,11]),ORG,lump=.3)
    clay(slab([(-20,112),(20,112),(0,132)],26,7,y=-70,smooth=False),ORG,lump=.4,smooth=6); clay(slab([(-20,110),(20,110),(0,88)],26,7,y=-70,smooth=False),'#e8640f',lump=.4,smooth=6); eyes(36,142,17,-54,0,-1); cheeks(58,108,-56,'#ffab5e',12)
@job('duck')
def _():
    G='#2f9457'; clay([egg(26,72,0,86,54,54),*cap([(92,86,6),(120,118,8)],[28,9])],'#f3ead8',lump=2.2,smooth=10); clay(egg(40,84,-34,56,24,32,rot=.1),'#a77b52',lump=1.6); clay([egg(-34,82,-8,46,44,50)],'#8a5a34',lump=1.4)
    clay(cap([(-52,112,-12),(-54,130,-12)],[32,30]),WHITE,lump=.8); clay([*cap([(-54,138,-12),(-54,150,-12)],[31,32]),ball(-54,182,44,-12)],G,lump=1.4,smooth=10); clay([egg(-104,168,-20,27,24,11),egg(-98,176,-20,20,20,13)],YEL,lump=.6,smooth=6); eye(-62,196,13,-50,-2,0)
    for x in (4,44): clay(cap([(x,24,-20),(x-4,8,-34)],[7,10]),ORG,lump=.3)
@job('rabbit')
def _():
    W='#fffaf0'; 
    for s in (-1,1): clay(cap([(s*30,140,6),(s*40,196,6),(s*36,230,6)],[24,23,17]),W,lump=1.2); clay(cap([(s*32,158,-12),(s*39,196,-14),(s*36,222,-10)],[11,12,8]),'#f7a3b2',lump=.5)
    clay(egg(0,84,0,84,62,76),W,lump=2.2); pads(19,58,-56,25,'#f5e8d2'); clay(ball(0,78,12,-78,1.25,.6,.85),PINK,lump=.3,voxel=1.4); clay(box(0,36,24,26,12,5,y=-68),WHITE,lump=.2,voxel=1.4); clay(cap([(0,46,-75),(0,26,-75)],1.8),GREY,lump=0,voxel=1); eyes(34,104,18,-54,0,-1); cheeks(60,70,-48,'#f7b9c4',13)
@job('mouse')
def _():
    G='#a9a4b8'; ears(68,164,46,G,'#f3a9b8',6); clay(egg(0,92,0,78,60,76),G,lump=2.2); clay(egg(0,64,-46,44,34,34),'#dcd7e4',lump=1); clay(ball(0,72,14,-82,1.15,.8,.95),PINK,lump=.4)
    for s in (-1,1):
        for z in (64,50): clay(cap([(s*26,z,-74),(s*84,z+(z-57)*1.4,-62)],2.6),DARK,lump=.1,voxel=1.1)
    smile(0,46,14,-76,.5,3.4); eyes(32,112,17,-52,0,-1)
@job('bear')
def _():
    C='#8f5a33'; ears(66,184,32,C,'#d8a873',4); clay(egg(0,106,0,92,66,88),C,lump=2.6); clay(egg(0,76,-52,46,30,36),'#e3b987',lump=1.2); nose(0,94,-80,17); smile(0,62,16,-80,.5,3.8); eyes(38,130,17,-54,0,-1)
@job('panda')
def _():
    ears(68,184,33,DARK,'#5a4a45',4); clay(egg(0,104,0,94,66,88),'#fffaf0',lump=2.6)
    for s in (-1,1): clay(ball(s*40,122,28,-46,.9,.45,1.15,rot=s*.5),DARK,lump=1)
    eyes(38,124,14,-62,0,0); clay(egg(0,74,-54,34,20,26),'#f1e6d3',lump=.8); nose(0,86,-74,15); smile(0,62,13,-74,.5,3.6)
@job('monkey')
def _():
    C,F='#8a5330','#f0c08f'; ears(94,112,32,C,F,2); clay(egg(0,112,0,86,62,90),C,lump=2.4); clay(cap([(-6,200,0),(4,222,0),(16,218,0)],[14,9,6]),C,lump=.6); clay([ball(-26,134,38,-40,1,.5,1),ball(26,134,38,-40,1,.5,1),egg(0,82,-44,58,26,40)],F,lump=1.2,smooth=10)
    for x in (-9,9): clay(ball(x,102,4.6,-66,1,.5,1.2),'#7a4a2a',**INK)
    smile(0,74,26,-70,.5,4.4,'#7a3a2a'); eyes(26,138,17,-60,0,-1)
@job('tiger')
def _():
    O='#ff9226'; ears(66,182,30,O,CREAM,4); clay(egg(0,106,0,92,66,88),O,lump=2.4)
    for x,x1,z,z1 in ((0,0,190,158),(-26,-18,182,158),(26,18,182,158)): clay(cap([(x,z,-26),(x1,z1,-52)],[8,4.5]),DARK,lump=.3)
    for s in (-1,1):
        for z in (124,100,78): clay(cap([(s*89,z,-20),(s*60,z-3,-50)],[8,4]),DARK,lump=.3)
    pads(23,74,-58,31); nose(0,97,-82,15,'#d9576f'); cheek_smile(74,-80,13); eyes(36,132,18,-54,0,-1)
@job('frog')
def _():
    clay([egg(0,84,0,104,66,74),ball(-52,152,40,-10),ball(52,152,40,-10)],GRN,lump=2.4,smooth=12); clay(egg(0,48,-34,72,36,36),'#cfe88f',lump=1.4); eyes(52,160,25,-34,0,-1); clay(cap([(-70,88,-52),(-38,68,-66),(0,62,-70),(38,68,-66),(70,88,-52)],4.6),'#2f5a1f',**INK)
    for s in (-1,1): clay(ball(s*82,76,13,-46,1,.4,.8),'#f39aa6',lump=.5); clay(ball(s*11,108,4,-64,1,.5,1),'#2f6b1e',**INK)
@job('owl')
def _():
    C='#8a5a34'; 
    for s in (-1,1): clay(slab([(s*24,196),(s*84,230),(s*82,150)],28,10,y=0,smooth=False),C,lump=1,smooth=9); clay(egg(s*82,84,-10,22,34,54,rot=s*.12),'#6d4526',lump=1.4)
    clay([egg(0,96,0,82,60,90),egg(0,152,-4,82,58,58)],C,lump=2.2,smooth=12); clay(egg(0,66,-34,54,34,56),'#e8c794',lump=1.2)
    for x,z in ((-22,84),(22,84),(0,70),(-22,54),(22,54),(0,98)): clay(cap([(x-9,z+5,-70),(x,z-3,-72),(x+9,z+5,-70)],3.4),C,lump=.1,voxel=1.3)
    for s in (-1,1): clay(ball(s*36,154,38,-42,1,.4,1),'#f3dcb2',lump=1)
    eyes(35,154,24,-54,0,0); clay(slab([(-14,136),(14,136),(0,106)],22,6,y=-70,smooth=False),ORG,lump=.4,smooth=6)
    for s in (-1,1): clay([ball(s*26+k*11,9,8,-46) for k in (-1,0,1)],ORG,lump=.2)
@job('penguin')
def _():
    for s in (-1,1): clay(egg(s*82,92,-4,18,26,54,rot=s*.3),'#2b3346',lump=1); clay(ball(s*30,12,24,-34,1.15,1,.5),ORG,lump=.8)
    clay([egg(0,90,0,76,58,82),ball(0,168,58,-2)],'#2b3346',lump=2,smooth=14); clay([egg(0,82,-28,56,38,66),ball(-22,164,31,-34,1,.6,1),ball(22,164,31,-34,1,.6,1)],WHITE,lump=1.4,smooth=10); eyes(24,172,14,-52,0,-1); clay(slab([(-17,158),(17,158),(0,136)],26,7,y=-60,smooth=False),ORG,lump=.4,smooth=6); cheeks(44,146,-48,'#f7b9c4',10)
@job('turtle')
def _():
    S,D='#8a6a34','#6b4f22'
    for x,y in ((-34,-26),(52,-26)): clay(cap([(x,46,y),(x,16,y)],[24,21]),GRN,lump=1)
    clay(cap([(86,50,0),(114,36,0)],[14,5]),GRN,lump=.5); clay(cap([(-54,66,-14),(-84,104,-20)],[26,24]),GRN,lump=1); clay(egg(-90,128,-22,34,30,32),GRN,lump=1.4)
    clay(slab([(-78,56),(-68,110),(-20,156),(30,158),(78,118),(92,56)],104,34),S,lump=2); clay(cap([(-80,56,-30),(8,48,-48),(94,56,-30)],13),'#d9b45c',lump=1)
    for x,z,r in ((8,112,27),(-38,92,21),(52,94,22),(8,142,14)): clay(slab([(x+math.cos(i*math.pi/3)*r,z+math.sin(i*math.pi/3)*r) for i in range(6)],16,6,y=-52,smooth=False),D,lump=.6,smooth=7)
    clay(cap([(-114,118,-40),(-98,112,-48),(-82,118,-48)],3.2),'#2f5a1f',**INK); eye(-92,138,12,-46,-2,0)
@job('bee')
def _():
    for x,a in ((-6,.35),(34,-.2)): clay(egg(x,176,8,30,12,46,rot=a),'#d6eef7',lump=1)
    clay(egg(14,96,0,86,58,60),YEL,lump=2)
    for x in (-6,32,68):
        k=lambda t:(x,96+math.cos(t)*60*math.sqrt(max(0,1-((x-14)/86)**2)),-math.sin(t)*58*math.sqrt(max(0,1-((x-14)/86)**2))); clay(cap([k(math.pi*i/8) for i in range(9)],9.5),DARK,lump=.6)
    clay(cap([(96,94),(118,90)],[10,3]),DARK,lump=.2); clay(ball(-62,106,46,-10),YEL,lump=1.4)
    for x,x1 in ((-76,-96),(-52,-44)): clay([*cap([(x,146,-10),(x1,186,-14)],4),ball(x1,190,9,-14)],DARK,lump=.2)
    smile(-70,88,15,-52,.5,3.6); eyes(18,114,14,-46,-1,0,x=-68); clay(ball(-32,92,9,-48,1,.4,.8),'#ff9b6a',lump=.3)
@job('whale')
def _():
    B='#3f8fd6'; clay([egg(-24,82,0,88,60,66),*cap([(40,76,4),(88,112,6)],[42,14])],B,lump=2.4,smooth=12); clay([ball(74,146,22,6,1.25,.5,.62,rot=-.7),ball(108,138,22,6,1.25,.5,.62,rot=.6)],B,lump=1,smooth=8); clay(egg(-36,46,-20,72,46,34),'#d8ecf7',lump=1.4)
    for x in (-74,-50,-26): clay(cap([(x,62,-62),(x+5,34,-60)],3),'#9cc6e2',lump=.1,voxel=1.3)
    clay(cap([(-30,150,-4),(-30,184,-4),(-52,208,-4),(-70,196,-4)],[8,8,8,6]),'#a5dbf6',lump=.5); clay(cap([(-30,184,-4),(-8,208,-4),(10,196,-4)],[8,8,6]),'#a5dbf6',lump=.5); clay(ball(8,62,20,-56,1.3,.4,.7,rot=-.5),BLD,lump=.8); eye(-66,96,12,-50,-1,0); smile(-86,78,10,-46,.4,3)
@job('hammer')
def _(): clay(cap([(0,8),(0,176)],15),WOOD,lump=1.4); clay(box(-14,190,130,52,58,14),GREY,lump=1.8); clay(box(-86,190,24,64,66,10),'#8b847a',lump=1); clay(slab([(48,214),(48,166),(110,186)],50,10,smooth=False),GREY,lump=1,smooth=8); tilt(.45)
@job('wheelpic')
def _(): wheel(0,112,106,y=0,hub='#d9d4cc',depth=60,tread=True); [clay(ball(math.cos(a)*27,112+math.sin(a)*27,6.5,-56),DARK,lump=.1,voxel=1.3) for a in [i*2*math.pi/5+.3 for i in range(5)]]
@job('trafficlight')
def _():
    clay(box(0,122,104,224,66,24),DARK,lump=2)
    for z,c in ((190,RED),(122,YEL),(54,GR2)): clay(ball(0,z,30,-26,1,.7,1),c,lump=.8); clay(cap([(-33,z+10,-38),(0,z+34,-48),(33,z+10,-38)],5.5),'#5a443d',lump=.2)
@job('medal1')
def _(): medal('1',YEL,'#a85a00')
@job('apple')
def _():
    clay([ball(-34,104,66,0,1,.9,1.1),ball(34,104,66,0,1,.9,1.1),ball(0,84,70,0,1,.9,1)],RED,lump=2,smooth=16); clay(cap([(0,160,-10),(4,192,-10),(16,212,-10)],8),'#7a4526',lump=.4); clay(ball(46,200,28,-10,1.35,.35,.62,rot=.4),GRN,lump=.6); clay(cap([(-62,138,-44),(-70,112,-46)],7),'#ff8f86',lump=.2)
@job('carrot')
def _():
    clay([ball(0,34+i*6,8+i*1.75,0,1,.9,.6) for i in range(22)],ORG,lump=1.6,smooth=8)
    for x,z in ((-14,124),(18,100),(-10,78)): clay(cap([(x-13,z,-36+(130-z)*.2),(x+13,z-2,-36+(130-z)*.2)],4),'#d65f0b',lump=.2)
    for a in (-.5,-.18,.18,.5): clay([ball(math.sin(a)*(30+k*17),166+math.cos(a)*(k*17),13-abs(k-1.5)*2,0) for k in range(4)],GRN if abs(a)>.3 else GRD,lump=.8,smooth=4)
    tilt(-.6)
# ------------------------------------------------------------ more round buttons for the tools
@job('shuffle')
def _():
    for c,a,y in ((BLU,1,-10),(ORG,-1,12)):
        z=lambda v:112+a*v
        clay([*cap([(-108,z(-54),y),(-58,z(-50),y),(0,z(0),y),(48,z(50),y),(66,z(54),y)],17),tri((62,z(54)-46),(62,z(54)+46),(122,z(54)),12,44,y)],c,lump=1.4,smooth=8)
@job('sponge')
def _():
    clay(box(0,112,224,140,84,26),YEL,lump=3,voxel=2.4); random.seed(4)
    for x,z,r in ((-74,146,14),(-30,162,9),(14,140,16),(66,156,11),(88,116,9),(-90,96,9),(-48,104,12),(-6,96,9),(44,98,13),(-66,62,12),(-22,64,10),(24,58,9),(78,70,13)): clay(ball(x,z,r,-42,1,.25,.9),YD,lump=.6,voxel=1.6)
    for x,z,r in ((-104,192,22),(-68,212,15),(96,34,20),(112,62,11)): clay(ball(x,z,r,-46),'#d8f0fa',lump=.4)
@job('lower')
def _():
    for ch,c,x,z in (('a',RED,-74,60),('b',BLU,4,60),('c',YEL,82,60)): clay(text(ch,128,48,11,x=x,z=z,fat=-2),c,voxel=1.8,smooth=5,lump=2.2)
