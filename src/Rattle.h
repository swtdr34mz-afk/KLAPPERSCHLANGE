/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
// The snake's own instrument: hollow rings of horn that knock against each other while the tail shivers, some fifty times a second. Nothing is
// recorded: every swing lets a handful of tiny knocks fall into three soft resonances of dry horn, a little different on the left and on the right.
#pragma once
#include "../core/Math.h"
#include <algorithm>
#include <cmath>
namespace ks {
class Rattle {
    struct Res { float a1 = 0, a2 = 0, b = 0, y1 = 0, y2 = 0, x1 = 0, x2 = 0; void set(double f, double q, double fs) { const double r = std::exp(-PI * f / (q * fs)); a1 = (float)(2 * r * std::cos(2 * PI * f / fs)); a2 = (float)(-r * r); b = (float)((1 - r * r) * .5); } float run(float x) { const float y = b * (x - x2) + a1 * y1 + a2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; } };
    Res res[2][3]; double fs = 48000; float energy = 0, swing = 0, click = 0, decay = .99f, side = 1, soft[2]{}; Rng rn; float lo = .5f;
public:
    void prepare(double rate) { fs = rate; static const double F[3] = { 2500, 4600, 7300 }, Q[3] = { 2.6, 3.0, 2.2 }; for (int c = 0; c < 2; c++) for (int i = 0; i < 3; i++) { res[c][i] = Res(); res[c][i].set(F[i] * (c ? 1.045 : .97), Q[i], rate); } energy = swing = click = soft[0] = soft[1] = 0; decay = (float)std::exp(-1 / (.0040 * rate)); lo = (float)(1 - std::exp(-2 * PI * 9500 / rate)); }
    void startle(float v) { energy = std::max(energy, std::min(1.f, v)); }      // a hard stroke nearby
    bool on() const { return energy > .004f; }
    // want: how hard it is rolled (0 .. 1); it warms up in a tenth of a second and calms down in about half of one
    void render(float *l, float *r, int n, float want, float gain) {
        const float up = (float)(1 - std::exp(-n / (.07 * fs))), down = (float)std::exp(-n / (.30 * fs)); energy = want > energy ? energy + (want - energy) * up : std::max(want, energy * down); if (!on()) { energy = 0; return; }
        const float step = (float)((41 + 17 * energy) / fs), dense = (float)(2600 / fs), g = gain * std::pow(energy, 1.25f); static const float mix[3] = { .42f, 1.f, .80f };
        for (int i = 0; i < n; i++) { swing += step * (1 + .10f * (float)rn()); if (swing >= 1) { swing -= 1; side = -side; click = .72f + .28f * (float)rn(); } click *= decay; float x = 0; if ((float)(rn() * .5 + .5) < dense * (.10f + click) * 6) x = (.05f + click) * (float)rn() * 9;
            for (int c = 0; c < 2; c++) { const float in = x * (c == (side > 0) ? 1.f : .72f); float y = 0; for (int k = 0; k < 3; k++) y += mix[k] * res[c][k].run(in); y = y / (1 + 2.2f * std::fabs(y)); /* horn does not get louder than horn */ soft[c] += (y - soft[c]) * lo; (c ? r : l)[i] += soft[c] * g * (c ? 1.18f : .82f); } } }
};
}
