// gcc -O3 -march=native -ffast-math -shared -fPIC -o modal_c.so modal_c.c -lm
#include <math.h>
#define B 512
// c[k] = sum y[n] * conj(z_k^n)
void corr(const double *y, long N, int K, const double *loss, const double *w, double *re, double *im) {
    for (int k = 0; k < K; k++) { double sr = 0, si = 0; double c = cos(w[k]), s = -sin(w[k]), d = exp(-loss[k]); double a[8], b[8], C = 1, S = 0; for (int i = 0; i < 8; i++) { a[i] = C; b[i] = S; double t = (C * c - S * s) * d; S = (C * s + S * c) * d; C = t; } double AR[8] = {0}, AI[8] = {0};
        for (long n = 0; n + 8 <= N; n += 8) { for (int i = 0; i < 8; i++) { AR[i] += y[n + i] * a[i]; AI[i] += y[n + i] * b[i]; double t = a[i] * C - b[i] * S; b[i] = a[i] * S + b[i] * C; a[i] = t; } if ((n & 1023) == 0 && loss[k] * n > 40) break; }
        for (int i = 0; i < 8; i++) { sr += AR[i]; si += AI[i]; } re[k] = sr; im[k] = si; } }
// y[n] += Re(sum a_k z_k^n)
void synth(double *y, long N, int K, const double *loss, const double *w, const double *ar, const double *ai) {
    for (int k = 0; k < K; k++) { double c = cos(w[k]), s = sin(w[k]), d = exp(-loss[k]); double a[8], b[8], x = ar[k], z = ai[k], C = 1, S = 0; for (int i = 0; i < 8; i++) { a[i] = x; b[i] = z; double t = (x * c - z * s) * d; z = (x * s + z * c) * d; x = t; t = (C * c - S * s) * d; S = (C * s + S * c) * d; C = t; }
        for (long n = 0; n + 8 <= N; n += 8) { for (int i = 0; i < 8; i++) { y[n + i] += a[i]; double t = a[i] * C - b[i] * S; b[i] = a[i] * S + b[i] * C; a[i] = t; } if ((n & 1023) == 0 && loss[k] * n > 40) break; } } }
