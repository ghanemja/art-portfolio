"""Reels cut from the captured 3D footage (run capture.mjs first).
   python3 reels/tools/footage_reels.py <frames dir> [museum|glowup]"""
import glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from reelkit import *

FR = sys.argv[1]
OUT = os.path.join(ROOT, 'reels')
WORKS, _ = load_works()


def clip(name):
    d = sorted(glob.glob(os.path.join(FR, name + '*')))
    if not d: raise SystemExit('no footage ' + name)
    return sorted(glob.glob(os.path.join(d[0], '*.jpg')))


def fr(path):
    return Image.open(path).convert('RGBA')


def inside_clips():
    return sorted(glob.glob(os.path.join(FR, 'inside-*')), key=lambda p: int(os.path.basename(p).split('-')[1]))


def work_of(d):
    return WORKS[int(d.rsplit('-w', 1)[1])]


def museum():
    """POV: you build your paintings their own museum, in the sky (the walk-through)."""
    w = Writer(os.path.join(OUT, '01-floating-museum.mp4'))
    out = clip('outside')
    hook = label('POV: you build your paintings their own museum', 84, tilt=-1.5)
    hook2 = label('...floating in the sky', 84, tilt=1.5)
    # the swoop in (skip the first half-second while the camera settles)
    seq = out[15:15 + 165]
    for f, p in enumerate(seq):
        t = f / FPS; c = fr(p)
        place(c, hook, W / 2, 330, pop(t, 0.1))
        if t > 2.4: place(c, hook2, W / 2, 1400, pop(t, 2.4))
        w.add(c)
    # a slow orbit, then 'step inside'
    step = label('step inside', 80, tilt=-2)
    for f, p in enumerate(out[-60:]):
        c = fr(p); place(c, step, W / 2, 1400, pop(f / FPS, 0.1)); w.add(c)
    # walking up to paintings: the middle of each glide, the painting's title as it arrives
    for d in inside_clips()[:4]:
        frames = sorted(glob.glob(d + '/*.jpg'))[18:18 + 66]
        ttl = label(work_of(d)['title'], 64, bg=None, fg=CREAM)
        for f, p in enumerate(frames):
            c = fr(p)
            if f > 30: place(c, ttl, W / 2, 1420, alpha=min(1, (f - 30) / 10))
            w.add(c)
    # up close, in its frame
    vs = sorted(glob.glob(os.path.join(FR, 'viewer-*')))
    close = label('every one, up close', 76, tilt=-1.5)
    for d in vs[:2]:
        for f, p in enumerate(sorted(glob.glob(d + '/*.jpg'))[6:6 + 54]):
            c = fr(p)
            if d == vs[0]: place(c, close, W / 2, 330, pop(f / FPS, 0.05))
            w.add(c)
    # end card over the orbit, held
    end1 = label('come walk through it', 92, tilt=-1.5)
    end2 = label('link in bio', 70)
    last = out[-60:]
    for f in range(int(2.6 * FPS)):
        t = f / FPS
        c = fr(last[min(f, len(last) - 1)])
        c = Image.blend(c, Image.new('RGBA', (W, H), (20, 16, 24, 255)), 0.35 * ease(t / 0.4))
        place(c, end1, W / 2, 820, pop(t, 0.1)); place(c, end2, W / 2, 1000, pop(t, 0.5))
        w.add(c)
    w.close()


def glowup():
    """The glow-up: canvases propped on a white wall → hung in their own floating museum."""
    w = Writer(os.path.join(OUT, '02-glow-up.mp4'))
    before = ['art_IMG_5557', 'art_IMG_9554', 'art_IMG_8538', 'art_IMG_9607', 'art_IMG_9615', 'art_IMG_9613', 'art_IMG_9606', 'art_IMG_8664']
    b1 = label('my paintings, before:', 90, tilt=-2)
    b2 = label('a white wall and my phone camera', 62)
    BEAT = 12
    for i, file in enumerate(before):
        im = original(file)
        for k in range(BEAT):
            t = (i * BEAT + k) / FPS
            # the whole phone photo, wall and all, over a blurred copy of itself
            c = Image.new('RGBA', (W, H)); c.paste(cover(im, W // 8, H // 8).filter(ImageFilter.GaussianBlur(4)).resize((W, H)), (0, 0))
            s = min(W / im.width, 1180 / im.height) * (1.0 + 0.04 * k / BEAT)
            c.paste(im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR), (round((W - im.width * s) / 2), round(900 - im.height * s / 2)))
            c = Image.blend(c, Image.new('RGBA', (W, H), (128, 128, 128, 255)), 0.12)   # flat, a touch washed out
            place(c, b1, W / 2, 330, pop(t, 0.05))
            if t > 0.8: place(c, b2, W / 2, 1400, pop(t, 0.8))
            w.add(c)
    # the drop: a white flash into the island
    after = label('after:', 120, tilt=-3)
    out = clip('outside')
    seq = out[60:60 + 120]
    for f, p in enumerate(seq):
        t = f / FPS; c = fr(p)
        if f < 8: c = Image.blend(Image.new('RGBA', (W, H), (255, 252, 244, 255)), c, f / 8)
        place(c, after, W / 2, 330, pop(t, 0.05))
        w.add(c)
    cap = label('hung in their own museum, floating over autumn mountains', 66)
    for d in inside_clips()[:3]:
        for f, p in enumerate(sorted(glob.glob(d + '/*.jpg'))[24:24 + 48]):
            c = fr(p); place(c, cap, W / 2, 1400); w.add(c)
    vs = sorted(glob.glob(os.path.join(FR, 'viewer-*')))
    for f, p in enumerate(sorted(glob.glob(vs[0] + '/*.jpg'))[6:66]):
        c = fr(p)
        if f > 20: place(c, label('link in bio to walk through', 66), W / 2, 1400, pop(f / FPS, 0.7))
        w.add(c)
    w.close()


if __name__ == '__main__':
    for name in sys.argv[2:] or ['museum', 'glowup']: globals()[name]()
