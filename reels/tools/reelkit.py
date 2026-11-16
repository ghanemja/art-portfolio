"""Small compositing kit for 1080x1920 reels: frames are drawn with Pillow and piped to ffmpeg."""
import math, os, random, subprocess, re
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FONTS = os.environ.get('REEL_FONTS', os.path.join(os.path.dirname(__file__), 'fonts'))
INK = (43, 34, 51)
CREAM = (250, 241, 222)
# Instagram covers the bottom ~20% (caption, audio) and a strip on the right (buttons): keep words inside this
SAFE_TOP, SAFE_BOTTOM, SAFE_RIGHT = 230, 1480, 940


def ease(k):  # smoothstep
    k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)


def ease_out(k):
    k = max(0.0, min(1.0, k)); return 1 - (1 - k) ** 3


@lru_cache(None)
def font(size, kind='caveat'):
    f = {'caveat': 'caveat-latin-700-normal.ttf', 'caveat6': 'caveat-latin-600-normal.ttf', 'hand': 'patrick-hand-latin-400-normal.ttf'}[kind]
    return ImageFont.truetype(os.path.join(FONTS, f), size)


def load_works():
    src = open(os.path.join(ROOT, 'js', 'collection.js'), encoding='utf-8').read()
    works = [dict(file=m[0], title=m[1]) for m in re.findall(r"file: '([^']+)', title: '((?:[^'\\]|\\.)*)'", src)]
    for w in works: w['title'] = w['title'].replace("\\'", "'")
    cols = []
    for m in re.finditer(r"name: (['\"])(.+?)\1, blurb: (['\"])(.*?)\3,\s*files: \[([^\]]*)\]", src):
        cols.append(dict(name=m[2], blurb=m[4], files=re.findall(r"'([^']+)'", m[5])))
    return works, cols


@lru_cache(None)
def painting(file):
    return Image.open(os.path.join(ROOT, 'artworks', file + '.jpg')).convert('RGB')


@lru_cache(None)
def original(file):
    p = os.path.join(ROOT, 'artworks', 'originals', file + '.jpg')
    return ImageOps.exif_transpose(Image.open(p)).convert('RGB') if os.path.exists(p) else None


def cover(im, w, h, zoom=1.0, cx=0.5, cy=0.5):
    """crop-to-fill im into w×h (zoom > 1 crops tighter around cx, cy)"""
    s = max(w / im.width, h / im.height) * zoom
    nw, nh = im.width * s, im.height * s
    x0 = min(max(cx * nw - w / 2, 0), nw - w); y0 = min(max(cy * nh - h / 2, 0), nh - h)
    return im.resize((round(nw), round(nh)), Image.BILINEAR).crop((round(x0), round(y0), round(x0) + w, round(y0) + h))


@lru_cache(64)
def backdrop(file, dim=0.62):
    """the painting itself, blown up, blurred and dimmed: a bed for the frame to sit on"""
    b = cover(painting(file), W // 4, H // 4).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR)
    return Image.blend(Image.new('RGB', (W, H), (20, 16, 24)), b, dim)


@lru_cache(64)
def framed(file, maxw=900, maxh=1100, border=22):
    """the painting in a thin cream mat with a soft shadow, as RGBA"""
    im = painting(file)
    s = min(maxw / im.width, maxh / im.height)
    pw, ph = round(im.width * s), round(im.height * s)
    pad = 60
    out = Image.new('RGBA', (pw + 2 * border + 2 * pad, ph + 2 * border + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0)
    ImageDraw.Draw(sh).rectangle((pad + 14, pad + 26, pad + pw + 2 * border + 14, pad + ph + 2 * border + 26), fill=150)
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(22)))
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 255)); shadow.putalpha(out.getchannel('A'))
    out = shadow
    d = ImageDraw.Draw(out)
    d.rectangle((pad, pad, pad + pw + 2 * border - 1, pad + ph + 2 * border - 1), fill=CREAM + (255,), outline=INK + (255,), width=3)
    out.paste(im.resize((pw, ph), Image.LANCZOS), (pad + border, pad + border))
    return out


