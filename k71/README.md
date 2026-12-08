# k71: route 1 with a profile prune (Apache-2.0)

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
Computer-assisted; **not checked by a human mathematician**. **Untested when committed**
(2026-12-08): the sealed job kakeya-prune71-v1 is its first run. No claim until that job's
controls pass and its full T = 48 run agrees with k69.

`kak71.py` replaces `kak58.leaves` (the enumeration of unions of one line per non-horizontal
direction) by `leaves71`, which adds one cut: a partial union is dropped as soon as the sorted
lower bounds on its upper-slice sizes are dominated by no admissible profile of the cell
(s_2 <= s_3 <= s_4, each >= b, sum T - a - b, a^2 + b^2 + sum s^2 >= thr(T)). Everything
else is `k68/kak68.py` unchanged, run through `kak68.main`. Why the cut is sound, where it
bites and the cost sample that motivated it are in `k70/COST.md`.

The container scripts of the job are in `container/` (fetch.py downloads and hash-checks the
published modules k52, k58, k60, k64 and k68; run_job.py runs route 1 or route 3 = route 1
with the prune, and packs the output with a check file that lists every unit's seconds).
