# Credits

This project is a fork. Nearly all of its game logic was written by other
people, and the GPL requires their notices to travel with the code. These
credits are a licence obligation, not a courtesy.

## The chain this fork comes from

**Watabou** (Oleg Dolya) — author of the original **Pixel Dungeon** and of
the **Noosa** engine this game still runs on. Every turn, every item, every
curse in this build descends from that code, and the renderer talks to
Watabou's own GLES20 wrapper.
<https://github.com/00-Evan/shattered-pixel-dungeon> (upstream history)
<https://github.com/watabou/pixel-dungeon>

**Evan Debenham** (00-Evan) — author of **Shattered Pixel Dungeon**, the
rebalance and rewrite that Sprouted forked from (around version 0.2.4).
<https://github.com/00-Evan/shattered-pixel-dungeon>

**dachhack** — author of **Sprouted Pixel Dungeon**, the direct upstream of
this fork. The game code here is dachhack's branch `v0.1.1`.
<https://github.com/dachhack/SproutedPixelDungeon>

**esunsatyr** — assembled the Gradle project and carried the 67 `com.watabou`
engine files that made this fork buildable at all. The game code in that
repository is not used here, but the scaffold is.
<https://github.com/esunsatyr/SproutedPixelDungeon-Gradle>

## What is new in this fork

The first-person renderer, the camera, the billboard layer, the minimap, the
touch controls and the telemetry. Everything else is inherited.

## Licence

All of the above is **GPL-3.0-or-later**, and so is this fork. See `LICENSE`.
Original art created for this fork is covered separately — see `ARTE.md`.
