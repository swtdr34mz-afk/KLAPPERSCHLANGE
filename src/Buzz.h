/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
// BUZZ: what is loose under a bar. A Mexican marimba has a skin over a hole in every tube, a kalimba has shells and caps on a plate:
// they lie on the thing that swings and lift off as soon as it moves far enough, a rasp that follows every note and fades before it.
#pragma once
#include "../core/Math.h"
namespace ks {
class Buzz { struct Side { float a = 0, b = 0, env = 0, h1 = 0, h2 = 0, r1 = 0, r2 = 0, q1 = 0, q2 = 0, out = 0; } sd[2]; float fs = 48000, kLow = .1f, kEnv = 0, kHigh = 0, c1 = 0, c2 = 0, d1 = 0, d2 = 0, kTop = 0, amount = 0, tail = 0; Rng rn;
    static float coef(float f, float fs) { return 1 - std::exp(-2 * (float)core::PI * f / fs); }
public:
    void prepare(double rate) { fs = (float)rate; for (auto &s : sd) s = Side(); kLow = coef(1500, fs); kEnv = coef(9, fs); kHigh = coef(900, fs); kTop = coef(7500, fs); auto res = [&](float f, float bw, float &c, float &d) { const float r = std::exp(-(float)core::PI * bw / fs); c = 2 * r * std::cos(2 * (float)core::PI * f / fs); d = r * r; }; res(1850, 700, c1, d1); res(3700, 1500, c2, d2); amount = tail = 0; }
    bool busy() const { return tail > 1e-6f; }
    void run(float *L, float *R, int n, float how) { if (how < .001f && amount < .001f) { tail = 0; return; } const float dv = (how - amount) / (float)n; float most = 0; const float bend = 48000 / fs;
        for (int j = 0; j < n; j++) { amount += dv; for (int c = 0; c < 2; c++) { Side &s = sd[c]; const float x = c ? R[j] : L[j]; s.a += kLow * (x - s.a); s.b += kLow * (s.a - s.b); const float m = std::fabs(s.b); s.env += (m > s.env ? kEnv * 12 : kEnv) * (m - s.env);
                // it lies still until the bar swings wider than the gap; then it is thrown off once in every swing
                const float gapp = .0030f, over = s.b / (s.env * 1.5f + gapp) - .30f; float y = over > 0 ? over * over / (over + .12f) : 0; y *= s.env * (1 + .55f * (float)rn()); 
                s.h1 += kHigh * (y - s.h1); y -= s.h1; s.h2 += kHigh * (y - s.h2); y -= s.h2; const float p = y * .20f * bend + c1 * s.r1 - d1 * s.r2; s.r2 = s.r1; s.r1 = p; const float q = y * .34f * bend + c2 * s.q1 - d2 * s.q2; s.q2 = s.q1; s.q1 = q; s.out += kTop * (p + q + .5f * y - s.out);
                const float z = 3.4f * amount * s.out; most = std::max(most, std::fabs(z)); (c ? R[j] : L[j]) += z; } }
        tail = std::max(most, tail * .97f); amount = how; }
};
}
