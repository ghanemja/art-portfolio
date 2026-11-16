"""Reels made from the painting photos alone (no 3D capture needed).
   python3 reels/tools/stills_reels.py [photodump|pickworld|november]"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from reelkit import *

OUT = os.path.join(ROOT, 'reels')
WORKS, COLS = load_works()
BY = {w['file']: w for w in WORKS}


def photodump():
    """'Every painting I've made' — one painting per beat (0.3s ≈ 100 BPM eighths), a counter, and a museum pay-off."""
    w = Writer(os.path.join(OUT, '03-every-painting.mp4'))
    order = [x['file'] for x in WORKS]
    random.Random(4).shuffle(order)
    # open on the strongest crowd-pleasers
    first = ['art_IMG_0658', 'art_banana_treats_astronaut', 'art_IMG_5264']
    order = first + [f for f in order if f not in first]
    hook = label("I painted 51 little worlds...", 92, tilt=-2)
    BEAT = 9   # frames per painting
    HOOK = 54  # first painting holds under the hook
    total = HOOK + BEAT * (len(order) - 1)
    for f in range(total):
        i = 0 if f < HOOK else 1 + (f - HOOK) // BEAT
        k = f if f < HOOK else (f - HOOK) % BEAT
        file = order[i]
        c = backdrop(file).convert('RGBA')
        z = 1.07 - 0.07 * ease_out(k / (HOOK if i == 0 else BEAT))      # punch-in on each cut
        place(c, framed(file, 900, 860), W / 2, 900, z)
        cnt = label(f'{i + 1} / {len(order)}', 56, bg=None, fg=CREAM)
        place(c, cnt, W / 2, 1420)
        if f < HOOK + 30:
            a = 1.0 if f < HOOK else 1 - (f - HOOK) / 30
            place(c, hook, W / 2, 330, pop(f / FPS, 0.1), alpha=a)
        w.add(c)
    # pay-off: the museum it all hangs in
    end1 = label('...and hung them all in a museum that floats', 84, tilt=1.5)
    end2 = label('walk through it: link in bio', 62)
    tiles = order[:12]
    for f in range(int(3.2 * FPS)):
        t = f / FPS
        c = backdrop('art_IMG_7208', 0.45).convert('RGBA')
        for j, file in enumerate(tiles):          # a salon hang of small frames
            col, row = j % 3, j // 3
            cx, cy = 210 + col * 330, 600 + row * 250
            s = 0.27 * pop(t, 0.03 * j, 0.3)
            if s > 0: place(c, framed(file, 700, 600), cx, cy, s, rot=(j % 5 - 2) * 1.5)
        place(c, end1, W / 2, 330, pop(t, 0.5))
        if t > 1.3: place(c, end2, W / 2, 1450, pop(t, 1.3))
        w.add(c)
    w.close()


