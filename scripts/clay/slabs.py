"""The clay surfaces src/clay.css is made of, and the scenery: public/clay/s-*.webp, world-*.webp.

    python slabs.py <folder with tile.webp, sky.webp and clay.webp>

Those three are the sheets of the clay landing page (Syntropex/Syntropex, public/preview/overhaul/kidtropy):
the thumbprint skin, the hills with the sun and clouds, and the modelled pieces. Without the last two the
scenery already in public/clay is left alone

A surface has no color of its own. It is light and shade kept as white and dark alpha, laid
over whatever color the CSS gives, with a second picture for its outline (a hand-cut edge is
never quite straight). So one small file makes every button in the app.
Needs numpy, scipy and pillow.
"""
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/clay")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)
SHADE = (52, 20, 22)  # a warm dark, so shaded clay stays rich and never goes gray
L = np.array([-0.42, -0.62, 0.66]); L /= np.linalg.norm(L)


def noise(h, w, s):
    a = gaussian_filter(rng.standard_normal((h, w)), s, mode="wrap")
    return a / a.std()


def save(rgba, name, q=80, aq=80, size=None):
    im = Image.fromarray(rgba.astype(np.uint8), "RGBA")
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(f"{OUT}/{name}.webp", quality=q, method=6, alpha_quality=aq)


