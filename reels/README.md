# Reels

Five vertical reels (1080×1920, 30 fps, H.264) that show off the portfolio. They're built from the paintings and from footage of the 3D museum itself.

**None of them has music.** Each file has a silent audio track. Add a trending sound in Instagram's editor when you post (Add audio → search for the song), because licensed tracks can only be added there. The sounds below were trending in mid-November 2026. Check the ↗ arrow beside a sound in the app before posting, because trends change from week to week.

| # | File | Length | Format it rides | Sound to add |
|---|------|--------|-----------------|--------------|
| 1 | `01-floating-museum.mp4` | ~22s | "POV:" hook + walk-through | JADE "Angel Of My Dreams" (dreamy, lots of creators and makers use it right now) |
| 2 | `02-glow-up.mp4` | ~14s | Before → after glow-up | "Nicole Kidman" by ADÉLA (a rising glow-up sound). Line the cut to "after" up with the drop |
| 3 | `03-every-painting.mp4` | 20s | Photo dump: one painting per beat, with a counter | Tate McRae "Housewife", or any upbeat trending sound. Cuts land every 0.3s |
| 4 | `04-pick-your-world.mp4` | ~23s | "Pick one / comment a number" | Any soft trending sound. The comments drive reach here |
| 5 | `05-november-mood.mp4` | ~16s | Seasonal mood piece (rain + falling leaves) | Guns N' Roses "November Rain", this month's own sound |

## Captions to paste

**1 · Floating museum**
> POV: your paintings get their own museum… floating over autumn mountains 🍂 I built this so you can walk through every piece. Link in bio to explore it yourself.
> #artistsoninstagram #acrylicpainting #originalart #3dart #digitalgallery #artportfolio #paintingoftheday

**2 · Glow-up**
> From a white wall and a phone camera to their own floating museum ✨ Link in bio to walk through it.
> #glowup #artglowup #artistsoninstagram #paintersofinstagram #artportfolio #originalart

**3 · Every painting**
> 51 little worlds, one museum 🎨 Which one would you hang at home?
> #photodump #artistsoninstagram #paintingoftheday #acrylicart #landscapepainting #originalart

**4 · Pick your world**
> Pick a world to live in, and comment its number 👇 1 Serene · 2 Zina in Space · 3 Tranquility · 4 Serendipity · 5 Enlivened · 6 Right Before the Sun Sets
> #pickone #artistsoninstagram #paintingcollection #originalart #artcommunity

**5 · November mood**
> Paintings for a rainy November evening 🌧️🍂
> #novembermood #autumnaesthetic #cozyart #landscapepainting #artistsoninstagram

## Remake them

```bash
pip install pillow numpy
python3 reels/tools/stills_reels.py                 # reels 3–5 (from the photos)
python3 -m http.server 8123 &                       # reels 1–2 need footage of the live site:
node reels/tools/capture.mjs /tmp/frames            #   renders it frame by frame on a virtual clock (slow: ~40 min on CPU)
python3 reels/tools/footage_reels.py /tmp/frames    # then cuts the reels
```

`capture.mjs` takes `STOPS` (painting numbers to walk to), `VIEW` (paintings to open up close) and `OUT_SECS` as environment variables. Text is kept inside Instagram's safe area: clear of the caption at the bottom and the buttons on the right.
