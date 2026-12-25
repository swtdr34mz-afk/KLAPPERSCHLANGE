/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
// A thing that is struck: one drum, one gong. It is a set of resonances that go on ringing when the next stroke comes, so a roll is
// one skin that keeps moving and never the same sound twice. A hard stroke tightens the skin: everything starts sharp and sinks.
// The numbers were measured (Measured.h); what is played is calculated here. No recordings.
#pragma once
#include <atomic>
#include <memory>
#include <string>
#include "../core/Math.h"
namespace ks {
using namespace core;
#include "Measured.h"
#include "Mallets.h"
struct Stroke { float v = .7f;      // strength 0..1
    float hard = 0;                 // the mallet: -1 soft felt .. +1 wood, the colour of a softer or harder stroke at the same loudness
    float alive = 1;                // how much one stroke differs from the next
    float edge = 0; };              // 0 where it was measured, 1 at the rim: less ground, more of the second tone (rolls)
constexpr int BLK = 16;
class Struck { const measured::Thing *m = nullptr; double fs = 48000; int n = 0, live = 0; bool awake = false;
    float warm = 0, fresh = 0; std::vector<float> low; // strokes that came before: a skin in motion, the shell and the floor with it, rumbles on longer than one that was at rest
    std::vector<float> wave; bool bar = false; float motor = 0, motorTo = 0, turnL = 0, turnR = 0; double angle = 0; // the discs in the tubes of a vibraphone open and close: only the ground tone swells
    std::vector<float> c, s, loss, freq, lr, li, rr, ri, grip; // turn per sample, left and right state, what a resting mallet takes away
    std::vector<float> C16, S16, pl, pm, pr, ps; int coming = 0, steps = 1; // a stroke on its way in: it swells over a few blocks, nothing ever jumps
    float lv = 0, bendNow = 1, bendTo = 1, tight = 0, tightKeep = 0, tune = 1, choke = 0, chokeTo = 0; Rng rn; double quiet = 0;
    static constexpr int RING = 64; float buf[2][RING]{}; long made = 0; double pos = 0; // calculated evenly, read a little faster while the skin is tight
    // the upper half of the gong: the low tones feed the high ones
    struct Fed { int first, count; double p[5], late[5], in[5], drop[5], swell[5], pass[5]; }; std::vector<Fed> fed; static constexpr int PER = 24; // resonances per band and loss
    void block() { float L[BLK]{}, R[BLK]{}; const float dt = (float)(BLK / fs);
        for (size_t b = 0; b < fed.size(); b++) { auto &q = fed[b]; double p = 0; for (int e = 0; e < 5; e++) { q.in[e] += (q.p[e] - q.late[e] - q.in[e]) * q.pass[e]; p += q.in[e]; q.p[e] *= q.drop[e]; q.late[e] *= q.swell[e]; } if (p < 1e-16) continue; const float a = (float)std::sqrt(p * dt); for (int i = q.first; i < q.first + q.count; i++) { const size_t k = (size_t)i; lr[k] += a * g(); li[k] += a * g(); rr[k] += a * g(); ri[k] += a * g(); } }
        if (coming > 0) { const float at = (steps - coming + .5f) / steps; coming--; const F4 part((1 - std::cos(2 * (float)PI * at)) / steps); /* comes and goes softly */ for (int v = 0; v < n; v += 4) { const size_t o = (size_t)v; F4 a = F4::load(&pl[o]), b = F4::load(&pm[o]), x = F4::load(&pr[o]), y = F4::load(&ps[o]); (F4::load(&lr[o]) + a * part).store(&lr[o]); (F4::load(&li[o]) + b * part).store(&li[o]); (F4::load(&rr[o]) + x * part).store(&rr[o]); (F4::load(&ri[o]) + y * part).store(&ri[o]);
                const F4 C = F4::load(&C16[o]), S = F4::load(&S16[o]); (a * C - b * S).store(&pl[o]); (a * S + b * C).store(&pm[o]); (x * C - y * S).store(&pr[o]); (x * S + y * C).store(&ps[o]); } if (!coming) for (auto *q : { &pl, &pm, &pr, &ps }) std::fill(q->begin(), q->end(), 0.f); }
        const bool press = choke > 1e-3f; if (choke > 1e-3f) for (auto &q : fed) for (int e = 0; e < 5; e++) { const double k = std::exp(-40. * choke * dt); q.p[e] *= k; q.late[e] *= k; q.in[e] *= k; } choke += (chokeTo - choke) * dt * 60; warm *= (float)std::exp(-dt * (.9 + 14 * choke)); const float keep = choke > 1e-3f ? 0 : warm / (.45f + warm);
        float nextL = turnL, nextR = turnR; if (firm > 0) { motor += (motorTo - motor) * dt * 4; angle += dt * speed; if (angle > 1) angle -= 1; auto shut = [&](double q) { return motor * (float)(.5 - .5 * std::cos(2 * PI * q)); }; nextL = shut(angle + phase); nextR = shut(angle + phase + .06); }
        for (int v = 0; v < live; v += 4) { const size_t o = (size_t)v; F4 a = F4::load(&lr[o]), b = F4::load(&li[o]), x = F4::load(&rr[o]), y = F4::load(&ri[o]); const F4 C = F4::load(&c[o]), S = F4::load(&s[o]);
            if (press) { const F4 q = F4(1.f) / (F4(1.f) + F4::load(&grip[o]) * F4(3 * choke * std::sqrt(choke) * dt)); a = a * q; b = b * q; x = x * q; y = y * q; }
            if (keep > .01f) { const F4 q = F4(1.f) + F4::load(&low[o]) * F4(keep); a = a * q; b = b * q; x = x * q; y = y * q; }
            if (motor > .001f && v < firm) { const F4 u = F4::load(&wave[o]); F4 gl = F4(1.f) - u * F4(turnL), gr = F4(1.f) - u * F4(turnR); const F4 dl = u * F4((turnL - nextL) / BLK), dr = u * F4((turnR - nextR) / BLK); for (int j = 0; j < BLK; j++) { sumL[j] = sumL[j] + a * gl; sumR[j] = sumR[j] + x * gr; gl = gl + dl; gr = gr + dr; F4 t = a * C - b * S; b = a * S + b * C; a = t; t = x * C - y * S; y = x * S + y * C; x = t; } }
            else for (int j = 0; j < BLK; j++) { sumL[j] = sumL[j] + a; sumR[j] = sumR[j] + x; F4 t = a * C - b * S; b = a * S + b * C; a = t; t = x * C - y * S; y = x * S + y * C; x = t; }
            a.store(&lr[o]); b.store(&li[o]); x.store(&rr[o]); y.store(&ri[o]); }
        turnL = nextL; turnR = nextR; float e = 0; for (int j = 0; j < BLK; j++) { L[j] = sum(sumL[j]); R[j] = sum(sumR[j]); sumL[j] = sumR[j] = F4(0.f); e = std::max(e, std::fabs(L[j]) + std::fabs(R[j])); buf[0][(made + j) & (RING - 1)] = L[j]; buf[1][(made + j) & (RING - 1)] = R[j]; }
        made += BLK; age += dt; while (fed.empty() && live > 4 && (loss[(size_t)live - 4] * age > 9.5)) live -= 4; // the short ones are gone (82 dB down): sorted, the longest first
        lv = std::max(e, lv * (float)std::exp(-9. * dt)); quiet = e < 2e-5f ? quiet + dt : 0; if (quiet > .3) { awake = false; lv = 0; } }
    F4 sumL[BLK], sumR[BLK]; double age = 0, speed = 5, phase = 0; int firm = 0; // up to which resonance the discs reach
    float g() { return (float)((rn() + rn() + rn())); } // close to a bell curve, variance 1
public:
    float level() const { return awake ? lv : 0; } bool on() const { return awake; }
    void bend(float ratio) { bendTo = ratio; if (!awake) bendNow = ratio; } // the pedal of a kettle drum, a scale from outside
    void prepare(double rate, const measured::Thing &t, float semis = 0, unsigned serial = 1) { m = &t; fs = rate; rn.s = 77 + 911 * serial; tune = (float)std::pow(2., semis / 12); fed.clear();
        std::vector<std::pair<double, double>> all; for (int i = 0; i < t.modes; i++) all.push_back({ t.line[i * 2], t.line[i * 2 + 1] });
        const std::string kind = std::string(t.name).substr(0, 4); const bool gong = kind == "gong"; bar = kind == "mar_" || kind == "vib_" || kind == "tub_" || kind == "kal_"; firm = 0; if (gong) for (int b = 0; b < measured::BANDS; b++) { const auto &B = measured::BAND[b]; for (int cl = 0; cl < 3; cl++) for (int i = 0; i < PER; i++) all.push_back({ std::sqrt(B.lo * B.hi) * std::pow(B.hi / B.lo, .5 * ((2 * i + 1.) / PER - 1 + rn())) , B.loss[cl] * (1 + .25 * rn()) }); /* they reach into the neighbouring bands, no edges */ }
        // sorted by loss so that the bank can shrink; order[] remembers who is who
        order.resize(all.size()); for (size_t i = 0; i < all.size(); i++) order[i] = (int)i; if (!gong) std::stable_sort(order.begin(), order.end(), [&](int a, int b) { return all[(size_t)a].second < all[(size_t)b].second; });
        n = (int)((all.size() + 3) / 4 * 4); for (auto *v : { &c, &s, &loss, &freq, &wave, &low, &lr, &li, &rr, &ri, &grip, &C16, &S16, &pl, &pm, &pr, &ps }) v->assign((size_t)n, 0.f); for (auto &l : loss) l = 1e6f;
        const double dt0 = BLK / fs; for (size_t k = 0; k < order.size(); k++) { const auto &a = all[(size_t)order[k]]; const double f = a.first * tune; if (f > rate * .45) { c[k] = s[k] = 0; freq[k] = 0; continue; } const double r = std::exp(-a.second / fs), w = 2 * PI * f / fs; c[k] = (float)(r * std::cos(w)); s[k] = (float)(r * std::sin(w)); { const double r16 = std::pow(r, BLK); C16[k] = (float)(r16 * std::cos(w * BLK)); S16[k] = (float)(r16 * std::sin(w * BLK)); } loss[k] = (float)a.second; freq[k] = (float)f; grip[k] = (float)(6 + 70 * std::min(1.5, f / 900)); if (kind == "vib_" && std::fabs(std::log(f / (t.note * tune))) < .09) { wave[k] = 1; firm = (int)k + 1; } low[k] = bar ? 0 : (float)((gong ? .20 : .62) * a.second * dt0 / (1 + (f / 420) * (f / 420))); }
        steps = std::max(2, (int)std::lround((gong ? .018 : bar ? .0006 : .0014) * fs / BLK)); if (gong) for (int b = 0; b < measured::BANDS * 3; b++) { Fed q; q.first = t.modes + b * PER; q.count = PER; for (int e = 0; e < 5; e++) { q.p[e] = q.late[e] = q.in[e] = 0; q.pass[e] = 1 - std::exp(-measured::RISE[e] * BLK / fs); q.swell[e] = std::exp(-(measured::FEED[e] + measured::RISE[e]) * BLK / fs); q.drop[e] = std::exp(-measured::FEED[e] * BLK / fs); } fed.push_back(q); }
        reset(); }
    void reset() { for (auto *v : { &lr, &li, &rr, &ri, &pl, &pm, &pr, &ps }) std::fill(v->begin(), v->end(), 0.f); coming = 0; std::memset(buf, 0, sizeof buf); for (int j = 0; j < BLK; j++) sumL[j] = sumR[j] = F4(0.f); lv = 0; made = 8; pos = 4; tight = choke = chokeTo = 0; warm = fresh = 0; awake = false; live = n; for (auto &q : fed) for (int e = 0; e < 5; e++) q.p[e] = q.late[e] = q.in[e] = 0; }
    void discs(float depth, float turns, float at = 0) { motorTo = depth; speed = turns; phase = at; if (!awake) motor = depth; } // vibraphone: how far they close, swells per second, where this one stands on the shaft
    void damp(float how) { chokeTo = how; } // a hand on it
    void hit(const Stroke &q) { const auto &t = *m; const float v = std::clamp(q.v, .01f, 1.f); const bool again = awake; if (!awake) { reset(); }
        // which colour: between two measured strengths
        const float at = std::clamp(v * (1 + .10f * q.alive * (float)rn()) + .33f * q.hard, 0.f, 1.f); int hi = 1; while (hi < t.strengths - 1 && at > t.at[hi]) hi++; const int lo = hi - 1; const float w = std::clamp((at - t.at[lo]) / (t.at[hi] - t.at[lo]), 0.f, 1.f);
        const float loud = std::pow(10.f, ((bar ? -27.f : -33.f) * std::pow(1 - v, 1.12f) + .5f * q.alive * (float)rn()) / 20);
        // no stroke lands where the last one did: a mix of two measured ones, and a gentle bend over the whole range (a steep one would tick: the first moment lives from neighbours that cancel out)
        const float ground = t.note; const float ma = .5f + .75f * q.alive * (float)rn(), mb = .5f + .75f * q.alive * (float)rn(); float ph[4], am[4]; for (int i = 0; i < 4; i++) { ph[i] = (float)(PI * rn()); am[i] = q.alive * (.55f + .2f * i) * (float)rn(); }
        auto bend = [&](float f) { const float o = std::log2(std::max(f, 30.f) / 100); float d = 0; for (int i = 0; i < 4; i++) d += am[i] * std::sin(o * (.35f + .3f * i) + ph[i]); const float u = std::log2(std::max(f, 20.f) / ground), rim = bar ? q.edge * (3.5f - 12.5f * std::exp(-u * u * 9)) : q.edge * (-7 * std::exp(-u * u * 9) + 5 * std::exp(-(u - .95f) * (u - .95f) * 9)); return std::pow(10.f, (d * (.65f + .04f * std::max(0.f, o)) + rim) / 20); };
        const float sl = t.scale[lo], sh = t.scale[hi];
        if (bar) for (size_t k = 0; k < order.size(); k++) { const int i = order[k]; if (i >= t.modes || freq[k] == 0) continue; const short *a = t.amp + (size_t)((i * t.strengths + lo) * 4), *b = a + 4; const float G = loud * bend(freq[k]), x = G * sl * (1 - w), y = G * sh * w; pl[k] += x * a[0] + y * b[0]; pm[k] += x * a[1] + y * b[1]; pr[k] += x * a[2] + y * b[2]; ps[k] += x * a[3] + y * b[3]; }
        else for (size_t k = 0; k < order.size(); k++) { const int i = order[k]; if (i >= t.modes || freq[k] == 0) continue; const short *A = t.amp + (size_t)(i * t.strengths * 8), *a = A + lo * 8, *b = A + hi * 8; const float G = loud * bend(freq[k]); float z[4];
            for (int sd = 0; sd < 2; sd++) { const float ar = sl * (a[sd * 2] * (1 - ma) + a[4 + sd * 2] * ma), ai = sl * (a[sd * 2 + 1] * (1 - ma) + a[4 + sd * 2 + 1] * ma), br = sh * (b[sd * 2] * (1 - mb) + b[4 + sd * 2] * mb), bi = sh * (b[sd * 2 + 1] * (1 - mb) + b[4 + sd * 2 + 1] * mb);
                z[sd * 2] = ar + (br - ar) * w; z[sd * 2 + 1] = ai + (bi - ai) * w; }
            pl[k] += G * z[0]; pm[k] += G * z[1]; pr[k] += G * z[2]; ps[k] += G * z[3]; }
        for (size_t b = 0; b < fed.size(); b++) { const auto &B = measured::BAND[b / 3]; const int cl = (int)(b % 3); const double G = loud * bend(std::sqrt(B.lo * B.hi)) * (1 + .45 * warm / (.8 + warm)); /* a gong that already roars gives its highs away sooner */ auto mix = [&](int j) { const double x = std::pow(B.power[lo][j], .25), y = std::pow(B.power[hi][j], .25); return std::pow(x + (y - x) * w, 4) * G * G; };
            const double p0 = mix(cl) / PER; const float a = (float)std::sqrt(p0); for (int i = fed[b].first; i < fed[b].first + PER; i++) { const size_t k = (size_t)i; pl[k] += a * g(); pm[k] += a * g(); pr[k] += a * g(); ps[k] += a * g(); } for (int e = 0; e < 5; e++) { const double x = mix(3 + cl * 5 + e) / PER; fed[b].p[e] += x; fed[b].late[e] += x; } }
        const float gl = (t.glide[lo] + (t.glide[hi] - t.glide[lo]) * w) * std::pow(std::min(1.f, v / std::max(.05f, at)), 1.5f), ta = t.tau[lo] + (t.tau[hi] - t.tau[lo]) * w; tight = std::sqrt(tight * tight + gl * gl); tight = std::min(tight, .11f); tightKeep = (float)std::exp(-BLK / fs / ta);
        // a stroke on something that still moves adds to it: where the two would cancel out, the new one carries on the old motion instead (the change comes in with the stroke, nothing jumps)
        if (again && bar) for (int i = 0; i < n; i++) { const size_t k = (size_t)i; auto ease = [](float a, float b, float &x, float &y) { const float old = a * a + b * b, e = x * x + y * y; if (old > e && e > 1e-20f) { const float q = 1 / (1 + .30f * (std::sqrt(old / e) - 1)); x *= q; y *= q; } }; ease(lr[k], li[k], pl[k], pm[k]); ease(rr[k], ri[k], pr[k], ps[k]); } // a bar that swings wide already gains less: it grows, it does not run away
        if (again) for (int i = 0; i < n; i++) { const size_t k = (size_t)i; auto join = [](float a, float b, float &x, float &y) { const float e = x * x + y * y, d = a * x + b * y; if (d < 0 && e > 1e-20f) { const float u = std::min(-d / e, 4.f); x += u * x; y += u * y; } }; join(lr[k], li[k], pl[k], pm[k]); join(rr[k], ri[k], pr[k], ps[k]); }
        warm = std::min(1.6f, warm + fresh); fresh = .55f * v * v;
        coming = steps; live = n; age = 0; awake = true; quiet = 0; }
    void render(float *L, float *R, int N, float gain = 1, float gainR = -1) { if (!awake) return; if (gainR < 0) gainR = gain;
        for (int j = 0; j < N; j++) { while (made - (long)pos < 4) { block(); tight *= tightKeep; } const long i = (long)pos; const float f = (float)(pos - i); auto rd = [&](int ch) { const float *b = buf[ch]; const float x0 = b[(i - 1) & (RING - 1)], x1 = b[i & (RING - 1)], x2 = b[(i + 1) & (RING - 1)], x3 = b[(i + 2) & (RING - 1)]; return x1 + f * (.5f * (x2 - x0) + f * (x0 - 2.5f * x1 + 2 * x2 - .5f * x3 + f * (1.5f * (x1 - x2) + .5f * (x3 - x0)))); };
            L[j] += gain * rd(0); R[j] += gainR * rd(1); bendNow += (bendTo - bendNow) * .0015f; pos += (1 + tight) * bendNow; } if (made > (1L << 28)) { const long q = (made - RING) / RING * RING; made -= q; pos -= (double)q; } }
private: std::vector<int> order;
};
}
