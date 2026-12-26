# Wordless Standoff: Robot Vacuum vs. One Stubborn Sock

[![make.fun](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/clealove4396/makefun-sock-standoff/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/clealove4396/makefun-sock-standoff/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

High noon on the living-room rug. A round robot vacuum in a cowboy hat,
its orange side-brush bristles hovering like a gunslinger's hand, glares
across the rug at one lone striped sock — arms akimbo, patch stitched,
sweat drop of pure nerve — that simply refuses to be vacuumed. A
dust-bunny tumbleweed rolls between them. No words; the standoff says it.

The picture is drawn entirely in code: a small supersampling software
rasterizer (ellipses, polygons, thick lines, beziers) renders the scene
into a raw RGB buffer, encoded as a 1024x1024 PNG with `zlib` and
`struct`. Python standard library only — no PIL, no external assets.

## Run

```bash
python3 main.py
```

Writes the picture to `/output/entry.png`, falling back to
`./output/entry.png` if `/output` is not writable. Exactly 1024x1024,
well under 1 MiB.

---

Built for [make.fun](https://make.fun/?ref=clealove4396)
