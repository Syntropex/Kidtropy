# The clay's skin (thumbprints, dents, smears; seamless), written once to CLAY_WORK for clay.py.
# Needs numpy, scipy and pillow.
import os
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
N=2048; rng=np.random.default_rng(4)
def noise(s): 
    a=gaussian_filter(rng.standard_normal((N,N)),s,mode='wrap'); return a/a.std()
H=0.0*noise(3)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
w1,w2=noise(26),noise(26); br=noise(5)
def prnt(cx,cy,R,rot,depth):
    global H
    dx=(xx-cx+N/2)%N-N/2; dy=(yy-cy+N/2)%N-N/2
    c,s=np.cos(rot),np.sin(rot); u=(dx*c+dy*s)/R; v=(-dx*s+dy*c)/(R*1.35)
    d=np.sqrt(u*u+v*v); m=np.clip((1-d)/0.28,0,1); m=m*m*(3-2*m)
    # loops round a core a little below the middle, arching over it
    q=np.sqrt((u*1.0)**2+((v+0.0-0.28)*np.where(v<0.28,0.9,0.42))**2)
    ph=q*R/5.2+0.22*w1+0.05*w2
    ridge=np.sin(ph*2*np.pi)*(0.75+0.25*np.tanh(br*1.5))
    H=H*(1-0.55*m)+(-depth*m*(1-0.35*d*d)+0.22*ridge*m)
pts=[]
for i in range(400):
    p=rng.uniform(0,N,2)
    if all(np.hypot(*(((p-q)+N/2)%N-N/2))>205 for q in pts): pts.append(p)
for p in pts[:52]:
    if rng.random()<.72: prnt(p[0],p[1],rng.uniform(62,92),rng.uniform(-.9,.9),rng.uniform(.5,1.1))
H=H+0.42*noise(60)+0.16*noise(18)+0.035*noise(2.2)
# little nicks and crumbs
for i in range(150):
    x,y=rng.integers(0,N,2); r=rng.uniform(2,6)
    dx=(xx-x+N/2)%N-N/2; dy=(yy-y+N/2)%N-N/2
    H+= (rng.choice([-1,1]))*0.5*np.exp(-(dx*dx+dy*dy)/(2*r*r))
H=(H-H.min())/(H.max()-H.min())
Image.fromarray((H*65535).astype(np.uint16)).save(os.environ.get('CLAY_WORK','/tmp/kidtropy-clay')+'/skin.png')