def place(canvas, sprite, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale != 1.0:
        sprite = sprite.resize((max(1, round(sprite.width * scale)), max(1, round(sprite.height * scale))), Image.BILINEAR)
    if rot:
        sprite = sprite.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 1.0:
        sprite = sprite.copy(); sprite.putalpha(sprite.getchannel('A').point(lambda v: int(v * alpha)))
    canvas.alpha_composite(sprite, (round(cx - sprite.width / 2), round(cy - sprite.height / 2)))


def wrap(text, f, maxw):
    lines = []
    for para in text.split('\n'):
        cur = ''
        for word in para.split(' '):
            t = (cur + ' ' + word).strip()
            if f.getlength(t) <= maxw or not cur: cur = t
            else: lines.append(cur); cur = word
        lines.append(cur)
    return lines


@lru_cache(256)
def label(text, size=78, kind='caveat', maxw=860, bg=CREAM, fg=INK, padx=34, pady=18, tilt=0.0):
    """words on a cream paper slip with an ink outline (the brochure's look)"""
    f = font(size, kind)
    lines = wrap(text, f, maxw - 2 * padx)
    lh = round(size * 1.08)
    tw = max(f.getlength(l) for l in lines)
    w, h = round(tw + 2 * padx), lh * len(lines) + 2 * pady + round(size * 0.12)
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg is not None:
        d.rounded_rectangle((12 + 6, 12 + 8, 12 + w + 6, 12 + h + 8), 18, fill=(0, 0, 0, 90))
        d.rounded_rectangle((12, 12, 12 + w, 12 + h), 18, fill=bg + (255,), outline=fg + (255,), width=4)
    for i, l in enumerate(lines):
        x = 12 + (w - f.getlength(l)) / 2
        y = 12 + pady + i * lh
        if bg is None:
            d.text((x, y), l, font=f, fill=fg, stroke_width=max(3, size // 14), stroke_fill=INK)
        else:
            d.text((x, y), l, font=f, fill=fg)
    return im.rotate(tilt, Image.BICUBIC, expand=True) if tilt else im


def pop(t, t0, dur=0.28):
    """a little overshoot scale for things popping on screen"""
    k = (t - t0) / dur
    if k <= 0: return 0.0
    if k >= 1: return 1.0
    return 1 + 0.12 * math.sin(k * math.pi) - (1 - ease_out(k)) * 0.9 * (1 - k)


class Leaves:
    """falling autumn leaves (the island's), drawn as little rotated diamonds with a vein"""
    COLS = [(196, 74, 38), (222, 120, 40), (238, 170, 60), (168, 52, 40), (205, 140, 70)]

    def __init__(self, n=26, seed=3):
        r = random.Random(seed)
        self.l = [dict(x=r.uniform(0, W), y=r.uniform(-H, H), s=r.uniform(18, 40), vy=r.uniform(90, 190), sw=r.uniform(30, 90),
                       ph=r.uniform(0, 6.28), sp=r.uniform(0.6, 1.6), c=r.choice(self.COLS)) for _ in range(n)]

    def draw(self, canvas, t, alpha=1.0):
        d = ImageDraw.Draw(canvas)
        for p in self.l:
            y = (p['y'] + p['vy'] * t) % (H + 200) - 100
            x = p['x'] + math.sin(t * p['sp'] + p['ph']) * p['sw']
            a = t * p['sp'] * 2 + p['ph']; s = p['s']
            ca, sa = math.cos(a), math.sin(a)
            pts = [(0, -s), (s * 0.45, 0), (0, s), (-s * 0.45, 0)]
            poly = [(x + px * ca - py * sa, y + px * sa + py * ca * (0.6 + 0.4 * math.sin(a * 1.7))) for px, py in pts]
            d.polygon(poly, fill=p['c'] + (int(230 * alpha),), outline=(80, 40, 30, int(200 * alpha)))


class Rain:
    def __init__(self, n=140, seed=7):
        r = random.Random(seed)
        self.d = [(r.uniform(0, W + 300), r.uniform(0, H), r.uniform(40, 90), r.uniform(1300, 2100)) for _ in range(n)]

    def draw(self, canvas, t, alpha=1.0):
        d = ImageDraw.Draw(canvas)
        for x, y, ln, v in self.d:
            yy = (y + v * t) % (H + 100) - 50; xx = (x - yy * 0.22) % (W + 300) - 150
            d.line((xx, yy, xx - ln * 0.22, yy + ln), fill=(220, 225, 240, int(110 * alpha)), width=2)


class Writer:
    """pipes RGB frames to ffmpeg (H.264, yuv420p, faststart, silent AAC track so Instagram takes it as a video with sound)"""

    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                                   '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
        self.n = 0; self.path = path

    def add(self, im):
        self.p.stdin.write(im.convert('RGB').tobytes()); self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()
        print(f'{self.path}: {self.n} frames, {self.n / FPS:.1f}s')


def blank(color=(20, 16, 24)):
    return Image.new('RGBA', (W, H), color + (255,))
