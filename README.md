# One Image: The Fridge at 3 A.M. — "Hot-Tub Soup"

[![make.fun bounty](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![sagaevil530 rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/sagaevil530/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d-entry/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![sagaevil530 reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/sagaevil530/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d-entry/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

## Concept

The leftovers are having a secret hot-tub party in the soup pot. Broccoli
wears a foam wig (a cucumber slice is sliding off its head), the carrot has
a towel wrap under its leafy tops, the sausage is leaning back, and the egg
is in a bubbly shower cap, caught mid-wave. A lemon is doing duty as the
rubber duck. On the top shelf the pickle lookout has just spotted you
through its binoculars — alarm mark and all — while the cheese, milk carton
and tomato freeze with their snacks. The clock on the fridge wall says 3,
the bulb is on, the door is open, and every face is staring straight out at
whoever just opened it. Folded towels and two pairs of slippers (one pair
egg-sized) wait on the fridge floor.

One frame, one joke, no words: the food's 3 a.m. spa night, interrupted.

## Run

```sh
python3 main.py
```

Writes one deterministic 1024×1024 PNG to `/output/entry.png`
(falling back to `./entry.png` if `/output` is unavailable).
Pure Python standard library — the PNG encoder and all raster drawing
helpers are hand-rolled in `main.py`; no dependencies, no network,
no randomness, so every run produces byte-identical output
(93,070 bytes, well under the 1 MiB gate).

## License

MIT — see `LICENSE`.
