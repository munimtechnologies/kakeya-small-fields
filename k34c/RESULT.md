# Every smallest Kakeya set of F_4^3, classified: five classes

Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com), 2026-11-28.
Computer-assisted; no human mathematician has checked it. Licence: text CC BY 4.0, code
Apache-2.0.

## Result

K(3, 4) = 28 (k34/RESULT.md, k34b/RESULT.md). Up to the group AGammaL(3, 4) of affine maps and
the field automorphism (order 23,224,320), there are exactly **five** 28-point Kakeya sets in
F_4^3. Only one of them is the Kopparty-Saraf-Sudan (KSS) set, and it is the only one that
contains a full plane. Altogether there are 27,135,360 Kakeya sets of 28 points in F_4^3.

| class | stabiliser order | orbit size | full planes | full lines | sets listed |
|---|---|---|---|---|---|
| 0 | 2 | 11,612,160 | 0 | 24 | 2,286 |
| 1 | 4 | 5,806,080 | 0 | 24 | 1,254 |
| 2 | 4 | 5,806,080 | 0 | 23 | 915 |
| 3 (KSS) | 576 | 40,320 | 1 | 36 | 42 |
| 4 | 6 | 3,870,720 | 0 | 23 | 930 |
| total | | 27,135,360 | | | 5,427 |

"Sets listed" counts the sets met by the phase-1 search in its reduced positions (5,427 in all),
not the whole orbit. Each class's canonical form, first listed member and invariants (sizes of
plane and line intersections) are in `results/classes-q4.json`.

## Method

* Phase 1 (`classify.py`, sessions c-run-1 to c-run-10): k34b's independent exhaustive search
  rerun with threshold 29, listing every optimal placement at every leaf; the argument that this
  finds every 28-point Kakeya set is in `classify.py` and PLAN.md. All 61 work items finished, and
  for each starting configuration the finished sub-items cover its whole search tree.
  `results/enum-q4-T29.json`, `results/sets-q4-T29.json`.
* Phase 2 (`canon.py`, sessions p2-run-1 to p2-run-4): every listed set put in canonical form
  under the full group; 5 classes. `results/classes-q4.json`.
* Fourth, independently written check (`stabcheck.py`): computes stabilisers by a different
  method, finds the same 5 orders, shows the classes pairwise inequivalent and maps a sample of
  1,357 listed sets onto their class explicitly. `results/stabcheck.json` (a sample, not all).
* `test_k34c_complete.py` asserts all of the above from the committed files, re-checks every one
  of the 5,427 sets with k34b's Kakeya checker, and checks orbit x stabiliser = 23,224,320.

The four non-KSS classes are not small changes of KSS in an obvious way: none of them contains
a plane. NONUNIQUE.md gives one explicitly and TRADE.md describes the plane-for-slice trade that
relates one class to KSS.

## Limits

* Computer-assisted; it rests on the hand reduction of k34/PROOF.md and on PLAN.md's argument.
  No human mathematician has checked it.
* The explicit group check of stabcheck.py covers a sample of the listed sets; the full
  classification rests on canon.py.

## Prior work (searched 2026-11-28)

The smallest planar Kakeya sets were classified by Blokhuis and Mazzocca and by Blokhuis,
De Boeck, Mazzocca and Storme (Des. Codes Cryptogr. 2014, doi 10.1007/s10623-012-9790-3); see also
De Boeck (arXiv:1601.03539) and Dover-Mellinger. We found no classification of smallest Kakeya
sets in three dimensions over any field. The KSS construction is from Saraf and Sudan
(arXiv:0808.2499); compare Maschietti, J. Combin. Theory Ser. A 118 (2011).
