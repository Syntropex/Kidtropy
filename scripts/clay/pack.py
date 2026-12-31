"""Cuts the modelled pictures (shapes.py) into the app: public/clay/*.webp.

    python pack.py          # all of them
    python pack.py star     # these

A plain picture is trimmed and set in a 256 square (192 for the small ones), filling about 94% of it, like the
pictures in public/pics. The ones in WIDE keep their own shape.
"""
import json, os, sys
import numpy as np
from PIL import Image
WORK=os.environ.get('CLAY_WORK','/tmp/kidtropy-clay'); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../public/clay'); os.makedirs(OUT,exist_ok=True)
SIZE=256
# Only ever shown small (round buttons, tiles, crayons): fewer pixels are enough.
SMALL=set('''right left thumb bulb again more die cross undo trash share newpage stamp neon trail butterfly scene eraser go pause stop search ear pick medal2 speaker
 shapes abacus scale plus minus cube openbook croissant clock cards hundred ten pencil croc ruler shuffle sponge lower lock house play controller target books toolbox check point palette numbers letters mic note sparkle squiggle waxbox'''.split())
WIDE=dict(wordmark=900)   # name: width in pixels
SKIP={'ball','medal3'}                # made on the way to something else
TOGETHER=dict(parrot=320,beak=320,marker=160,markertip=160)  # two pieces of one picture: they keep their places
# Which emoji each picture stands for: icon() in src/lib/ui.ts reads this from src/data/clay.json.
GLYPHS={'🐮':'cow','🖍':'crayons','🎵':'note','🎤':'mic','👆':'point','🔢':'numbers','🎨':'palette','🦴':'bone','🏁':'flag','🔤':'letters',
 '🎮':'controller','🎯':'target','📚':'books','🧰':'toolbox','✅':'check','🌈':'rainbow','🚚':'truck','🏗':'digger','🦖':'trex','🦁':'lion','🐄':'cowside','🏎':'racecar',
 '⭐':'star','🔒':'lock','🏠':'house','🚜':'tractor','🔊':'speaker','➡':'right','⬅':'left','👍':'thumb','💡':'bulb','❓':'question','🔍':'search','👂':'ear','⛏':'pick',
 '🏆':'trophy','🥈':'medal2','🔁':'again','🔄':'more','🎲':'die','❌':'cross',
 '🔺':'shapes','🧮':'abacus','🐘':'elephant','⚖':'scale','➕':'plus','➖':'minus','🧊':'cube','📖':'openbook','🥐':'croissant','🕒':'clock','🃏':'cards','💯':'hundred','🔟':'ten','✏':'pencil','🐊':'croc','📏':'ruler','🧱':'bricks','🚒':'firetruck','🐭':'mouse','▶':'play','🔀':'shuffle','🧽':'sponge','🔡':'lower','🥇':'medal1','🦆':'duck'}
# Which catalog item (src/data/items.ts) each picture stands for: pic() reads src/data/clay-items.json.
ITEMS=dict(car='car_red',racecar='racecar',firetruck='firetruck',police='police',ambulance='ambulance',bus='bus',taxi='taxi',pickup='truck_red',delivery='truck',semi='semi',garbage='garbage',tow='tow',monster='monster',train='train',
 excavator='digger',bulldozer='bulldozer',dumptruck='dumptruck',mixer='mixer',roller='roller',crane='crane',cone='cone',tractor='tractor',brick='bricks',hammer='hammer',
 trex='trex',longneck='longneck',triceratops='triceratops',stegosaurus='stegosaurus',pterodactyl='pterodactyl',bone='bone',fossil='fossil',egg='egg',gem='gem',volcano='volcano',
 lion='lion',tiger='tiger',elephant='elephant',monkey='monkey',bear='bear',panda='panda',penguin='penguin',whale='whale',turtle='turtle',frog='frog',owl='owl',bee='bee',rabbit='rabbit',mouse='mouse',dog='dog',cat='cat',
 cow='cow',pig='pig',sheep='sheep',horse='horse',chicken='chicken',duck='duck',chick='chick',apple='apple',carrot='carrot',
 flag='flag',trophy='trophy',trafficlight='trafficlight',wheel='wheelpic',medal='medal1')