def light(height, k=1.0, white=0.95, dark=0.75):
    """Height map (pixels) to an overlay: white where it catches the light, dark where it turns away."""
    gy, gx = np.gradient(height)
    n = np.dstack([-gx, -gy, np.ones_like(height)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    d = np.clip(n @ L, 0, 1); r = (0.3 + 0.7 * d) / (0.3 + 0.7 * L[2]) - 1
    half = L + np.array([0, 0, 1]); half /= np.linalg.norm(half)
    spec = np.clip(n @ half, 0, 1) ** 26 - half[2] ** 26
    r = r * k
    up = np.clip(r * white + np.clip(spec, 0, 1) * 0.28, 0, 0.8); dn = np.clip(-r * dark * 1.5, 0, 0.62)
    a = np.where(up > dn, up, dn)
    out = np.zeros(height.shape + (4,)); w = (up > dn)[..., None]
    out[..., :3] = np.where(w, 255, np.array(SHADE)); out[..., 3] = a * 255
    return out


def mask(inside, name, size):
    a = np.zeros(inside.shape + (4,)); a[..., 3] = np.clip(gaussian_filter(inside.astype(float), 1.1) * 255, 0, 255)
    save(a, name, 60, 90, size)


def loop(ang, k, amp):
    """A wavy offset round a shape, from a few slow waves, so the outline is smooth all the way round."""
    o = 0
    for n in range(2, 2 + k): o = o + np.sin(n * ang + rng.uniform(0, 6.28)) * rng.uniform(0.4, 1) / n ** 0.5
    return o * amp


def box(N, r, pad, wob):
    """Distance in from the edge of a hand-cut rounded square (negative outside)."""
    yy, xx = np.mgrid[0:N, 0:N].astype(float); c = (N - 1) / 2; half = c - pad
    qx, qy = np.abs(xx - c) - half + r, np.abs(yy - c) - half + r
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return -d + loop(np.arctan2(yy - c, xx - c), 9, wob)


def dome(d, R, p=2.2, soft=5):
    t = np.clip(d / R, 0, 1)
    return gaussian_filter(R * (1 - (1 - t) ** p) ** (1 / p), soft)


# Two slabs (nine-slice, a third at each side), so a row of tiles is not a row of copies.
for k in ("a", "b"):
    N = 576; d = box(N, 132, 12, 3.6)
    ov = light(dome(d, 112) * 0.6 + noise(N, N, 34) * 0.7); ov[d < -1] = 0
    save(ov, f"s-slab-{k}", 78, 84, (288, 288)); mask(d > 0, f"s-slab-{k}-m", (288, 288))

# A pressed hollow, for fields and boards that hold things.
N = 576; d = box(N, 112, 12, 3)
ov = light(-dome(d, 46, soft=4) * 0.5, 0.9); ov[d < -1] = 0
save(ov, "s-well", 78, 84, (288, 288)); mask(d > 0, "s-well-m", (288, 288))

# A ball pressed a little flat.
N = 480; yy, xx = np.mgrid[0:N, 0:N].astype(float); c = (N - 1) / 2
d = c - 12 - np.hypot(xx - c, yy - c) + loop(np.arctan2(yy - c, xx - c), 5, 2.6)
ov = light(dome(d, 215, 2.0, 4) * 0.6 + noise(N, N, 34) * 0.7); ov[d < -1] = 0
save(ov, "s-ball", 78, 84, (240, 240)); mask(d > 0, "s-ball-m", (240, 240))

# The top edge of a thick layer (repeats sideways).
H, W = 220, 1600; x = np.arange(W) / W * 2 * np.pi
edge = 46 + sum(np.sin(n * x + rng.uniform(0, 6.28)) * 13 / n ** 0.8 for n in (1, 2, 3, 5, 7, 11))
yy = np.mgrid[0:H, 0:W][0]; d = yy - edge
h = dome(d, 74, 2.0, 0) * 0.62; h = gaussian_filter(h, 4, mode=("nearest", "wrap"))
ov = light(h, 0.9); ov[d < -1] = 0; ov[..., 3] *= np.clip((H - yy) / 90, 0, 1)
save(ov, "s-lip", 74, 80, (800, 110)); mask(d > 0, "s-lip-m", (800, 110))

# Skin: the preview's fingerprints and dents, as light and shade.
t = np.asarray(Image.open(f"{SRC}/tile.webp").convert("L")).astype(float)
t = (t - np.median(t)) / 128
up, dn = np.clip(t * 1.5, 0, 0.5), np.clip(-t * 1.35, 0, 0.5)
o = np.zeros(t.shape + (4,)); o[..., :3] = np.where((up > dn)[..., None], 255, np.array(SHADE)); o[..., 3] = np.maximum(up, dn) * 255
o[..., 3][o[..., 3] < 5] = 0
o[..., 3] = gaussian_filter(o[..., 3], 0.7, mode="wrap"); save(o, "s-skin", 30, 82, (460, 460))

# Scenery, cut from the landing page's sheets.
if not all(os.path.exists(f"{SRC}/{f}.webp") for f in ("sky", "clay")): sys.exit("surfaces written; no sheets for the scenery")
sky = Image.open(f"{SRC}/sky.webp").convert("RGBA"); clay = Image.open(f"{SRC}/clay.webp").convert("RGBA")
def cut(im, box, name, k=1.0, q=74):
    a = im.crop(box); a = a.crop(a.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS).save(f"{OUT}/{name}.webp", quality=q, method=6, alpha_quality=80)
cut(sky, (0, 0, 1800, 358), "world-hills", 0.8, 68)
cut(sky, (0, 360, 353, 518), "world-cloud"); cut(sky, (355, 360, 603, 481), "world-cloud2"); cut(sky, (605, 360, 889, 647), "world-sun", 0.7)

# The dinosaur, looking over the hill: neck, head and two eyes.
o = Image.new("RGBA", (420, 520))
o.alpha_composite(clay.crop((0, 0, 157, 504)).resize((157, 504)), (170, 120)); o.alpha_composite(clay.crop((0, 506, 320, 723)), (18, 20))
def eye(x, y, k, px=0, py=0):
    w = clay.crop((1351, 1191, 1427, 1268)).resize((k, k), Image.LANCZOS); o.alpha_composite(w, (x, y))
    p = clay.crop((678, 1277, 726, 1325)).resize((round(k * .62),) * 2, Image.LANCZOS); o.alpha_composite(p, (x + round(k * .19) + px, y + round(k * .19) + py))
eye(122, 10, 54, -4, 3); eye(178, 8, 54, -4, 3)
o.crop((0, 0, 420, 430)).save(f"{OUT}/world-dino.webp", quality=76, method=6, alpha_quality=80)

print({f: round(os.path.getsize(f"{OUT}/{f}") / 1024, 1) for f in sorted(os.listdir(OUT)) if f.startswith(("s-", "world-"))})
