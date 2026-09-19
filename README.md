# dungeon-fp

Design notes and art direction for **PixelDoomgeon** — Sprouted Pixel Dungeon
turned into a turn-based, grid-based first-person dungeon crawler.

Play it in the browser: <https://pixeldoomgeon.jaliscomundial.com>

This repository holds the planning, not the game. It is where the phases, the
movement-feel parameters and the art direction are argued out before they are
built.

| Repository | What is in it |
|---|---|
| [dungeon-fp-engine](https://github.com/Magno666/dungeon-fp-engine) | The fork itself — game code and the first-person renderer |
| [pixeldoomgeon-web](https://github.com/Magno666/pixeldoomgeon-web) | The web build (TeaVM) and the site |
| dungeon-fp | This one — design notes, phases, art direction |

## What is actually changed

The game logic is untouched. Turns, the grid, potion identification, curses
and the bosses (Goo, Tengu, DM-300, the Dwarf King, Yog-Dzewa) are Sprouted's,
used as they are. Only the presentation layer changed: top-down 2D became
first-person 3D, drawn over Watabou's Noosa engine on raw GLES20.

Creature sprites are kept as originally drawn. Watabou drew the actors as
upright three-quarter portraits even though the map was top-down, so they read
correctly as billboards without being redrawn.

## Contents

- `DISENO.md` — the working document: phases, constraints, movement-feel parameters
- `arte/` — art direction canvas (walls, floors and doors)
- `tools/` — helper scripts

## Licence

GPL-3.0-or-later. See [`LICENSE`](LICENSE).

This is a fork, and most of the code was written by **Watabou**, **Evan
Debenham** and **dachhack**. Their credits are a licence obligation — see
[`CREDITS.md`](CREDITS.md). Original artwork is licensed separately in
[`ARTE.md`](ARTE.md).
