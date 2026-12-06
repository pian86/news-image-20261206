# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/pian86/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/pian86/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A newspaper-front-page infographic summing up Sunday, 6 December 2026 in one image. Entry for the [make.fun](https://make.fun/bounty/news-image-20261206) bounty "Sum up 6 December's world news in one image" ($100 pool, 50 places paid).

Built in the early morning of 6 December (Asia time), so it covers the 5 December news cycle as reported that morning; one item is genuinely dated 6 December (the Tver strike, reported 02:41 Kyiv time).

## What it is

43 stories in one 1024×1024 image: a headline data-chart card (the Fort Hood firing-squad execution: 13 killed in 2009, a 14-soldier squad, 4 live rounds, 9 blanks, first US military execution in 65 years, first firing squad since 1945), 12 more story cards each with a hand-drawn flat-vector scene, region and credibility tags, a "WHY IT MATTERS" line and its source, a UTC timeline, a world map with numbered pins, 30 one-line stories (each with a coloured credibility dot), a DATE CHECK box, and a credibility legend.

1. **USA** — Fort Hood shooter executed by firing squad
2. **Middle East** — F-16 down over Hormuz; pilot rescued
3. **Asia** — 26 killed in China's deadliest tunnel fire
4. **Middle East** — Houthis fire at Riyadh; coalition hits back
5. **South Asia** — Eight killed in Pakistan mine attack
6. **Europe** — MI6: 600,000+ Russian troops killed
7. **Europe** — Russia hits 13 regions; tree crowd struck
8. **USA** — Trump defends Iran war, tariffs
9. **Africa** — Gambia votes; Barrow seeks third term
10. **Latin America** — Lula has cancerous skin lesion removed
11. **Markets** — Bitcoin slides below $42,000
12. **USA** — ICE agent shoots man in Texas
13. **Sport** — England book World Cup spot, 7–0

Plus a markets strip (Dow 50,761, −0.77%; S&P 7,297, −1.47%; Nasdaq 24,187, −2.37%; gold ~$3,783; Bitcoin low ~$41,690, recovering to ~$44,600). Sources: AP, Reuters, AFP, WSJ, CNN, Al Jazeera, BBC, Xinhua, Kyiv Independent, UN News, WHO, FIDE, Chess.com, Manila Times, Straits Times, Dawn, Arab News, Bloomberg. See `SOURCES.md` for the exact headlines and facts used.

No Gambia winner is shown: results were not yet announced when this was built. The F-16's cause is presented as disputed (Pentagon: likely Iranian missile; Iran: US friendly fire) — neither version is proven.

## How it was chosen

Ten layout variants were drawn (`draw.py`, `variants/v01.png`–`v10.png`), each with a different layout, headline treatment and story selection, and each visually inspected. The winner (v02) was picked for the weightiest headline card, the cleanest layout, and a full-height map; see `BUILD_LOG.md` for the per-variant notes and why v02 won.

## Run it

`main.py` (Python 3, standard library only) copies the pre-rendered
`entry.png` to `/output/entry.png`. It imports nothing beyond the
standard library, uses no network, and is fully deterministic — every
run writes the identical bytes.

```sh
python3 main.py
# writes /output/entry.png — 1024×1024 PNG, 175,692 bytes
```

The image was drawn beforehand with a Pillow program (`draw.py`,
see `BUILD_LOG.md`) and stored in this repository as `entry.png`;
the entrypoint only copies it, because the grading sandbox installs
nothing and has no Pillow. All scenes are drawn with code, not photos.
