# The clay's skin (soft dents and a few nicks; seamless), written once to CLAY_WORK for clay.py.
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
# No thumbprints: the owner found them everywhere, and they looked generated. Clay is told by its soft unevenness.
H=H+0.42*noise(60)+0.16*noise(18)+0.018*noise(2.2)
# little nicks and crumbs
for i in range(60):
    x,y=rng.integers(0,N,2); r=rng.uniform(2,6)
    dx=(xx-x+N/2)%N-N/2; dy=(yy-y+N/2)%N-N/2
    H+= (rng.choice([-1,1]))*0.3*np.exp(-(dx*dx+dy*dy)/(2*r*r))
H=np.clip(H/4.4+0.5,0,1)  # a fixed scale, so the dents stay as shallow as they look here
Image.fromarray((H*65535).astype(np.uint16)).save(os.environ.get('CLAY_WORK','/tmp/kidtropy-clay')+'/skin.png')