def pickworld():
    """'Pick a world to live in' — six collections, number them, ask for a comment."""
    w = Writer(os.path.join(OUT, '04-pick-your-world.mp4'))
    names = {'Zina In Space collection': 'Zina in Space', 'Right before the sun sets Collection': 'Right Before the Sun Sets'}
    hook = label('Pick a world to live in', 104, tilt=-2)
    sub = label('comment its number', 64)
    for f in range(int(2.0 * FPS)):
        t = f / FPS
        c = blank((30, 24, 36))
        for j, col in enumerate(COLS):            # all six peeking, in a ring
            a = j / 6 * math.tau + t * 0.4
            place(c, framed(col['files'][0], 600, 600), W / 2 + 330 * math.cos(a), 900 + 420 * math.sin(a), 0.38 * pop(t, 0.05 * j))
        place(c, hook, W / 2, 330, pop(t, 0.15))
        if t > 0.7: place(c, sub, W / 2, 1450, pop(t, 0.7))
        w.add(c)
    SEG = 3.0
    for n, col in enumerate(COLS):
        name = names.get(col['name'], col['name'].replace(' Collection', '').replace(' collection', ''))
        files = col['files'][:3]
        num = label(str(n + 1), 170, bg=None, fg=CREAM)
        ttl = label(name, 82, tilt=-1.5)
        blurb = label(col['blurb'], 46, kind='hand', maxw=860)
        for f in range(int(SEG * FPS)):
            t = f / FPS
            c = backdrop(files[0], 0.5).convert('RGBA')
            # three paintings fan in from the side, the main one in front
            spots = [(W / 2 - 250, 640, -8, 0.48), (W / 2 + 250, 690, 7, 0.48), (W / 2, 960, 0, 0.66)]
            for j, file in enumerate(files[:len(spots)] if len(files) >= 3 else files):
                x, y, r, s = spots[j] if len(files) >= 3 else [(W / 2 - 170, 860, -5, 0.6), (W / 2 + 170, 900, 5, 0.6)][j]
                k = ease_out((t - 0.08 * j) / 0.45)
                place(c, framed(file), x + (1 - k) * 900, y, s * (1 + 0.03 * t / SEG), rot=r * k)
            place(c, num, 150, 330, pop(t, 0.0))
            place(c, ttl, W / 2 + 60, 330, pop(t, 0.12))
            if t > 0.5: place(c, blurb, W / 2, 1400, alpha=min(1, (t - 0.5) / 0.3))
            w.add(c)
    q = label('Which world are you moving into?', 92, tilt=-1.5)
    q2 = label('1 · 2 · 3 · 4 · 5 · 6 — tell me below', 62)
    for f in range(int(2.6 * FPS)):
        t = f / FPS
        c = blank((30, 24, 36))
        for j, col in enumerate(COLS):
            x, y = 220 + (j % 3) * 320, 760 + (j // 3) * 380
            place(c, framed(col['files'][0], 600, 600), x, y, 0.42 * pop(t, 0.06 * j))
            place(c, label(str(j + 1), 64, bg=None, fg=CREAM), x, y + 170, pop(t, 0.06 * j + 0.1))
        place(c, q, W / 2, 330, pop(t, 0.2))
        if t > 0.8: place(c, q2, W / 2, 1450, pop(t, 0.8))
        w.add(c)
    w.close()


def november():
    """a slow, rainy-evening mood piece: big zooms, rain on the glass, a few falling leaves (pairs with 'November Rain')."""
    w = Writer(os.path.join(OUT, '05-november-mood.mp4'))
    files = ['art_IMG_7162', 'art_IMG_5262', 'art_IMG_7152', 'art_IMG_9603', 'art_IMG_7135', 'art_IMG_5271']
    rain, leaves = Rain(), Leaves(14)
    hook = label('paintings for a rainy November evening', 86, tilt=-1.5)
    SEG, XF = 3.0, 0.6
    total = int((SEG * len(files) - XF * (len(files) - 1)) * FPS)

    def scene(file, k):
        im = painting(file)
        c = Image.new('RGBA', (W, H))
        c.paste(backdrop(file, 0.55), (0, 0))
        # the painting fills the width, drifting in slowly
        s = W / im.width * (1.0 + 0.08 * k)
        pw, ph = round(im.width * s), round(im.height * s)
        pic = im.resize((pw, ph), Image.BILINEAR).convert('RGBA')
        c.alpha_composite(pic, (round((W - pw) / 2 - 30 * (k - 0.5)), round(880 - ph / 2)))
        return c

    for f in range(total):
        t = f / FPS
        step = SEG - XF
        i = min(len(files) - 1, int(t // step))
        k = (t - i * step) / SEG
        c = scene(files[i], k)
        if i + 1 < len(files) and t - i * step > step:     # cross-fade into the next
            a = (t - i * step - step) / XF
            c = Image.blend(c, scene(files[i + 1], a * XF / SEG), ease(a))
        # a cool, dim evening grade
        c = Image.blend(c, Image.new('RGBA', (W, H), (40, 46, 72, 255)), 0.18)
        rain.draw(c, t); leaves.draw(c, t, 0.85)
        if t < 3.2: place(c, hook, W / 2, 330, pop(t, 0.2), alpha=min(1, (3.2 - t) / 0.4))
        ttl = label(BY[files[i]]['title'], 54, bg=None, fg=CREAM)
        if t > 3.2: place(c, ttl, W / 2, 1420, alpha=min(1, (t - i * step) / 0.4))
        w.add(c)
    w.close()


if __name__ == '__main__':
    which = sys.argv[1:] or ['photodump', 'pickworld', 'november']
    for name in which: globals()[name]()
