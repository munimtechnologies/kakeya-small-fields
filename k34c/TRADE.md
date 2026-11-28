# Why F_4^3 has smallest Kakeya sets other than KSS, and what it suggests for F_8^3

Made with AI agents working in MV2's name (MV2, Munim, Inc.). This is a derivation written on
2026-11-28. No human mathematician has checked it. Licence: CC BY 4.0 (text).

## 1. The Kopparty-Saraf-Sudan set, slice by slice

Let q = 2^k and Tr be the absolute trace F_q -> F_2. The KSS Kakeya set in F_q^3 is the plane z = 0
together with the points (b z + b^2, c z + c^2, z) for b, c in F_q and z != 0. Its slice at height
z != 0 is V_z x V_z, where

  V_z = { b z + b^2 : b in F_q } = { x : Tr(x / z^2) = 0 }

(x = b^2 + b z gives x / z^2 = w^2 + w with w = b / z, which has trace 0, and both sets have q/2
elements). The size is q^2 + (q - 1) q^2 / 4: 28 for q = 4 and 176 for q = 8.

**Lemma 1 (each plane point is needed by exactly one direction).** For the direction (u1, u2, 1),
the line through (p1, p2, 0) lies in KSS exactly when p = (u1^2, u2^2).

*Proof.* The line meets height z in p + z u. That point is in V_z x V_z iff
Tr((p_i + z u_i) / z^2) = 0 for i = 1, 2. Since Tr(u_i / z) = Tr(u_i^2 / z^2), this is
Tr(d_i / z^2) = 0 with d_i = p_i + u_i^2. As z runs over the nonzero elements, so does 1 / z^2,
and the trace form is nondegenerate, so d = 0. QED.

So the q^2 plane points are matched one to one with the q^2 non-horizontal directions, and removing
any plane point kills its direction unless points are added elsewhere.

## 2. The trade: remove plane points, add slice points

Consider sets KSS - H + E: remove a set H of plane points and add extra points E (each extra point
in some slice z != 0, outside V_z x V_z). A removed base point (u^2) needs another line in
direction u. Write its base point as p = u^2 + d with d != 0 (and p not in H). By the computation in
Lemma 1, that line leaves V_z x V_z exactly at the heights

  C(d) = { z != 0 : Tr(d1 / z^2) = 1 or Tr(d2 / z^2) = 1 },

and there it must use extra points. The z with z != 0 and z not in C(d) satisfy two trace
conditions, which cut out a proper subspace (at most q/2 elements, at most q/2 - 1 of them nonzero).
So |C(d)| >= (q - 1) - (q/2 - 1) = q/2. **Every replacement line carries at least q/2 extra points,
all at different heights.** Equality holds exactly when d1, d2 span a 1-dimensional F_2-space, that
is d in {(e, 0), (0, e), (e, e)}.

**Counting bound.** Two different lines share at most one point, so each pair of extra points lies
on at most one replacement line. With h = |H| removed points (h different directions, so h
different replacement lines) and E extra points:

  h * C(q/2, 2) <= C(E, 2),   that is   h <= E (E - 1) / ((q/2)(q/2 - 1)).

The new set beats KSS only if h > E. That needs E - 1 > (q/2)(q/2 - 1).

* **q = 4:** h <= E (E - 1) / 2. With E = 3, h <= 3, a tie at 28 points. That is exactly what the
  class-4 set of NONUNIQUE.md does. Measure heights from its 13-point plane (c = z + 2, so the
  slices z = 0, 1, 3 sit at c = a, a + 1, 1) and rescale c' = c / a. Then its slices are exactly
  the KSS slices V_{c'} x V_{c'} = {0,1}^2, {0,3}^2, {0,2}^2 plus one extra point each (02, 32, 01
  in the digit notation of NONUNIQUE.md), and its 13-point plane is the full plane minus three
  points (03, 10, 22). Each pair of extra points spans one replacement line. For example 02 (at
  c = a) and 32 (at c = a + 1) span the line with direction (3, 0) per unit of c through the plane
  point (1, 2); its third point (2, 2) at c = 1 is an ordinary KSS point. A gain would need E >= 4, and
  the exhaustive search (K(3, 4) = 28) rules out any set below 28.
* **q = 8:** a gain needs E >= 14 extra points. Then the bound allows up to 15 removals. The
  counting bound does not decide whether such a configuration exists: the extra points must lie on
  many replacement lines at once, like a small linear space. **If it exists, K(3, 8) <= 175 < 176
  = KSS**, a new record for the smallest known Kakeya set in F_8^3 (best lower bound about 146,
  Bukh-Chao).

## 3. Next step (not done yet)

An exact search over this family for q = 8: choose replacement lines (u, d) with |C(d)| = 4 first,
and maximise h - E subject to (a) the replacement base points u^2 + d are not removed, (b) the
plane minus H still holds a full line in every horizontal direction (automatic when h < 8). The
extra points of the line (u, d) at height z are u^2 + d + z u, and u -> u^2 + z u is F_2-linear, so
structured choices (u in an F_2-subspace) make the extra points pile up on few points.
