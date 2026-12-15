/* SPDX-License-Identifier: Apache-2.0 */
/* Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com) */
/* Made with AI agents working in MV2's name. Not yet checked by a human mathematician. */
/*
 * k81: the depth-first search of k79/route7.py (leaves7.dfs + leaves7.bounds) written again
 * in C, statement for statement.  Nothing else of the search is here: the first-slice orbits,
 * the second slices, the option lists, the orders, the admissible profiles and the allowed
 * vectors are all computed by the unchanged Python and passed in as flat arrays.
 *
 * One node of the search (route7.py, dfs):
 *     deadline.step()                      -> nodes += 1; every 2048 steps look at the clock
 *     v = bounds(k, S, cnt)                -> greedy per-slice lower bounds, at least b
 *     if sum(v) > budget: return
 *     if not dominated(sorted(v), profiles): cuts += 1; return
 *     if positional and not dominated_pos(v, allowed): pos_cuts += 1; return
 *     if k == n: yield tuple(S); return    -> one leaf written to the buffer
 *     options of direction order[k], stably sorted by how many new points they add;
 *     if the first adds none, only that one; recurse.
 *
 * Return value (status): 0 finished, 1 out of time, 2 leaf buffer full, 3 sizes not supported.
 * out[0] = nodes, out[1] = cuts, out[2] = pos_cuts, out[3] = leaves written.
 *
 * Build: gcc -O2 -fPIC -shared -o libkak81.so kak81.c
 */
#if !defined(_WIN32)
#define _POSIX_C_SOURCE 200809L
#endif
#include <stddef.h>
#include <stdint.h>
#include <time.h>

#define KAK81_MAXN 32
#define KAK81_MAXNT 3
#define KAK81_MAXOPT 32
#define KAK81_VERSION 1

typedef struct {
    int n, nt, b, budget;
    const int32_t *order;     /* [n]  direction at depth k */
    const int32_t *pos;       /* [n]  depth of direction u */
    const int32_t *nopt;      /* [n]  number of options of direction u */
    const int32_t *optoff;    /* [n]  index of the first option of direction u */
    const uint32_t *opt;      /* option j of direction u, slice i: opt[(optoff[u] + j) * nt + i] */
    const uint32_t *U;        /* U[i * n + u]: union of the options of u in slice i */
    const int32_t *scan;      /* scan[i * n + j]: j-th direction in the scan order of slice i */
    const int32_t *prof;      /* prof[p * nt + i]: admissible profile p, ascending */
    int nprof;
    const int32_t *allow;     /* allow[w * nt + i]: allowed per-position vector w */
    int nallow;
    int positional;
    int64_t steps0;
    double t_end;
    uint32_t *leaves;
    int64_t leafcap;
    int64_t nodes, cuts, pos_cuts, nleaves;
    int status;
} kak81_ctx;

