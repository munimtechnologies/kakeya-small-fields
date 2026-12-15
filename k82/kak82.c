/* SPDX-License-Identifier: Apache-2.0 */
/* Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com) */
/* Made with AI agents working in MV2's name. Not yet checked by a human mathematician. */
/*
 * k82: the depth-first search of k72/route4.py best_rest4 (route 4 = route 2 lineage,
 * k50/exact50.best_rest with the profile prune) written again in C, statement for statement.
 * Everything around it (the candidate lines of every direction, the profiles, the first and
 * second slices, the canonical test, all_unions4, the finishing step, the unit files) stays
 * in the unchanged Python and is passed in as flat arrays.  This file shares no code with
 * k81/kak81.c (route 7's search, route 1 lineage).
 *
 * One node of best_rest4.go(k, masks, cnts):
 *     clock.tick()                         -> nodes += 1; when (nodes0 + nodes) & 1023 == 0,
 *                                             look at the clock (exact50.Clock.tick)
 *     vec = lower(masks, cnts, k)          -> per slice i: cnts[i] + greedy count of the
 *                                             directions order[k..N-1] whose union F[i][u] is
 *                                             disjoint from masks[i] and from the ones taken
 *                                             before; raised to at least b
 *     if sum(vec) >= best: return
 *     if not admissible(vec, profiles): cuts += 1; return
 *     if k == N: tot = sum(cnts); if tot < best: keep (tot, choice, masks); return
 *     options of direction u = order[k] (in the order of cand[u]) stably sorted by the number
 *     of slices where they add a new point; if the first adds none, only that one; recurse,
 *     setting choice[u] = x of the option.
 *
 * Return value (status): 0 finished, 1 out of time, 3 sizes not supported.
 * out[0] = nodes, out[1] = cuts, out[2] = best total (budget + 1 when nothing was kept),
 * out[3] = 1 when a completion was kept.  best_choice[N] and best_masks[nt] are written when
 * out[3] = 1.
 *
 * Build: gcc -O2 -fPIC -shared -o libkak82.so kak82.c
 */
#if !defined(_WIN32)
#define _POSIX_C_SOURCE 200809L
#endif
#include <stddef.h>
#include <stdint.h>
#include <time.h>

#define KAK82_MAXN 32
#define KAK82_MAXNT 3
#define KAK82_MAXOPT 32
#define KAK82_VERSION 1

typedef struct {
    int n, nt, b;
    const int32_t *order;     /* [n] direction at depth k */
    const int32_t *ncand;     /* [n] number of candidate lines of direction u */
    const int32_t *candoff;   /* [n] index of the first candidate of direction u */
    const uint32_t *cpts;     /* candidate j of u, slice i: cpts[(candoff[u] + j) * nt + i] */
    const int32_t *cx;        /* cx[candoff[u] + j]: the base point x of that candidate */
    const uint32_t *F;        /* F[i * n + u]: union of the candidates of u in slice i */
    const int32_t *prof;      /* prof[p * nt + i]: admissible profile p, ascending */
    int nprof;
    int64_t nodes0;
    double t_end;
    int64_t nodes, cuts;
    int best, found, status;
    int32_t choice[KAK82_MAXN];
    int32_t best_choice[KAK82_MAXN];
    uint32_t best_masks[KAK82_MAXNT];
} kak82_ctx;

