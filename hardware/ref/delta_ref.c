/* Bit-exact C99 reference of the I-0002 operators: y = W x in integers.
 *
 *   delta_ref MODE THR REFRESH < vectors.txt > outputs.txt
 *
 * MODE is "dense" or "delta". For delta, THR is the integer threshold (1 is exact) and REFRESH the full recompute
 * period (0 for none). Input: n m T, then W (m rows of n int), then T frames of n int. Output: one line per step,
 * m integers, then a final line "macs <total>" counting executed multiply-accumulates.
 * All arithmetic is int32 for the accumulator, int16-range inputs, int8-range weights; no floating point.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: %s dense|delta THR REFRESH\n", argv[0]); return 2; }
    int delta = strcmp(argv[1], "delta") == 0;
    int thr = atoi(argv[2]), refresh = atoi(argv[3]);
    int n, m, T;
    if (scanf("%d %d %d", &n, &m, &T) != 3) return 2;
    int8_t *W = malloc((size_t)n * m);
    int32_t *x = malloc(sizeof(int32_t) * n), *xref = malloc(sizeof(int32_t) * n), *y = calloc(m, sizeof(int32_t));
    for (int k = 0; k < m; k++)
        for (int j = 0; j < n; j++) { int v; if (scanf("%d", &v) != 1) return 2; W[k * n + j] = (int8_t)v; }
    long long macs = 0;
    for (int t = 0; t < T; t++) {
        for (int j = 0; j < n; j++) if (scanf("%d", &x[j]) != 1) return 2;
        int full = !delta || t == 0 || (refresh && t % refresh == 0);
        if (full) {
            for (int k = 0; k < m; k++) {
                int32_t acc = 0;
                for (int j = 0; j < n; j++) acc += (int32_t)W[k * n + j] * x[j];
                y[k] = acc;
            }
            memcpy(xref, x, sizeof(int32_t) * n);
            macs += (long long)m * n;
        } else {
            for (int j = 0; j < n; j++) {
                int32_t d = x[j] - xref[j];
                if ((d < 0 ? -d : d) >= thr) {
                    for (int k = 0; k < m; k++) y[k] += (int32_t)W[k * n + j] * d;
                    xref[j] = x[j];
                    macs += m;
                }
            }
        }
        for (int k = 0; k < m; k++) printf("%d%c", y[k], k + 1 < m ? ' ' : '\n');
    }
    printf("macs %lld\n", macs);
    free(W); free(x); free(xref); free(y);
    return 0;
}
