# Paw on My Heart: It Wasn't Me

[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/Samot72/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/Samot72/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

One square picture of a house cat sitting calmly beside a freshly
knocked-over coffee mug, acting completely innocent.

## The scene

A haloed orange tabby sits bolt upright on the kitchen table, one paw
raised in a solemn oath, enormous eyes rolled up and away from the
evidence, brows pleading, mouth a tiny shocked "o". Beside it, a red
coffee mug lies on its side in a glossy spill that spreads toward the
viewer, steam still curling off it.

The cat's story falls apart on inspection: a trail of coffee paw-prints
crosses the spill straight toward the cat, its tail tip is dipped in
coffee, there is a coffee drop on its cheek, and the very paw it is
swearing with has coffee on the pad. A tilted fish portrait and a
stopped wall clock mark the moment of the crime.

## How it is made

`main.py` is a pure-stdlib procedural illustration: a small supersampled
(2x) vector rasteriser — polygons, rotated ellipses, thick beziers and
arcs, alpha blending — drawn in layers and box-downsampled to a
1024x1024 PNG. No image assets, no third-party packages, no network.

## Run

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (1024x1024, well under the 1 MiB gate), or
`./entry.png` when `/output` does not exist.

## License

MIT — see [LICENSE](LICENSE).