static double kak82_now(void)
{
    struct timespec ts;
#if defined(_WIN32)
    timespec_get(&ts, TIME_UTC);
#else
    clock_gettime(CLOCK_REALTIME, &ts);
#endif
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

static void kak82_go(kak82_ctx *c, int k, const uint32_t *masks, const int *cnts)
{
    const int n = c->n, nt = c->nt, b = c->b;
    int vec[KAK82_MAXNT], sv[KAK82_MAXNT];
    int i, j, p, sum = 0, ok;

    /* clock.tick() */
    c->nodes += 1;
    if (((c->nodes0 + c->nodes) & 1023) == 0 && kak82_now() > c->t_end) {
        c->status = 1;
        return;
    }

    /* vec = lower(masks, cnts, k) */
    for (i = 0; i < nt; i++) {
        const uint32_t Mk = masks[i];
        const uint32_t *Fi = c->F + (size_t)i * (size_t)n;
        uint32_t used = 0;
        int cc = 0, v;
        for (j = k; j < n; j++) {
            const uint32_t f = Fi[c->order[j]];
            if (!(f & Mk) && !(f & used)) {
                used |= f;
                cc += 1;
            }
        }
        v = cnts[i] + cc;
        vec[i] = v > b ? v : b;
        sum += vec[i];
    }
    if (sum >= c->best)
        return;

    /* admissible(vec, profiles): sorted(vec) <= some profile componentwise */
    for (i = 0; i < nt; i++)
        sv[i] = vec[i];
    for (i = 1; i < nt; i++) {
        const int key = sv[i];
        j = i - 1;
        while (j >= 0 && sv[j] > key) {
            sv[j + 1] = sv[j];
            j -= 1;
        }
        sv[j + 1] = key;
    }
    ok = 0;
    for (p = 0; p < c->nprof && !ok; p++) {
        const int32_t *pr = c->prof + (size_t)p * (size_t)nt;
        ok = 1;
        for (i = 0; i < nt; i++) {
            if (sv[i] > pr[i]) {
                ok = 0;
                break;
            }
        }
    }
    if (!ok) {
        c->cuts += 1;
        return;
    }

    /* k == N: a completion */
    if (k == n) {
        int tot = 0;
        for (i = 0; i < nt; i++)
            tot += cnts[i];
        if (tot < c->best) {
            c->best = tot;
            c->found = 1;
            for (j = 0; j < n; j++)
                c->best_choice[j] = c->choice[j];
            for (i = 0; i < nt; i++)
                c->best_masks[i] = masks[i];
        }
        return;
    }

    /* the options of direction u = order[k], stably sorted by the number of new points */
    {
        const int u = c->order[k];
        const int m = c->ncand[u];
        const int off = c->candoff[u];
        int newc[KAK82_MAXOPT], idx[KAK82_MAXOPT];
        int lim;
        for (j = 0; j < m; j++) {
            const uint32_t *pts = c->cpts + (size_t)(off + j) * (size_t)nt;
            int nw = 0;
            for (i = 0; i < nt; i++) {
                if (!(pts[i] & masks[i]))
                    nw += 1;
            }
            newc[j] = nw;
            idx[j] = j;
        }
        for (j = 1; j < m; j++) {
            const int id = idx[j];
            const int key = newc[id];
            p = j - 1;
            while (p >= 0 && newc[idx[p]] > key) {
                idx[p + 1] = idx[p];
                p -= 1;
            }
            idx[p + 1] = id;
        }
        lim = (newc[idx[0]] == 0) ? 1 : m;
        for (j = 0; j < lim; j++) {
            const int jj = idx[j];
            const uint32_t *pts = c->cpts + (size_t)(off + jj) * (size_t)nt;
            uint32_t nm[KAK82_MAXNT];
            int nc[KAK82_MAXNT];
            for (i = 0; i < nt; i++) {
                nm[i] = masks[i] | pts[i];
                nc[i] = cnts[i] + ((pts[i] & masks[i]) ? 0 : 1);
            }
            c->choice[u] = c->cx[off + jj];
            kak82_go(c, k + 1, nm, nc);
            if (c->status)
                return;
        }
    }
}

int kak82_version(void)
{
    return KAK82_VERSION;
}

int kak82_best(int n, int nt, int b, int budget,
               const int32_t *order, const int32_t *ncand, const int32_t *candoff,
               const uint32_t *cpts, const int32_t *cx, const uint32_t *F,
               const int32_t *prof, int nprof,
               int64_t nodes0, double t_end,
               int32_t *best_choice, uint32_t *best_masks, int64_t *out)
{
    kak82_ctx c;
    uint32_t m0[KAK82_MAXNT] = {0, 0, 0};
    int c0[KAK82_MAXNT] = {0, 0, 0};
    int u, i;

    out[0] = 0;
    out[1] = 0;
    out[2] = budget + 1;
    out[3] = 0;
    if (n < 1 || n > KAK82_MAXN || nt < 1 || nt > KAK82_MAXNT || nprof < 0)
        return 3;
    for (u = 0; u < n; u++) {
        if (ncand[u] < 1 || ncand[u] > KAK82_MAXOPT || order[u] < 0 || order[u] >= n
            || candoff[u] < 0)
            return 3;
    }
    c.n = n;
    c.nt = nt;
    c.b = b;
    c.order = order;
    c.ncand = ncand;
    c.candoff = candoff;
    c.cpts = cpts;
    c.cx = cx;
    c.F = F;
    c.prof = prof;
    c.nprof = nprof;
    c.nodes0 = nodes0;
    c.t_end = t_end;
    c.nodes = 0;
    c.cuts = 0;
    c.best = budget + 1;
    c.found = 0;
    c.status = 0;
    for (u = 0; u < n; u++) {
        c.choice[u] = -1;
        c.best_choice[u] = -1;
    }
    for (i = 0; i < KAK82_MAXNT; i++)
        c.best_masks[i] = 0;
    kak82_go(&c, 0, m0, c0);
    out[0] = c.nodes;
    out[1] = c.cuts;
    out[2] = c.best;
    out[3] = c.found;
    if (c.found) {
        for (u = 0; u < n; u++)
            best_choice[u] = c.best_choice[u];
        for (i = 0; i < nt; i++)
            best_masks[i] = c.best_masks[i];
    }
    return c.status;
}
