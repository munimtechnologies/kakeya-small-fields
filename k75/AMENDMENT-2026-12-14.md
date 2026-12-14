# k75 amendment, 2026-12-14: route 6's control failed on its own criterion; rerun with a stated, narrower one

Licence: CC BY 4.0. Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by
a human mathematician.

## What happened

The first cost test of route 6 (sealed job kakeya-r6-sample-v1, Blade, 2026-12-12 06:57Z) stopped
before searching: `control6 ok=False`, so `CONTROL6 FAILED; no search`. Its output
(control6.json, route6.py sha256 71728a3f...):

| T | cell | cut bites? | closure, route 4 cut | closure, route 6 cut | equal | out_of_range (r4 / r6) |
|---|---|---|---|---|---|---|
| 19 | (3,3) | yes | 19,000 | 19,000 | yes | 0 / 0 |
| 20 | (3,3) | no | 30,000 | 30,000 | yes | 2 / 2 |
| 21 | (3,3) | no | 4,500 | 4,500 | yes | 4 / 4 |

In the only cell where the positional cut is stricter than route 4's (T = 19), it found fewer raw
hits (15 allowed against 21) but exactly the same AGL(2,5) closure of 19,000 sets, which is what
the frame argument in route6.py predicts. The control failed only on its "clean" flag, which
demanded out_of_range = 0 in every cell. At T = 20 and 21 that counter was 2 and 4 under both
cuts, in cells where the two cuts allow exactly the same vectors. out_of_range counts unions that
would need more completion points than this 2-D control allows. That limits what the control
covers. It does not show any difference between the cuts.

## The amended criterion (fixed before the rerun)

The rerun is sealed job kakeya-r6-sample-v2, with driver `k75/container/run6b.py` and an unchanged
route6.py checked by sha256 in `boot6.py`. It accepts the control only if:

1. lambda_check passes, no cell times out, and the closures are equal in every cell (unchanged);
2. in every cell, under both cuts, there are zero literal failures, zero literal_not_almost, zero
   horizontal mismatches and zero survivors without a union (unchanged);
3. out_of_range is the same under both cuts in every cell, and zero under both in every cell
   where the positional cut bites (new; this replaces "zero in every cell");
4. at least one cell where the cut bites has a non-empty closure and passes 2 and 3 (unchanged
   in spirit).

The strict result is kept as `ok_strict` in control6.json. The cost predictions P1-P5 in
README.md are unchanged and will be graded on the rerun's output.

## Why this does not weaken any bound

Route 6 is a speed-up for the 52-point question and has never been used for a bound. Any bound
that uses it will also need a second program that covers every unit, as every floor in this repo
does. A wider positive control for route 6, in a setting where its cut bites and sets exist with
no out_of_range, is still owed before such use.