def trim(a): return a.crop(a.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox())
def tight(a,gap=3,hop=(0,-9,5,-6,7,-4,6,-7),lean=(-3,2,-2,3,-3,2,-2,3)):  # letters pushed together, a little up and down
    al=np.asarray(a.getchannel('A')).max(0)>20; runs=[]; s=None
    for i,v in enumerate(list(al)+[False]):
        if v and s is None: s=i
        if not v and s is not None: runs.append((s,i)); s=None
    L=[]
    for k,(p,q) in enumerate(runs):
        l=Image.new('RGBA',(q-p+60,a.height+60)); l.paste(a.crop((p,0,q,a.height)),(30,30)); l=l.rotate(lean[k%8],Image.BICUBIC); bb=l.getbbox(); L.append((l.crop((bb[0],0,bb[2],l.height)),hop[k%8]))
    o=Image.new('RGBA',(sum(l.width+gap for l,_ in L),a.height+90)); x=0; pk=None
    for l,h in L:   # as close as their shapes allow, row by row
        e=np.asarray(l.getchannel('A'))>60; lf=np.where(e.any(1),e.argmax(1),9999); lf=np.pad(np.roll(np.pad(lf,(0,40),constant_values=9999),15+h),(0,max(0,o.height-len(lf)-40)),constant_values=9999)[:o.height]
        if pk is not None: d=lf-pk; near=np.array([d[max(0,i-8):i+9].min() for i in range(len(d))]); x=int(gap-near.min())
        o.alpha_composite(l,(max(0,x),15+h)); w=e.shape[1]; rt=np.where(e.any(1),w-e[:,::-1].argmax(1),-9999); rt=np.pad(np.roll(np.pad(rt,(0,40),constant_values=-9999),15+h),(0,max(0,o.height-len(rt)-40)),constant_values=-9999)[:o.height]
        pk=np.where(rt>0,x+rt,-9999) if pk is None else np.maximum(pk,np.where(rt>0,x+rt,-9999))
    return trim(o)
def one(n):
    if n=='soil': Image.open(f'{WORK}/out/{n}.png').convert('RGB').resize((640,640),Image.LANCZOS).save(f'{OUT}/{n}.webp',quality=58,method=6); return
    if n in TOGETHER:
        a=Image.open(f'{WORK}/out/{n}.png').convert('RGBA'); o=Image.new('RGBA',(max(a.size),)*2); o.paste(a,((o.width-a.width)//2,(o.height-a.height)//2)); o.resize((TOGETHER[n],)*2,Image.LANCZOS).save(f'{OUT}/{n}.webp',quality=74,method=6,alpha_quality=80); return
    a=trim(Image.open(f'{WORK}/out/{n}.png').convert('RGBA'))
    if n=='wordmark': a=tight(a)
    if n in WIDE: o=a.resize((WIDE[n],round(a.height*WIDE[n]/a.width)),Image.LANCZOS)
    else:
        size=192 if n in SMALL or n.startswith('wax_') else SIZE; k=size*.94/max(a.size); a=a.resize((max(1,round(a.width*k)),max(1,round(a.height*k))),Image.LANCZOS); o=Image.new('RGBA',(size,size)); o.paste(a,((size-a.width)//2,(size-a.height)//2))
    o.save(f'{OUT}/{n}.webp',quality=70,method=6,alpha_quality=70)
if __name__=='__main__':
    for n in sys.argv[1:] or sorted(f[:-4] for f in os.listdir(WORK+'/out') if f.endswith('.png')):
        if n not in SKIP: one(n)
    have=lambda m:{k:v for k,v in m.items() if os.path.exists(f'{OUT}/{v}.webp')}
    for f,m in (('clay',GLYPHS),('clay-items',ITEMS)): json.dump(have(m),open(f'{OUT}/../../src/data/{f}.json','w'),ensure_ascii=False,indent=2); open(f'{OUT}/../../src/data/{f}.json','a').write('\n')
    print(round(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))/1024),'KB in public/clay')
