"""Split Fern reference into animatable layers and rewrite the theme character."""
import os, re, io, json, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\mifta\.gemini\antigravity\brain\d6bcdce0-ac6c-46eb-abc5-63670aeb5e0f\.user_uploaded\media_1797140153026_f244af16.png'
H_OUT = 560
CUT = 0.235  # neck line (fraction of height)

# ---- 1. cutout (flood fill grey background) ----
im = Image.open(SRC).convert('RGB')
w, h = im.size
mark = im.copy()
for pt in [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (w // 2, 2)]:
    ImageDraw.floodfill(mark, pt, (255, 0, 255), thresh=38)
a = np.array(mark)
bg = (a[:, :, 0] == 255) & (a[:, :, 1] == 0) & (a[:, :, 2] == 255)
alpha = Image.fromarray(np.where(bg, 0, 255).astype('uint8'))
alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1))
full = im.convert('RGBA')
full.putalpha(alpha)
full = full.crop(full.getbbox())
full = full.resize((int(full.width * H_OUT / full.height), H_OUT), Image.LANCZOS)
W, H = full.size
arr = np.array(full).astype(np.int16)
R, G, B, A = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
yy, xx = np.mgrid[0:H, 0:W]

# ---- 2. hair mask (saturated purple) ----
hair = (np.minimum(R, B) - G > 4) & (B - G < 120) & (R + G + B < 560) & (A > 40)
hair_img = Image.fromarray((hair * 255).astype('uint8')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(5))
hair = np.array(hair_img) > 0
cut = int(H * CUT)
lower_hair = hair & (yy > cut - 8)

# ---- 3. body layer: below the neck, hair removed (inpainted) ----
body_rgb = np.array(full.convert('RGB'))
try:
    import cv2
    mask = (lower_hair & (A > 40)).astype('uint8') * 255
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    body_rgb = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(body_rgb, cv2.COLOR_RGB2BGR), mask, 3, cv2.INPAINT_NS), cv2.COLOR_BGR2RGB)
    print('cv2 inpaint ok')
except Exception as e:
    print('no cv2, fallback fill', e)
    body_rgb[lower_hair] = (58, 52, 54)
body_alpha = np.array(full)[..., 3].copy()
body_alpha[lower_hair & (xx < 0)] = 0
# hair that hangs outside the silhouette (over background) simply disappears from the base
outside = lower_hair & (np.array(full)[..., 3] > 0)
body = np.dstack([body_rgb, body_alpha]).astype('uint8')
body_im = Image.fromarray(body, 'RGBA')
body_im.alpha_composite(Image.new('RGBA', body_im.size, (0, 0, 0, 0)))
bm = Image.fromarray(((yy > cut).astype('uint8')) * 255)
bm = bm.filter(ImageFilter.GaussianBlur(1))
ba = np.minimum(np.array(body_im)[..., 3], np.array(bm)).astype('uint8')
body_im.putalpha(Image.fromarray(ba))

# ---- 4. hair layers: left / right of centre ----
fa = np.array(full)
def hair_layer(side):
    m = lower_hair.copy()
    m &= (xx < W * 0.5) if side == 'L' else (xx >= W * 0.5)
    la = np.where(m, fa[..., 3], 0).astype('uint8')
    layer = fa.copy()
    layer[..., 3] = la
    return Image.fromarray(layer, 'RGBA')
hairL, hairR = hair_layer('L'), hair_layer('R')

# ---- 5. head layer ----
hm = (yy <= cut + 6).astype('uint8') * 255
hm = np.array(Image.fromarray(hm).filter(ImageFilter.GaussianBlur(1)))
ha = np.minimum(fa[..., 3], hm).astype('uint8')
head = fa.copy().astype('uint8')
head[..., 3] = ha
head_im = Image.fromarray(head, 'RGBA')

# ---- 6. eyes (for blinking) ----
eyes = (B > 150) & (B > G + 55) & (R > 90) & (yy > H * 0.12) & (yy < H * 0.24) & (xx > W * 0.25) & (xx < W * 0.75)
ys, xs = np.nonzero(eyes)
eye_pts = []
if len(xs) > 10:
    mid = np.median(xs)
    for sel in (xs < mid, xs >= mid):
        if sel.sum() > 3:
            eye_pts.append((float(xs[sel].mean()) / W, float(ys[sel].mean()) / H))
# skin colour for eyelids: sample cheek between eyes
skin = tuple(int(v) for v in fa[int(H * 0.215), int(W * 0.5), :3])
print('eyes', eye_pts, 'skin', skin)

def b64(img):
    a_ = np.array(img); a_[a_[..., 3] == 0] = 0; img = Image.fromarray(a_, 'RGBA')
    bio = io.BytesIO()
    img.save(bio, 'PNG', optimize=True)
    return base64.b64encode(bio.getvalue()).decode()

layers = {'body': b64(body_im), 'hairL': b64(hairL), 'hairR': b64(hairR), 'head': b64(head_im)}
meta = {'cut': CUT, 'eyes': eye_pts, 'skin': '#%02x%02x%02x' % skin, 'aspect': W / H}
print({k: len(v) for k, v in layers.items()}, meta)

# previews
prev = Image.new('RGBA', (W * 5, H), (40, 30, 70, 255))
for i, l in enumerate([full, body_im, hairL, hairR, head_im]):
    prev.alpha_composite(l, (i * W, 0))
