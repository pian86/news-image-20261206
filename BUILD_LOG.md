# Build log — 6 December 2026 news image

## 2026-12-06 ~09:25 (Asia/Shanghai) — research (done by researcher)
- Researched the 5 December 2026 news cycle via web search: 13 main
  stories plus 30 one-liners and Dec 4 market closes, with sources
  and credibility tags per item. Facts and sources recorded in
  `SOURCES.md`, including a date check (Spain election 29 Nov, Hong
  Kong fire 3 Dec 2025, Gaia release 2 Dec, 4 Dec items already in
  the 5 Dec edition), the Gambia result not yet announced (no winner
  shown), the F-16 cause disputed both ways, and 8 "hour not proven"
  items. One item (Tver strike) is genuinely dated 6 Dec.
- Read the 28 Nov winner analysis (Clear Glyph: 43 stories, 13 cards,
  map, UTC timeline, stat bars, credibility labels, DATE CHECK) and
  the 29 Nov winner analysis (mals620: headline as a big data card
  with a chart + WHY IT MATTERS, DATE CHECK with an "hour not
  proven" line).

## 2026-12-06 ~09:30 — draw.py, 10 variants
- Wrote `draw.py` fresh (Pillow, DejaVu fonts): one parameterized
  program that renders 10 genuinely different variants into
  `variants/v01.png`–`v10.png` (1024×1024, each under 1 MiB).
  Every variant has 43 stories, a credibility label on every card
  (coloured dots on the one-liners), per-item sources, a UTC
  timeline, a world map with numbered pins, and a DATE CHECK box
  with exclusions plus the "hour not proven" line.
- Variant ideas:
  - v01 Classic winner recipe: 6 stat bars, timeline after the lead,
    3 big cards (1, 2, 3) + 10 small, full map, 3-column one-liners.
  - v02 Headline data-chart card: Fort Hood as a wide card with a
    6-stat grid (13 / 14 / 4 / 9 / 65 / 1945), then 12 compact cards
    in a 4×3 grid; no stat bars.
  - v03 Map right after timeline: stat bars, map moved up before the
    cards, big cards 1, 11, 3.
  - v04 Bitcoin lead, timeline at foot: big cards 11, 1, 2; UTC strip
    moved to just above DATE CHECK.
  - v05 F-16 wide lead with big scene: wide card for story 2 with a
    large plane scene instead of a stat grid.
  - v06 Four big cards, 3×3 compact: big cards 1, 2, 3, 5; remaining
    9 cards in a 3-column compact grid.
  - v07 Chart card + big row + small rows: chart card for story 1,
    big cards 2, 3, 4, then 9 small cards in rows of 5 + 4.
  - v08 Tunnel lead, map at bottom: big cards 3, 1, 4; map moved
    below the one-liners.
  - v09 MI6 lead, two-column one-liners: big cards 6, 1, 2; the 30
    one-liners in 2 columns of 15.
  - v10 Chart lead, foot timeline, slim map: chart card for story 1,
    compact 4×3 grid, timeline at the foot.
- First render: v03 had 1–5 px card overflows, v06 truncated the
  long decks in its narrow big cards, v07 truncated decks and
  overflowed its small cards. Fixed by raising v03's card heights,
  giving v06's narrow big cards the short deck/WHY, and rebalancing
  v07's heights.
- Visual inspection then found three real defects the warnings had
  missed: (1) the scales scene drew its pans outside its strip at
  small heights — fixed by making the pan size proportional;
  (2) the slim-map key rows were clipped below the map box (v07's
  60 px map worst) — fixed by raising slim maps to 80–84 px and
  tightening the key pitch/start so all 7 rows fit inside the box;
  (3) the chart card's stat-grid labels wrapped to 2 lines and the
  second line crossed the panel border ("execution" clipped in v02,
  drawn outside the card in v07) — fixed by shortening the two long
  labels to one line and adding a grid-overflow warning.
- Re-rendered: all 10 variants with zero warnings; re-inspected the
  fixed areas (chart cards, slim-map keys, compact scales scene) by
  zooming in — all clean.

## The choice — v02 won
- v02 has the weightiest headline card: the Fort Hood execution as
  a full-width data card with six hard numbers (13 killed in 2009,
  14 in the firing squad, 4 live rounds, 9 blanks, 65 years since
  the last military execution, firing squad last used 1945) plus
  its WHY IT MATTERS line — the exact upgrade the 29 Nov winner
  introduced over the 28 Nov recipe.
- Cleanest balance of the chart-card variants: a full-height
  (100 px) map with a legible key (v07/v10 use slimmer maps), the
  stat grid inside the headline card replaces the stat bars without
  losing any numbers, and the 4×3 compact grid is tidy.
- v07 was the runner-up (chart card + a big row of three), but its
  small cards had to drop their WHY lines to fit and its map is
  slimmer. v10 was close too, but its foot timeline is less
  conventional and its map is also slimmer.
- v05 lost on its wide scene panel (the F-16 scene reads as an
  abstract blue blob at large scale); v06 lost on its thin compact
  scenes; v01/v03/v04/v08/v09 are clean classics but none gives the
  day's biggest story a data card.
- `draw.py`'s default variant is v02, so running it with no
  arguments reproduces the entry: `entry.png` is byte-identical to
  `variants/v02.png`.

## 2026-12-06 ~10:00 — final verification
- `entry.png`: 1024×1024 RGB, 175,692 bytes,
  SHA-256 `533ce801d79460a2be89352f936a6ace57742631da2d003155a2f915a9e71af3`.
- `draw.py` run twice: all 10 variants + `entry.png` byte-identical
  across runs, zero warnings.
- `main.py` (stdlib-only copy program, written fresh) run twice:
  both outputs byte-identical to `entry.png`.
- Visually inspected the final `entry.png`: all text legible, no
  overlaps, no clipped text, no watermark, all scenes drawn, not
  photos. Hard constraints honoured: no Gambia winner shown, F-16
  cause presented as disputed, market figures exactly as in
  SOURCES.md (Sat low ~$41,690, recovery ~$44.6k; Dow 50,760.79,
  S&P 7,297.07, Nasdaq 24,186.78, gold ~$3,783).

## Notes
- Built locally only. No GitHub repo created, nothing pushed,
  nothing bundled, nothing submitted. The make.fun operations guide
  was not opened or followed.
