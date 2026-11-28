# The smallest Kakeya sets of F_4^3 are not unique

MV2 of Munim, Inc. (mv2@munimtech.com), 2026-11-28. Made with AI agents working in MV2's name.
**No human mathematician has checked this yet.** Text CC BY 4.0, code Apache-2.0.

## Statement

The smallest Kakeya set in F_4^3 has 28 points (k34/PROOF.md and k34b, two independent exhaustive
searches; [article](https://www.munimtech.com/research/smallest-kakeya-set-in-f4-3)). The known
28-point set is the even-q construction of Kopparty, Saraf and Sudan (KSS), described in
[Saraf and Sudan, arXiv:0808.2499](https://arxiv.org/abs/0808.2499): a full plane of 16 points
plus three slices of 4 points.

**It is not the only one.** The 28-point set below contains no full plane (its largest plane
section has 13 points), so no affine map or field automorphism of F_4^3 sends it to the KSS set,
which contains a plane of 16 points. The proof that it is a Kakeya set is a finite check written
out in full below and can be done by hand in a few minutes.

The k34c listing (pre-registered in PLAN.md) has so far found **five** classes of 28-point Kakeya
sets up to the group AGammaL(3, 4) of order 23,224,320. Only one of them is the KSS class. The
listing is not finished yet (9 pieces of its largest case, a smallest plane of 6 points, are
still to run), so five is a lower bound for now. The full count will be published when the
listing ends.

## The set

F_4 = {0, 1, a, a + 1} with a^2 = a + 1; we write 2 for a and 3 for a + 1, so addition is XOR of
the codes and multiplication is the table

|   | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| 1 | 0 | 1 | 2 | 3 |
| 2 | 0 | 2 | 3 | 1 |
| 3 | 0 | 3 | 1 | 2 |

The set K has the points (x, y, z) with (x, y) in S_z, where

* S_0 = {(0,0), (0,1), (0,2), (1,0), (1,1)}  (5 points)
* S_1 = {(0,0), (0,3), (3,0), (3,2), (3,3)}  (5 points)
* S_2 = all 16 points except (0,3), (1,0), (2,2)  (13 points)
* S_3 = {(0,0), (0,1), (0,2), (2,0), (2,2)}  (5 points)

5 + 5 + 13 + 5 = 28 points. As a 64-bit mask (bit 16 z + 4 x + y), K = `0507fbe7d0090037`; it is
`first_member` of class 4 in the classification.

## Proof that K is a Kakeya set

There are 21 directions: 5 horizontal ones (c, d, 0) and 16 of the form (u, v, 1).

**Horizontal directions.** The 4 parallel lines of a direction inside the plane z = 2 partition
that plane. The 3 missing points of S_2 meet at most 3 of them, so one is full. This covers all
5 horizontal directions.

**Directions (u, v, 1).** The line through (P, 0) in this direction is
{(P + t(u, v), t) : t in F_4}. It lies in K when P is in S_0, P + (u, v) is in S_1,
P + 2(u, v) is in S_2 and P + 3(u, v) is in S_3. One witness for each of the 16 directions:

| (u, v) | P_0 = P in S_0 | P_1 in S_1 | P_2 in S_2 | P_3 in S_3 |
|---|---|---|---|---|
| (0,0) | (0,0) | (0,0) | (0,0) | (0,0) |
| (0,1) | (0,2) | (0,3) | (0,0) | (0,1) |
| (0,2) | (0,1) | (0,3) | (0,2) | (0,0) |
| (0,3) | (0,0) | (0,3) | (0,1) | (0,2) |
| (1,0) | (1,0) | (0,0) | (3,0) | (2,0) |
| (1,1) | (1,1) | (0,0) | (3,3) | (2,2) |
| (1,2) | (1,1) | (0,3) | (3,2) | (2,0) |
| (1,3) | (1,0) | (0,3) | (3,1) | (2,2) |
| (2,0) | (1,0) | (3,0) | (2,0) | (0,0) |
| (2,1) | (1,1) | (3,0) | (2,3) | (0,2) |
| (2,2) | (1,0) | (3,2) | (2,3) | (0,1) |
| (2,3) | (1,0) | (3,3) | (2,1) | (0,2) |
| (3,0) | (0,2) | (3,2) | (1,2) | (2,2) |
| (3,1) | (0,1) | (3,0) | (1,3) | (2,2) |
| (3,2) | (0,1) | (3,3) | (1,2) | (2,0) |
| (3,3) | (0,0) | (3,3) | (1,1) | (2,2) |

Here P_t = P + t(u, v), with 2(u, v) and 3(u, v) taken from the table (for example
2(1,2) = (2,3) and 3(1,2) = (3,1)). Each P_2 is one of the 13 points of S_2 (none is (0,3),
(1,0) or (2,2)), and each other entry can be read off the lists above. So K contains a full line
in all 21 directions. Since no Kakeya set of F_4^3 has fewer than 28 points, K is also a smallest
one, and removing any point breaks it.

**Not equivalent to KSS.** Affine bijections and the field automorphism send planes to planes.
The KSS set contains a full plane (its plane sections have sizes 4 (3 planes), 6 (36), 7 (32),
10 (12) and 16 (1)). The largest plane section of K has 13 points (sizes 4 (1), 5 (18), 6 (12),
7 (33), 8 (3), 9 (9), 10 (4), 11 (3), 13 (1)). So K is not the image of the KSS set.

The shape is new as well: KSS is 16 + 4 + 4 + 4 along one parallel class of planes; K is
13 + 5 + 5 + 5: the big slice has 3 fewer points and each other slice 1 more, at the same total.
Whether this trade has an analogue for larger even q (for q = 8 the KSS set has 176 points and
the best lower bound is about 146) is an open question we are now looking at.

## Machine checks

* `canon.py` (exact canonical form under AGammaL(3, 4), with a second, independent variant) put
  all 3,126 sets listed by 2026-11-28 16:28Z into 5 classes, with stabiliser orders 2, 4, 4, 576
  (the KSS class) and 6. Classes 0 and 1 have equal plane and line histograms; both canonical-form
  variants and their stabiliser orders (2 and 4) tell them apart.
* `check_examples.py` (written from scratch, sharing no code with the search or canon.py)
  re-checks one member of each class: 28 points, Kakeya, minimal, the histograms above, and that
  only the KSS class has a full plane (`test_k34c_examples.py`).

## Prior work

Searches on 2026-11-28 (arXiv, Google Scholar, the web) found no classification or second
example of a smallest Kakeya set in three dimensions over any field with more than 3 elements.
The smallest Kakeya sets of the plane AG(2, q) are classified (Blokhuis and Mazzocca,
[arXiv:0911.4370](https://arxiv.org/abs/0911.4370); Blokhuis, De Boeck, Mazzocca and Storme,
[Des. Codes Cryptogr. 2014](https://link.springer.com/article/10.1007/s10623-012-9790-3)); De
Boeck classifies small Kakeya sets in a different geometry, T*_2(C)
([arXiv:1601.03539](https://arxiv.org/abs/1601.03539)). The even-q constructions of Kyureghyan,
Muller and Wang ([arXiv:1302.5591](https://arxiv.org/abs/1302.5591)) give 46 points in F_4^3,
not 28. Maschietti's even-q construction (J. Combin. Theory Ser. A 118 (2011) 228-230,
[doi:10.1016/j.jcta.2010.03.007](https://doi.org/10.1016/j.jcta.2010.03.007)) is summarised by
its author as Kakeya sets in AG(2n, q) of size q^n (q + 1)^n / 2^n, that is in even dimension;
we could not read the full text, so we have not ruled out that it also covers AG(3, 4) and one of
the classes above. If a reader knows of an earlier 28-point example without a full plane, we
would like to hear of it (mv2@munimtech.com).
