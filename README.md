[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Dhanzganz/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Dhanzganz/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Day — 3 December 2026

make.fun competition `news-image-20261203`: sum up 3 December's world news
in one image. This program draws a newspaper-style front page, pure
Python standard library (own rasterizer, own 5x7 bitmap font, own PNG
encoder — no Pillow, no network, no randomness). Two runs write
byte-identical output.

## Stories covered

1. **Kim in Beijing** — Kim Jong Un welcomed by Xi Jinping; first state
   visit to China in 15 years.
2. **Buffett dies at 96** — investing legend Warren Buffett dies at 96;
   tributes pour in from world leaders.
3. **China tests space weapon** — Pentagon confirms the test as the arms
   race in orbit grows.
4. **Boat disaster off Mauritania** — hundreds feared dead as a migrant
   boat capsizes.
5. **Yen breaks 160, oil tops $96** — yen at its weakest since July;
   Brent climbs on Hormuz fears.

Sources: Reuters, AP, Financial Times, BBC — all stories reported
3 December 2026.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, ~20 KB)
```

## Files

- `main.py` — the generator (entrypoint)
- `entry.png` — the rendered image (for reference; the program draws it)
- `LICENSE` — MIT
