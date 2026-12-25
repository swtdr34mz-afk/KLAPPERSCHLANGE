/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
// The player's place: which key strikes what, two hands that roll, the hand that stops a skin, the pedal of the timpani, and the
// way from the drums to the loudspeaker. The plugin and the tools play the same.
#pragma once
#include "Struck.h"
#include "Tape.h"
#include "Rattle.h"
#include "../core/Room.h"
#include "../core/Touch.h"
namespace ks {
constexpr int LOW = 36, KETTLES = 24, HIGH = LOW + KETTLES - 1; // two octaves of timpani in the middle, the big ones on both sides
enum { SEEN_CASSA = 5, SEEN_TAIKO, SEEN_GONG, SEEN };             // what the panel shows: five kettles, bass drum, taiko, gong
enum Group { G_CASSA, G_TIMP, G_TAIKO, G_GONG, GROUPS };
struct Settings { float mallet = 0, place = 0, life = 1, roll = 11.5f, damp = 0, level[GROUPS] = { 1, 1, 1, 1 }, hall = .5f, size = 2.9f, tape = 0, volume = 1; int sag = 1; float rattle = 0; };
inline int kettleOf(int key) { static const int from[5] = { 36, 41, 46, 51, 56 }; int k = 4; while (k > 0 && key < from[k]) k--; return k; }
inline int seenOf(int key) { if (key >= LOW && key <= HIGH) return kettleOf(key); static const int w[12] = { 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, -1, 7 }; return w[((key % 12) + 12) % 12]; }
class Kit {
    struct Voice { Struck s; float gain = 1, pan = 0; int group = 0, seen = 0; int key = -1; bool held = false, sleeps = true; double next = 0; int hand = 0; float v = .7f, edge = 0, hard = 0, press = 0; };
    std::unique_ptr<Voice[]> v{ new Voice[KETTLES + 3] }; double fs = 48000; Settings s; Rng rn; float wheel = 0, touch = 0, bendSemis = 0; bool pedal = false; float lv[GROUPS] = { 1, 1, 1, 1 }, vol = 1, hallNow = .5f;
    core::Sag sag; Tape tape; Rattle snake; float rat = 0; core::Stage stage; core::Reverb hall; core::Guard guard; float L[32], R[32];
    static constexpr float OUT = .58f; // a hard stroke alone stays 5 to 10 dB below full scale: room for the others and for a mix
    Voice &voice(int key) { if (key >= LOW && key <= HIGH) return v[key - LOW]; const int w = seenOf(key); return v[KETTLES + (w < SEEN_CASSA ? 0 : w - SEEN_CASSA)]; }
    void strike(Voice &x, float strength, float edge, float hard, bool rolling) { Stroke q; q.v = std::clamp(strength, .02f, 1.f); q.hard = std::clamp(s.mallet + hard, -1.f, 1.f); q.alive = s.life; q.edge = std::clamp(s.place + edge + (rolling && x.group != G_TIMP && x.group != G_GONG ? .7f : 0.f) + (x.hand ? .06f : 0.f), 0.f, 1.f); x.s.damp(0); x.s.hit(q); x.sleeps = false; hits[x.seen].fetch_add(1); power[x.seen] = q.v; if (s.rattle > 0 && !rolling) snake.startle(q.v * q.v * q.v * .8f); }
public:
    const float *tuned = nullptr; // a scale from outside (MTS-ESP): semitones for each key
    std::atomic<int> hits[SEEN]{}; std::atomic<float> power[SEEN]{}, glow[SEEN]{}, rolling{ 0 }; std::atomic<int> lastKey[5]{};
    int latency() const { return guard.n + Tape::LAG; } int sounding() const { int n = 0; for (int i = 0; i < KETTLES + 3; i++) n += !v[i].sleeps; return n; }
    void prepare(double rate, const Settings &q) { fs = rate; static const float GT[7] = { .098f, .095f, .095f, .092f, .086f, .082f, .080f };
        for (int k = 0; k < KETTLES; k++) { const int key = LOW + k; int best = 0; double d = 99; for (int t = 0; t < 7; t++) { const double x = std::fabs(12 * std::log2(hz(key) / measured::THING[t].note)); if (x < d) { d = x; best = t; } }
            Voice &x = v[k]; x.s.prepare(rate, measured::THING[best], (float)(12 * std::log2(hz(key) / measured::THING[best].note)), (unsigned)(key + 1)); x.gain = GT[best]; x.group = G_TIMP; x.seen = kettleOf(key); x.pan = -.26f + .52f * k / (KETTLES - 1); }
        static const float g3[3] = { .088f, .070f, .066f }, p3[3] = { 0, .14f, -.05f }; static const int gr[3] = { G_CASSA, G_TAIKO, G_GONG }; for (int i = 0; i < 3; i++) { Voice &x = v[KETTLES + i]; x.s.prepare(rate, measured::THING[7 + i], 0, 90u + (unsigned)i); x.gain = g3[i]; x.pan = p3[i]; x.group = gr[i]; x.seen = SEEN_CASSA + i; }
        for (int i = 0; i < KETTLES + 3; i++) { v[i].held = false; v[i].sleeps = true; v[i].press = 0; } wheel = touch = bendSemis = 0; pedal = false;
        snake.prepare(rate); rat = q.rattle; sag.prepare(rate); tape.prepare((float)rate); stage.prepare(rate, 18, 26, 11); hall.prepare(rate); guard.prepare(rate); set(q); for (int i = 0; i < GROUPS; i++) lv[i] = q.level[i]; vol = q.volume; hallNow = q.hall; for (int i = 0; i < 500; i++) hall.set(q.size, .30f); }
    void set(const Settings &q) { s = q; sag.set(q.sag / 3.f); tape.set(q.tape); hall.set(q.size, .30f); }
    // C D bass drum, C# its rim, D# with a hand on it; E F taiko, F# its rim; G A gong, G# stops it, B a hard mallet; A# stops everything
    void noteOn(int key, float vel, float atEdge = 0) { const int n = ((key % 12) + 12) % 12; const bool big = key < LOW || key > HIGH; if (big && n == 10) { stopAll(); return; }
        Voice &x = voice(key); if (big && n == 8) { x.held = false; x.s.damp(1); hits[x.seen].fetch_add(0); return; }
        float edge = atEdge, hard = 0; x.hand = 0; if (big) { if (n == 1) { edge += .85f; hard = .25f; } if (n == 2 || n == 5 || n == 9) x.hand = 1; if (n == 6) { edge += .8f; hard = .6f; } if (n == 11) hard = .8f; }
        else { if (!pedal) { /* as a player does: a new note stops the ones let go, the pedal keeps them */ for (int i = 0; i < KETTLES; i++) if (i != key - LOW && !v[i].sleeps && !v[i].held) v[i].s.damp(.30f); } lastKey[kettleOf(key)] = key; bendVoice(key - LOW); }
        x.key = key; x.held = true; x.v = vel; x.edge = edge; x.hard = hard; x.press = 0; x.next = gap(vel) * fs; strike(x, vel, edge, hard, false); if (big && n == 3) x.s.damp(.46f); }
    void noteOff(int key) { Voice &x = voice(key); if (x.key != key || !x.held) return; x.held = false; x.press = 0; if (!pedal && s.damp > .01f) x.s.damp(s.damp); }
    void press(int key, float p) { Voice &x = voice(key); if (x.held && x.key == key) x.press = p; }
    void pressAll(float p) { touch = p; } void roll(float w) { wheel = w; }
    void sustain(bool on) { if (pedal && !on && s.damp > .01f) for (int i = 0; i < KETTLES + 3; i++) if (!v[i].held && !v[i].sleeps) v[i].s.damp(s.damp); pedal = on; }
    void bend(float semis) { bendSemis = semis; } void bendVoice(int i) { v[i].s.bend((float)std::pow(2., (bendSemis + (tuned ? tuned[LOW + i] : 0.f)) / 12)); }
    void stopAll() { for (int i = 0; i < KETTLES + 3; i++) { v[i].held = false; v[i].press = 0; v[i].s.damp(1); } }
    double gap(float strength) const { return 1. / (s.roll * (.92 + .16 * strength)); }
    void render(float *l, float *r, int n) { while (n > 0) { const int N = std::min(n, 32); std::fill(L, L + N, 0.f); std::fill(R, R + N, 0.f); float most = 0;
            for (int i = 0; i < KETTLES + 3; i++) { Voice &x = v[i]; const float drive = x.held ? std::max({ wheel, touch, x.press }) : 0.f;
                if (drive > .025f) { most = std::max(most, drive); x.next -= N; if (x.next <= 0) { x.hand ^= 1; const float u = (x.group == G_GONG ? .62f : .84f) * std::pow(drive, .8f) * (float)(1 + .06 * s.life * rn()) * (x.hand ? .95f : 1.f); strike(x, u, x.edge, x.hard - (x.group == G_GONG ? .3f : 0.f), true); x.next += gap(drive) * fs * (1 + .10 * s.life * rn()); if (x.next < 0) x.next = 0; } }
                if (x.sleeps) continue; if (i < KETTLES) bendVoice(i); const float g = x.gain * lv[x.group]; x.s.render(L, R, N, g * std::min(1.f, 1 - x.pan), g * std::min(1.f, 1 + x.pan)); if (!x.s.on()) x.sleeps = true; }
            rolling = most; if (s.rattle > 0 || rat > .001f) { snake.render(L, R, N, std::pow(most, .7f), .62f * rat * rat); rat += (s.rattle - rat) * (float)(1 - std::exp(-N / (.02 * fs))); } const float k = (float)(1 - std::exp(-N / (.02 * fs))); for (int i = 0; i < GROUPS; i++) lv[i] += (s.level[i] - lv[i]) * k; const float dv = (s.volume - vol) * k / N, dh = (s.hall - hallNow) * k / N;
            for (int j = 0; j < N; j++) { vol += dv; hallNow += dh; float a = L[j], b = R[j]; sag.run(a, b); tape.run(a, b); const float x[2] = { a, b }; float e[2], in[2], y[2]; stage.run(x, e); for (int c = 0; c < 2; c++) in[c] = x[c] * .5f + e[c] * .6f; hall.run(in, y);
                float z[2]; for (int c = 0; c < 2; c++) z[c] = (x[c] + .9f * hallNow * e[c] + .40f * hallNow * y[c]) * vol * OUT; const float m = std::max(std::fabs(z[0]), std::fabs(z[1]));
                if (!(m < 1e6f)) { hall.reset(); stage.prepare(fs, 18, 26, 11); guard.reset(); tape.prepare((float)fs); tape.set(s.tape); for (int i = 0; i < KETTLES + 3; i++) v[i].s.reset(); l[j] = r[j] = 0; continue; } guard.run(z, m); l[j] = z[0]; r[j] = z[1]; }
            l += N; r += N; n -= N; }
        float t[SEEN]{}; for (int i = 0; i < KETTLES + 3; i++) if (!v[i].sleeps) t[v[i].seen] = std::max(t[v[i].seen], v[i].s.level()); for (int i = 0; i < SEEN; i++) glow[i] = t[i]; }
};
}