prev.save(os.path.join(HERE, 'layers_preview.png'))

# ---- 7. rewrite theme ----
p = os.path.join(HERE, 'cosmicTheme.js')
t = open(p, encoding='utf-8').read()
const = 'const FERN_LAYERS = ' + json.dumps(layers) + ';\nconst FERN_META = ' + json.dumps(meta) + ';\n'
t = re.sub(r'const FERN_B64 = "[^"]*";\n', lambda m: const, t, count=1)
t = re.sub(r'const FERN_LAYERS = .*?;\nconst FERN_META = .*?;\n', lambda m: const, t, count=1, flags=re.S)

fn = '''function createAnimeCharacter() {
        const wrap = doc.createElement("div");
        wrap.id = "agy-anime-char";
        const img = (cls, k) => '<img class="' + cls + '" src="data:image/png;base64,' + FERN_LAYERS[k] + '"/>';
        const lids = FERN_META.eyes.map((e) =>
            '<i class="fern-lid" style="left:' + (e[0] * 100).toFixed(2) + '%;top:' + (e[1] * 100).toFixed(2) + '%;background:' + FERN_META.skin + '"></i>').join("");
        const petals = [0, 1, 2].map((i) => '<b class="fern-leaf l' + i + '"></b>').join("");
        wrap.innerHTML =
            img("fern-body", "body") + img("fern-hair fern-hair-l", "hairL") + img("fern-hair fern-hair-r", "hairR") +
            '<div class="fern-head">' + img("fern-head-img", "head") + lids + '</div>' + petals;
        wrap.style.aspectRatio = String(FERN_META.aspect);
        wrap.style.setProperty("--cut", (FERN_META.cut * 100).toFixed(1) + "%");
        return wrap;
    }'''
t = re.sub(r'function createAnimeCharacter\(\) \{.*?return wrap;\n    \}', lambda m: fn, t, count=1, flags=re.S)

css = '''#agy-anime-char {
    position: fixed;
    left: 6px;
    bottom: 40px;
    height: 250px;
    width: auto;
    pointer-events: none;
    z-index: 9990;
    filter: drop-shadow(0 0 10px var(--agy-glow-1));
    animation: agyCharFloat 5.5s ease-in-out infinite;
}
#agy-anime-char img { position: absolute; inset: 0; width: 100%; height: 100%; }
#agy-anime-char .fern-body { transform-origin: 50% 100%; animation: agyBreath 4s ease-in-out infinite; }
#agy-anime-char .fern-hair { transform-origin: 50% var(--cut); }
#agy-anime-char .fern-hair-l { animation: agyHairL 4.6s ease-in-out infinite; }
#agy-anime-char .fern-hair-r { animation: agyHairR 5.3s ease-in-out infinite; }
#agy-anime-char .fern-head { position: absolute; inset: 0; transform-origin: 50% var(--cut); animation: agyHeadTilt 6.5s ease-in-out infinite; }
#agy-anime-char .fern-lid {
    position: absolute; width: 11%; height: 5.2%; margin: -2.6% 0 0 -5.5%;
    border-radius: 50%; transform: scaleY(0); transform-origin: 50% 0;
    animation: agyBlink 5s infinite;
}
#agy-anime-char .fern-leaf {
    position: absolute; left: 10%; top: 40%; width: 9px; height: 5px; border-radius: 80% 0 80% 0;
    background: #86efac; opacity: 0; box-shadow: 0 0 6px #86efac;
    animation: agyLeaf 6s linear infinite;
}
#agy-anime-char .fern-leaf.l1 { top: 55%; animation-delay: 2s; animation-duration: 7s; }
#agy-anime-char .fern-leaf.l2 { top: 30%; animation-delay: 4s; animation-duration: 5.4s; }
@keyframes agyBreath { 0%,100% { transform: scaleY(1); } 50% { transform: scaleY(1.008); } }
@keyframes agyHeadTilt { 0%,100% { transform: rotate(0deg) translateY(0); } 40% { transform: rotate(1.3deg) translateY(-0.6px); } 75% { transform: rotate(-0.9deg) translateY(0.4px); } }
@keyframes agyHairL { 0%,100% { transform: skewX(0deg) rotate(0deg); } 30% { transform: skewX(-2.4deg) rotate(0.7deg); } 65% { transform: skewX(1.3deg) rotate(-0.5deg); } }
@keyframes agyHairR { 0%,100% { transform: skewX(0deg) rotate(0deg); } 35% { transform: skewX(-3deg) rotate(0.9deg); } 70% { transform: skewX(1.6deg) rotate(-0.6deg); } }
@keyframes agyBlink { 0%,92%,100% { transform: scaleY(0); } 94%,96% { transform: scaleY(1); } }
@keyframes agyLeaf { 0% { opacity: 0; transform: translate(-6px, 0) rotate(0deg); } 15% { opacity: .9; } 100% { opacity: 0; transform: translate(150px, -30px) rotate(300deg); } }
'''
t = re.sub(r'#agy-anime-char \{.*?@keyframes agyHairWind \{.*?\n\}\n', lambda m: css, t, count=1, flags=re.S)
open(p, 'w', encoding='utf-8').write(t)
print('theme rewritten', 'FERN_LAYERS' in t, 'agyHairL' in t, 'agyHairWind' in t)


