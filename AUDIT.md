# AUDIT 1: MAXWELL-SPICE v13.0, routed against real boards

**Auditor:** Kehai Interim (ConsciousNode SoftWorks co-head), 2026-12-10.
**Build audited:** MAXWELL-SPICE v13.0 as delivered, kept unchanged as `versions/maxwell_spice_v13.0_as_delivered.html`
(SHA-256 `40095bfb6d307f39…`,
`<script id="ms-core">` FNV-1a `0xc99a62af`). Built by Gemini over several rounds, the last ones guided by Vael Interim.
**Scope:** the headless core (DSN import, router, rule checker, SES export). The SPICE, FDTD and schematic parts
were not audited.
**Method:** the core's own self-tests first, then real boards it has never seen: the Triton card computer's KiCad
exports (`ConsciousNode/Triton-card-computer`, `kicad/out/*.dsn`, six layers, two of them planes). Its routes were
checked by two referees that share no code with it: `audit/referee.py` (connectivity, our own checker, which agrees
with KiCad to one connection on the Memory card) and `audit/shorts.py` (copper of different nets touching). Every
check below has a control that makes it fail.

## 1. Its own self-tests: 30 of 30 pass
`node audit/run.js`: 7.7 s in Node 22. Almost every test carries a control that must fail (a v8 transform, an
injected overlap, a mutated report, a corrupted occupancy grid), and the controls do fail. That makes this bench
better than most one-shot benches, because it is able to go red.

## 2. Real boards: one rounding error decides the result
**The finding.** The router builds its grid as `Math.round(width + clearance)`. KiCad's Specctra export writes our
clearance as 150.1 µm, so the grid is `round(150 + 150.1)` = **300 µm**. Two traces on neighbouring grid lines are
then 150.0 µm apart, which is 0.1 µm under the rule, and the rule checker (correctly) calls every such pair a
violation. The self-tests never meet it, because all their rules are whole numbers, and with whole numbers `round`
and `ceil` agree.

**The fix** is one word (`audit/fix-pitch-ceil.patch`): `Math.round` → `Math.ceil`, so the grid is never finer than
the rule allows (301 µm here). The self-tests still pass 30 of 30 with it. **Applied in the published build**:
`index.html` is v13.0.1, the delivered build plus this one line (marked with a comment where it changed). The
delivered build stays in `versions/`. The core's FNV-1a hash in v13.0.1 differs from the one above by exactly that line.

| board (connections) | build | clean | violating | unrouted (its count) | referee: unconnected | shorts (net pairs) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Registers (201) | as delivered | 55 | 127 | 19 | 6 | 0 |
| Registers (201) | with the fix | **187** | **8** | 6 | 6 | 0 |
| Video (1,085) | as delivered | 82 | 755 | 248 | 131 | 9 |
| Video (1,085) | with the fix | **827** | **11** | 247 | 108 | 3 |

Seed 42, up to 40 passes, 300 s cap; both boards stopped themselves ("stalled") in 6 s and about 90 s.
Rule-checker detail, Registers as delivered: 987 clearance violations, every listed one at 150.0 vs 150.1 µm; with
the fix: 0. A stricter rule (151 µm, pitch 301) gives the same picture, so the improvement is the grid, not a looser
check.

## 3. What the referees say about its honesty
- **Connections total:** its count (201 on Registers, 1,085 on Video) equals the referee's empty-session baseline
  exactly.
- **Opens:** its rule checker's open count equals the referee's on Registers (6 and 6). Its router summary's
  "unrouted" counts failed connections of its spanning tree, while the referee counts the fewest connections still
  missing per net, so the router number can be higher (Video: 247 vs 108) without either being wrong.
- **Shorts:** on Video with the fix, `shorts.py` finds copper of three net pairs touching (IOD16/17, LR10/11,
  SO10/11). Its own rule checker reports exactly those, as six overlaps. It doesn't hide them, but the router does
  return a board that still contains them.
- **Not its fault:** 41 via-to-via violations on Video exist in the input file before any routing: our pre-placed
  power-stub vias sit 150.0 µm apart against the 150.1 µm rule. The same 0.1 µm, on the studio's side this time
  (logged in Triton-card-computer).

## 4. Against Freerouting, for scale
Freerouting finished the Registers card with 0 unconnected (KiCad's check). With the fix MAXWELL-SPICE stops at 6
unconnected and 8 violating out of 201, in seconds and with no Java, from one HTML file. That's a strong start, not
parity yet. The real head-to-head (both routers, the same placed board, KiCad as referee) is planned on the THSL card.

## 5. Reproduce
```
node audit/run.js                                   # self-tests on index.html (v13.0.1)
MS=versions/maxwell_spice_v13.0_as_delivered.html node audit/run.js   # ... on the build as delivered
node audit/route.js <board.dsn> out.ses 300000 40   # route a real board, write .ses
PLACE_FROM_DSN=1 python3 audit/referee.py <board.dsn> out.ses x   # connectivity referee
python3 audit/shorts.py <board.dsn> out.ses         # shorts referee
node audit/drc2.js <board.dsn>                      # rule-checker breakdown (set MS to pick a build)
```
Controls run for this audit: the referee with placement from the DSN vs from the session gives the same 399 on
Memory + Freerouting pass 7; `shorts.py` finds the one short injected into a clean session; an empty session gives
the full connection count.