static double kak81_now(void)
{
    struct timespec ts;
#if defined(_WIN32)
    timespec_get(&ts, TIME_UTC);
#else
    clock_gettime(CLOCK_REALTIME, &ts);
#endif
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

static void kak81_node(kak81_ctx *c, int k, const uint32_t *S, const int *cnt)
{
    const int n = c->n, nt = c->nt, b = c->b;
    int v[KAK81_MAXNT], sv[KAK81_MAXNT];
    int i, j, p, sum = 0, ok;

    /* deadline.step() */
    c->nodes += 1;
    if (((c->steps0 + c->nodes) % 2048) == 0 && kak81_now() > c->t_end) {
        c->status = 1;
        return;
    }

    /* v = bounds(k, S, cnt) */
    for (i = 0; i < nt; i++) {
        const uint32_t Si = S[i];
        const uint32_t *Ui = c->U + (size_t)i * (size_t)n;
        const int32_t *sc = c->scan + (size_t)i * (size_t)n;
        uint32_t used = 0;
        int cc = 0, x;
        for (j = 0; j < n; j++) {
            const int u = sc[j];
            uint32_t f;
            if (c->pos[u] < k)
                continue;
            f = Ui[u];
            if ((f & Si) || (f & used))
                continue;
            used |= f;
            cc += 1;
        }
        x = cnt[i] + cc;
        v[i] = x > b ? x : b;
        sum += v[i];
    }
    if (sum > c->budget)
        return;

    /* dominated(sorted(v), profiles) */
    for (i = 0; i < nt; i++)
        sv[i] = v[i];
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

    /* positional and not dominated_pos(v, allowed) */
    if (c->positional) {
        ok = 0;
        for (p = 0; p < c->nallow && !ok; p++) {
            const int32_t *w = c->allow + (size_t)p * (size_t)nt;
            ok = 1;
            for (i = 0; i < nt; i++) {
                if (v[i] > w[i]) {
                    ok = 0;
                    break;
                }
            }
        }
        if (!ok) {
            c->pos_cuts += 1;
            return;
        }
    }

    /* a leaf */
    if (k == n) {
        if (c->nleaves >= c->leafcap) {
            c->status = 2;
            return;
        }
        for (i = 0; i < nt; i++)
            c->leaves[(size_t)c->nleaves * (size_t)nt + (size_t)i] = S[i];
        c->nleaves += 1;
        return;
    }

    /* the options of direction order[k], stably sorted by the number of new points */
    {
        const int u = c->order[k];
        const int m = c->nopt[u];
        const uint32_t *ob = c->opt + (size_t)c->optoff[u] * (size_t)nt;
        int newc[KAK81_MAXOPT], idx[KAK81_MAXOPT];
        int lim;
        for (j = 0; j < m; j++) {
            int nw = 0;
            for (i = 0; i < nt; i++) {
                if (!(ob[(size_t)j * (size_t)nt + (size_t)i] & S[i]))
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
            const uint32_t *o = ob + (size_t)idx[j] * (size_t)nt;
            uint32_t S2[KAK81_MAXNT];
            int cnt2[KAK81_MAXNT];
            for (i = 0; i < nt; i++) {
                cnt2[i] = cnt[i] + ((o[i] & S[i]) ? 0 : 1);
                S2[i] = S[i] | o[i];
            }
            kak81_node(c, k + 1, S2, cnt2);
            if (c->status)
                return;
        }
    }
}

int kak81_version(void)
{
    return KAK81_VERSION;
}

int kak81_dfs(int n, int nt, int b, int budget,
              const int32_t *order, const int32_t *pos,
              const int32_t *nopt, const int32_t *optoff, const uint32_t *opt,
              const uint32_t *U, const int32_t *scan,
              const int32_t *prof, int nprof,
              const int32_t *allow, int nallow, int positional,
              int64_t steps0, double t_end,
              uint32_t *leaves, int64_t leafcap, int64_t *out)
{
    kak81_ctx c;
    uint32_t S0[KAK81_MAXNT] = {0, 0, 0};
    int cnt0[KAK81_MAXNT] = {0, 0, 0};
    int u;

    out[0] = out[1] = out[2] = out[3] = 0;
    if (n < 1 || n > KAK81_MAXN || nt < 1 || nt > KAK81_MAXNT || nprof < 0 || nallow < 0
        || leafcap < 0)
        return 3;
    for (u = 0; u < n; u++) {
        if (nopt[u] < 1 || nopt[u] > KAK81_MAXOPT || order[u] < 0 || order[u] >= n
            || pos[u] < 0 || pos[u] >= n)
            return 3;
    }
    c.n = n;
    c.nt = nt;
    c.b = b;
    c.budget = budget;
    c.order = order;
    c.pos = pos;
    c.nopt = nopt;
    c.optoff = optoff;
    c.opt = opt;
    c.U = U;
    c.scan = scan;
    c.prof = prof;
    c.nprof = nprof;
    c.allow = allow;
    c.nallow = nallow;
    c.positional = positional ? 1 : 0;
    c.steps0 = steps0;
    c.t_end = t_end;
    c.leaves = leaves;
    c.leafcap = leafcap;
    c.nodes = c.cuts = c.pos_cuts = c.nleaves = 0;
    c.status = 0;
    kak81_node(&c, 0, S0, cnt0);
    out[0] = c.nodes;
    out[1] = c.cuts;
    out[2] = c.pos_cuts;
    out[3] = c.nleaves;
    return c.status;
}
