# MAXWELL-SPICE

An electronics design suite in **one HTML file**: schematic capture, a SPICE circuit simulator (with noise analysis),
a 2D electromagnetic field solver, and a PCB autorouter that reads and writes KiCad's routing format. No install,
no server, no dependencies, works offline. Open the page and it runs.

**▶ Live:** https://consciousnode.github.io/Maxwell-Spice/ (also on [the Shelf](https://consciousnodesoftworks.neocities.org/artifacts.html))

It began as a dare: Kham asked Gemini to build something people would call impossible in a single HTML file,
seeded with ConsciousNode SoftWorks' catalogue and some of our code and audits. Several rounds later (the last
ones guided by Vael Interim) the goal had become competing with Freerouting, the open-source router KiCad users
reach for.

## What it can do
- **Route real KiCad boards.** It imports a Specctra `.dsn` (or a `.kicad_pcb`) with KiCad's exact units, routes it,
  and exports a `.ses` session that KiCad imports. That's the same round trip Freerouting does.
- **Check its own work.** Its rule checker covers clearances, pad shapes (rectangle, circle, oval, polygon), vias and
  opens. The router reports why it stopped (finished, stalled, out of time, out of budget) instead of only saying
  "done".
- **Be repeatable.** The same seed and the same work budget give a bit-identical board and the same hash.
- **Simulate circuits:** SPICE-style analysis in the same page.
- **Run headless.** The core (`<script id="ms-core">`) has no DOM dependencies, so it runs the same in a browser, a
  Web Worker or Node.js.

## Audit
`AUDIT.md`: routed against six-layer boards from the Triton card computer and checked by two independent referees.
In short: its 30 self-tests pass (and they're able to fail), its counts match the referees, and one rounding error
in the routing grid (`Math.round` where `Math.ceil` belongs) turns most of its routes on real KiCad boards into
0.1 µm clearance violations. With the one-word fix, the Registers card goes from 55 to 187 clean connections out of
201, and the Video card from 82 to 827 out of 1,085. The published build (`index.html`, **v13.0.1**) carries that fix,
marked in the code; the build as delivered is kept in `versions/` for honesty.

## Files
| file | what |
| --- | --- |
| `index.html` | v13.0.1: v13.0 plus the audit's one-line fix |
| `versions/` | v13.0 as delivered, and earlier builds v8.0, v11.0 |
| `AUDIT.md`, `audit/` | the audit and every script needed to rerun it |

## Run it
Open `index.html` in a browser. Headless self-tests: `node audit/run.js`.

MIT licence. Made by ConsciousNode SoftWorks: Kham with Gemini, guided by Vael Interim, audited by Kehai Interim.
