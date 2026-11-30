# k49: where the 23-point set comes from, and a tabu search for its odd-q relatives

Made with AI agents working in MV2's name (MV2 of Munim, Inc.). Not checked by a human
mathematician. Code Apache-2.0, text CC BY 4.0.

## 1. The 23-point set is a small surgery on a copy of Dvir's set (hand-checked)

Notation as in k46: an almost Kakeya set in F_3^4 has slices S_0, S_1, S_2 in F_3^3, and it
holds the line in direction (1, u) through a in S_0 iff a + u is in S_1 and a + 2u is in S_2.
Over F_3, a + 2u = -(a + (a + u)), so the condition reads: b = a + u in S_1 and a + b in -S_2.

Let P be the product of three optimal planar sets, with slices

    P_0 = {0,1}^3,   P_1 = {0,1} x {0,2} x {0,2},   -P_2 = {0,1}^3      (8 + 8 + 8 = 24).

Each planar factor is a copy of Dvir's planar set, and the slice-preserving maps
x_j -> l_j x_j + t w_j + p_j act on each coordinate separately, so P is a copy of Dvir's
24-point set. In P the line for u uses, coordinate by coordinate,
first coordinate (a, b) = (0,0), (0,1), (1,0) for u_1 = 0, 1, 2, and second and third
coordinates (a, b) = (0,0), (1,2), (1,0) for u_j = 0, 1, 2.

k46's 23-point set K is P with 5 points removed and 4 added:

| slice | removed from P | added |
|---|---|---|
| S_0 | 111 | (none) |
| S_1 | 022, 122 | 012, 221 |
| -S_2 | 011, 111 | 221, 112 |

(In S_2 itself: 022 and 222 removed, 112 and 221 added.)

Exactly 8 of P's 27 lines touch a removed point: u = 211, 212, 221, 222 (a = 111),
011 and 111 (b = 022 or 122), 022 (a + b = 011) and 122 (a + b = 111). Each gets a new
line inside K (a, b = a + u, a + b):

| u | a | b | a + b |
|---|---|---|---|
| 011 | 001 | 012 | 010 |
| 111 | 110 | 221 | 001 |
| 022 | 101 | 120 | 221 |
| 122 | 010 | 102 | 112 |
| 211 | 101 | 012 | 110 |
| 212 | 100 | 012 | 112 |
| 221 | 000 | 221 | 221 |
| 222 | 110 | 002 | 112 |

The other 19 lines of P avoid the removed points and stay. So K is almost Kakeya, which
re-proves the k46 certificate by hand in a second way. The saving is one point bought with a
9-point change that reroutes 8 lines.

K is almost rigid: its stabiliser in the 49,128,768 slice-preserving maps has order 2
(k48 sym-v1, re-checked in k48/test_k48_results.py): the identity and
(t, x1, x2, x3) -> (2t, x1 + 2t, x3, x2).

## 2. For q = 5, every product of optimal planar sets is a copy of Dvir's set

An optimal planar almost Kakeya set over F_q (q odd) has q(q+1)/2 points and no three of its
lines concurrent (k48). For q = 5 this forces the base points to lie on f(u) = a u^2 + b u + c
with a != 0 (5 points of a planar set no three collinear lie on a conic, and only a parabola
with its point at infinity vertical meets every direction once), so every optimal planar set
is an affine copy of Dvir's, and the coordinatewise maps make every product a copy of Dvir's
set. Over F_5 there are no "mixed" products to start a surgery from; a set below Dvir in
F_5^n has to come from changes to Dvir's own set.

## 3. Local search over F_5 and F_7 (k48, graded 2026-11-30)

k48's local search reached 23 in F_3^4 from Dvir's set and from a random start, but found
nothing below Dvir in F_5^3 (45; four random starts all stopped at exactly 45), F_7^3 (112)
or F_5^4 (135). See k48/RESULT.md.

## 4. Tabu search

tabu49.py scores every move (each direction to each parallel position) exactly, takes the
best move that is not tabu, and restarts from its best set with a few lines moved after a
long stall.

| run | space | Dvir | Bukh-Chao bound | starts | status |
|---|---|---|---|---|---|
| tabu-a-v1 | F_3^3, F_3^4, F_5^2 (controls), F_5^3 | 12, 24, 15, 45 | 12*, 23*, 15*, 39 | Dvir + random | ran 2026-11-30, graded below |
| tabu-b-v1 | F_5^3 | 45 | 39 | 5 random, new seed | dropped (see below) |
| tabu-c-v1 | F_7^3 | 112 | 100 | Dvir + 2 random | dropped |
| tabu-d-v1 | F_3^5 | 48 | 32 | Dvir, product of K with Dvir's plane (46), random | dropped |
| tabu-e-v1 | F_5^4 | 135 | 108 | Dvir + random | ran 2026-11-30, graded below |

(* = proved minimum, used as a control.)

## Predictions (written before any k49 run, unchanged)

- Controls: F_3^3 reaches 12 and F_5^2 reaches 15 (95%); F_3^4 reaches 23 (85%).
- F_5^3 below 45 in tabu-a or tabu-b: 30%. If yes, it is the first almost Kakeya set below
  Dvir's construction for q = 5, and next we look for the q = 5 version of the surgery above.
- F_7^3 below 112: 20%. F_5^4 below 135: 25%. F_3^5 below 46: 15%.
- A heuristic proves no minimum: a miss is recorded as a negative result for this method only.

## Results (graded 2026-11-30, from results/tabu-a-v1.json and results/tabu-e-v1.json)

| space | walk | start size | best | iterations | best first reached at |
|---|---|---|---|---|---|
| F_3^3 | Dvir | 12 | 12 | 35,680 | 0 |
| F_3^3 | random | 20 | 12 | 36,624 | 9 |
| F_3^4 | Dvir | 24 | **23** | 49,344 | 51 |
| F_3^4 | random | 49 | **23** | 50,976 | 261 |
| F_5^2 | Dvir | 15 | 15 | 32,864 | 0 |
| F_5^2 | random | 16 | 15 | 33,536 | 1 |
| F_5^3 | Dvir | 45 | 45 | 78,800 | 0 |
| F_5^3 | random 0 | 84 | 45 | 78,096 | 71 |
| F_5^3 | random 1 | 84 | 45 | 68,960 | 45 |
| F_5^3 | random 2 | 80 | 45 | 65,344 | 151 |
| F_5^3 | random 3 | 84 | 45 | 75,008 | 355 |
| F_5^4 | Dvir | 135 | 135 | 16,528 | 0 |
| F_5^4 | random | 405 | 139 | 16,976 | 12,149 |

No errors; every best set passes the line-by-line check (test_k49_results.py re-checks
them with its own code).

Grading:
- Controls: all three held (12, 23 from both starts, 15).
- F_5^3 below 45: **failed**. All five walks, four from random sets of 80-84 points, stopped
  at exactly 45 and then spent about 4,200-4,800 further steps at size 45 without going
  lower. Together with k48 (four more random starts, all 45) that is eight of eight random
  starts, plus both walks from Dvir's set.
- F_5^4 below 135: **failed**. The walk from Dvir's set never went below 135; the random
  start stopped at 139 (this space is large for the time given, so the miss is weak evidence).
- F_7^3 and F_3^5: not run.

What we take from it: over F_5, local and tabu search land on Dvir's size every time, while
the same code finds the 23-point set over F_3 within a few hundred steps. Runs b, c and d are
dropped: more heuristic runs over F_5 or F_7 would add little. The next step is exact:
k50 asks whether 45 is the true minimum in F_5^3 (Bukh-Chao lower bound 39).
