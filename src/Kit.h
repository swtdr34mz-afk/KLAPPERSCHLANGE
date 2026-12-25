/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
// The player's place: which key strikes what, two hands that roll, the hand that stops a skin, the pedal of the timpani, and the
// way from the drums to the loudspeaker. The plugin and the tools play the same.
#pragma once
#include "Struck.h"
#include "Tape.h"
#include "Rattle.h"
#include "Buzz.h"
#include "../core/Room.h"
#include "../core/Touch.h"
namespace ks {
constexpr int LOW = 36, KETTLES = 24, HIGH = LOW + KETTLES - 1; // two octaves of timpani in the middle, the big ones on both sides
enum { SEEN_CASSA = 5, SEEN_TAIKO, SEEN_GONG, SEEN };             // what the panel shows: five kettles, bass drum, taiko, gong
enum Group { G_CASSA, G_TIMP, G_TAIKO, G_GONG, GROUPS };
enum Bars { NO_BARS, MARIMBA, VIBES, TUBES, KALIMBA, BARS };       // what lies on the keys from C3 up: nothing (the big drums again) or one of these
constexpr int SPLIT = 60, BAR_LOW[BARS] = { 0, 41, 53, 60, 53 }, BAR_HIGH[BARS] = { 0, 100, 91, 80, 93 }; // as far as each one reaches, a key beyond that sounds the octave next to it
inline int barKey(int bars, int key) { while (key < BAR_LOW[bars]) key += 12; while (key > BAR_HIGH[bars]) key -= 12; return key; }
struct Settings { float mallet = 0, place = 0, life = 1, roll = 11.5f, damp = 0, level[GROUPS] = { 1, 1, 1, 1 }, hall = .5f, size = 2.9f, tape = 0, volume = 1; int sag = 1; float rattle = 0; int bars = NO_BARS; bool wide = false; float barLevel = 1, motor = .6f, speed = 5, buzz = 0; };
inline int kettleOf(int key) { static const int from[5] = { 36, 41, 46, 51, 56 }; int k = 4; while (k > 0 && key < from[k]) k--; return k; }
inline int seenOf(int key) { if (key >= LOW && key <= HIGH) return kettleOf(key); static const int w[12] = { 5, 5, 5, 5, 6, 6, 6, 7, 7, 7, -1, 7 }; return w[((key % 12) + 12) % 12]; }
class Kit {
    struct Voice { Struck s; float gain = 1, pan = 0; int group = 0, seen = 0; int key = -1; bool held = false, sleeps = true; double next = 0; int hand = 0; float v = .7f, edge = 0, hard = 0, press = 0; };
    std::unique_ptr<Voice[]> v{ new Voice[KETTLES + 3] }; double fs = 48000; Settings s; Rng rn; float wheel = 0, touch = 0, bendSemis = 0; bool pedal = false; float lv[GROUPS] = { 1, 1, 1, 1 }, vol = 1, hallNow = .5f;
    struct Bar { Struck s; float gain = 1, pan = 0, press = 0, v = .7f; int kind = 1, key = 0, played = -1, hand = 0; bool held = false, sleeps = true; double next = 0; }; std::vector<std::unique_ptr<Bar>> bar; int barAt[BARS + 1]{}; float barLv = 1, buzzLv = 0; Buzz buzz;
    Bar &barOf(int kind, int key) { return *bar[(size_t)(barAt[kind] + barKey(kind, key) - BAR_LOW[kind])]; }
    bool onBars(int key) const { return s.bars != NO_BARS && (s.wide || key >= SPLIT); }
    void tuneBar(Bar &x) { x.s.bend((float)std::pow(2., (bendSemis * .4 + (tuned && x.played >= 0 ? tuned[x.played] : 0.f)) / 12)); }
    void letGo(Bar &x) { const float own = x.kind == VIBES ? .42f : x.kind == TUBES ? .24f : 0.f, how = std::max(own, s.damp); if (how > .01f) x.s.damp(how); } // the felt of a vibraphone and of the bells comes back with the key, wood and tongues ring out
    void strikeBar(Bar &x, float strength, bool rolling) { Stroke q; q.v = std::clamp(strength, .02f, 1.f); q.hard = std::clamp(s.mallet, -1.f, 1.f); q.alive = s.life; q.edge = std::clamp(s.place + (x.hand ? .05f : 0.f), 0.f, 1.f); x.s.damp(0); x.s.hit(q); x.sleeps = false; barHits[x.kind][x.key % 12].fetch_add(1); if (s.rattle > 0 && !rolling) snake.startle(q.v * q.v * q.v * .5f); }
    void barOn(int key, float vel) { Bar &x = barOf(s.bars, key); if (x.kind == VIBES) x.s.discs(s.motor, s.speed, (x.key - 53) * .013f); x.played = key; tuneBar(x); x.held = true; x.hand = 0; x.v = vel; x.press = 0; x.next = gap(vel) * fs; lastOct[x.kind] = key / 12; strikeBar(x, vel, false); }
    core::Sag sag; Tape tape; Rattle snake; float rat = 0; double shaft = 0; core::Stage stage; core::Reverb hall; core::Guard guard; float L[32], R[32];
    static constexpr float OUT = .58f; // a hard stroke alone stays 5 to 10 dB below full scale: room for the others and for a mix
    Voice &voice(int key) { if (key >= LOW && key <= HIGH) return v[key - LOW]; const int w = seenOf(key); return v[KETTLES + (w < SEEN_CASSA ? 0 : w - SEEN_CASSA)]; }
    void strike(Voice &x, float strength, float edge, float hard, bool rolling) { Stroke q; q.v = std::clamp(strength, .02f, 1.f); q.hard = std::clamp(s.mallet + hard, -1.f, 1.f); q.alive = s.life; q.edge = std::clamp(s.place + edge + (rolling && x.group != G_TIMP && x.group != G_GONG ? .7f : 0.f) + (x.hand ? .06f : 0.f), 0.f, 1.f); x.s.damp(0); x.s.hit(q); x.sleeps = false; hits[x.seen].fetch_add(1); power[x.seen] = q.v; if (s.rattle > 0 && !rolling) snake.startle(q.v * q.v * q.v * .8f); }
public:
    const float *tuned = nullptr; // a scale from outside (MTS-ESP): semitones for each key
    std::atomic<int> hits[SEEN]{}; std::atomic<float> power[SEEN]{}, glow[SEEN]{}, rolling{ 0 }; std::atomic<int> lastKey[5]{}; std::atomic<int> barHits[BARS][12]{}, lastOct[BARS]{}; std::atomic<float> barGlow[BARS][12]{}, turn{ 0 }; // the panel shows one octave of each: a bar for every C, one for every C#...
    int latency() const { return guard.n + Tape::LAG; } int sounding() const { int n = 0; for (int i = 0; i < KETTLES + 3; i++) n += !v[i].sleeps; for (auto &x : bar) n += !x->sleeps; return n; }
    void prepare(double rate, const Settings &q) { fs = rate; static const float GT[7] = { .098f, .095f, .095f, .092f, .086f, .082f, .080f };
        for (int k = 0; k < KETTLES; k++) { const int key = LOW + k; int best = 0; double d = 99; for (int t = 0; t < 7; t++) { const double x = std::fabs(12 * std::log2(hz(key) / measured::THING[t].note)); if (x < d) { d = x; best = t; } }
            Voice &x = v[k]; x.s.prepare(rate, measured::THING[best], (float)(12 * std::log2(hz(key) / measured::THING[best].note)), (unsigned)(key + 1)); x.gain = GT[best]; x.group = G_TIMP; x.seen = kettleOf(key); x.pan = -.26f + .52f * k / (KETTLES - 1); }
        static const float g3[3] = { .088f, .070f, .066f }, p3[3] = { 0, .14f, -.05f }; static const int gr[3] = { G_CASSA, G_TAIKO, G_GONG }; for (int i = 0; i < 3; i++) { Voice &x = v[KETTLES + i]; x.s.prepare(rate, measured::THING[7 + i], 0, 90u + (unsigned)i); x.gain = g3[i]; x.pan = p3[i]; x.group = gr[i]; x.seen = SEEN_CASSA + i; }
        if (bar.empty()) for (int k = 1; k < BARS; k++) { barAt[k] = (int)bar.size(); for (int key = BAR_LOW[k]; key <= BAR_HIGH[k]; key++) { auto x = std::make_unique<Bar>(); x->kind = k; x->key = key; bar.push_back(std::move(x)); } }
        for (auto &q2 : bar) { Bar &x = *q2; static const float GB[BARS] = { 0, .138f, .180f, .162f, .126f }; const int from = mallets::FIRST[x.kind - 1], to = mallets::FIRST[x.kind]; int best = from; double d = 99; for (int t = from; t < to; t++) { const double u = std::fabs(12 * std::log2(hz(x.key) / mallets::THING[t].note)); if (u < d) { d = u; best = t; } }
            x.s.prepare(rate, mallets::THING[best], (float)(12 * std::log2(hz(x.key) / mallets::THING[best].note)), (unsigned)(x.kind * 200 + x.key)); x.gain = GB[x.kind]; x.pan = std::clamp((x.key - 67) / 62.f, -.42f, .42f) * (x.kind == KALIMBA ? .6f : 1.f); x.held = false; x.sleeps = true; x.press = 0; x.played = -1; }
        barLv = q.barLevel; buzzLv = q.buzz; buzz.prepare(rate);
        for (int i = 0; i < KETTLES + 3; i++) { v[i].held = false; v[i].sleeps = true; v[i].press = 0; } wheel = touch = bendSemis = 0; pedal = false;
        snake.prepare(rate); rat = q.rattle; sag.prepare(rate); tape.prepare((float)rate); stage.prepare(rate, 18, 26, 11); hall.prepare(rate); guard.prepare(rate); set(q); for (int i = 0; i < GROUPS; i++) lv[i] = q.level[i]; vol = q.volume; hallNow = q.hall; for (int i = 0; i < 500; i++) hall.set(q.size, .30f); }
    void set(const Settings &q) { if (q.bars != s.bars || q.wide != s.wide) for (auto &x : bar) if (x->held) { x->held = false; if (!pedal) letGo(*x); } /* another one lies there now: what still rings may ring out */ s = q; sag.set(q.sag / 3.f); tape.set(q.tape); hall.set(q.size, .30f); }
    // C D bass drum, C# its rim, D# with a hand on it; E F taiko, F# its rim; G A gong, G# stops it, B a hard mallet; A# stops everything
    void noteOn(int key, float vel, float atEdge = 0) { if (onBars(key)) { barOn(key, vel); return; } drumOn(key, vel, atEdge); }
    void drumOn(int key, float vel, float atEdge = 0) { const int n = ((key % 12) + 12) % 12; const bool big = key < LOW || key > HIGH; if (big && n == 10) { stopAll(); return; }
        Voice &x = voice(key); if (big && n == 8) { x.held = false; x.s.damp(1); hits[x.seen].fetch_add(0); return; }
        float edge = atEdge, hard = 0; x.hand = 0; if (big) { if (n == 1) { edge += .85f; hard = .25f; } if (n == 2 || n == 5 || n == 9) x.hand = 1; if (n == 6) { edge += .8f; hard = .6f; } if (n == 11) hard = .8f; }
        else { if (!pedal) { /* as a player does: a new note stops the ones let go, the pedal keeps them */ for (int i = 0; i < KETTLES; i++) if (i != key - LOW && !v[i].sleeps && !v[i].held) v[i].s.damp(.30f); } lastKey[kettleOf(key)] = key; bendVoice(key - LOW); }
        x.key = key; x.held = true; x.v = vel; x.edge = edge; x.hard = hard; x.press = 0; x.next = gap(vel) * fs; strike(x, vel, edge, hard, false); if (big && n == 3) x.s.damp(.46f); }
    void barClick(int kind, int key, float vel) { const int was = s.bars; s.bars = kind; barOn(key, vel); s.bars = was; } // the mouse on one of the four
    void barOff(int kind, int key) { Bar &x = barOf(kind, key); if (!x.held || x.played != key) return; x.held = false; x.press = 0; if (!pedal) letGo(x); }
    void barPress(int kind, int key, float p) { Bar &x = barOf(kind, key); if (x.held) x.press = p; }
    void noteOff(int key) { for (int k = 1; k < BARS; k++) barOff(k, key); Voice &x = voice(key); if (x.key != key || !x.held) return; x.held = false; x.press = 0; if (!pedal && s.damp > .01f) x.s.damp(s.damp); }
    void press(int key, float p) { if (onBars(key)) { barPress(s.bars, key, p); return; } Voice &x = voice(key); if (x.held && x.key == key) x.press = p; }
    void pressAll(float p) { touch = p; } void roll(float w) { wheel = w; }
    void sustain(bool on) { if (pedal && !on && s.damp > .01f) for (int i = 0; i < KETTLES + 3; i++) if (!v[i].held && !v[i].sleeps) v[i].s.damp(s.damp); if (pedal && !on) for (auto &x : bar) if (!x->held && !x->sleeps) letGo(*x); pedal = on; }
    void bend(float semis) { bendSemis = semis; } void bendVoice(int i) { v[i].s.bend((float)std::pow(2., (bendSemis + (tuned ? tuned[LOW + i] : 0.f)) / 12)); }
    void stopAll() { for (int i = 0; i < KETTLES + 3; i++) { v[i].held = false; v[i].press = 0; v[i].s.damp(1); } for (auto &x : bar) { x->held = false; x->press = 0; x->s.damp(1); } }
    double gap(float strength) const { return 1. / (s.roll * (.92 + .16 * strength)); }
    void render(float *l, float *r, int n) { while (n > 0) { const int N = std::min(n, 32); std::fill(L, L + N, 0.f); std::fill(R, R + N, 0.f); float most = 0;
            for (int i = 0; i < KETTLES + 3; i++) { Voice &x = v[i]; const float drive = x.held ? std::max({ wheel, touch, x.press }) : 0.f;
                if (drive > .025f) { most = std::max(most, drive); x.next -= N; if (x.next <= 0) { x.hand ^= 1; const float u = (x.group == G_GONG ? .62f : .84f) * std::pow(drive, .8f) * (float)(1 + .06 * s.life * rn()) * (x.hand ? .95f : 1.f); strike(x, u, x.edge, x.hard - (x.group == G_GONG ? .3f : 0.f), true); x.next += gap(drive) * fs * (1 + .10 * s.life * rn()); if (x.next < 0) x.next = 0; } }
                if (x.sleeps) continue; if (i < KETTLES) bendVoice(i); const float g = x.gain * lv[x.group]; x.s.render(L, R, N, g * std::min(1.f, 1 - x.pan), g * std::min(1.f, 1 + x.pan)); if (!x.s.on()) x.sleeps = true; }
            /* the bars on a bus of their own: the membranes under them buzz along */
            float bl[32]{}, br[32]{}; bool any = false; for (auto &q2 : bar) { Bar &x = *q2; if (x.sleeps && !x.held) continue; const float drive = x.held ? std::max({ wheel, touch, x.press }) : 0.f;
                if (drive > .025f) { most = std::max(most, drive); x.next -= N; if (x.next <= 0) { x.hand ^= 1; strikeBar(x, .84f * std::pow(drive, .8f) * (float)(1 + .06 * s.life * rn()) * (x.hand ? .95f : 1.f), true); x.next += gap(drive) * fs * (1 + .10 * s.life * rn()); if (x.next < 0) x.next = 0; } }
                if (x.sleeps) continue; any = true; tuneBar(x); if (x.kind == VIBES) x.s.discs(s.motor, s.speed, (x.key - 53) * .013f); x.s.render(bl, br, N, x.gain * std::min(1.f, 1 - x.pan), x.gain * std::min(1.f, 1 + x.pan)); if (!x.s.on()) x.sleeps = true; }
            if (any || buzz.busy()) { const float kb = (float)(1 - std::exp(-N / (.02 * fs))); const float d0 = (s.barLevel - barLv) * kb / N; buzzLv += (s.buzz - buzzLv) * kb; buzz.run(bl, br, N, buzzLv); for (int j = 0; j < N; j++) { barLv += d0; L[j] += bl[j] * barLv; R[j] += br[j] * barLv; } } else { barLv = s.barLevel; buzzLv = s.buzz; }
            shaft += N * s.speed / fs * (s.motor > .01f ? 1 : 0); shaft -= std::floor(shaft); turn = (float)shaft;
            rolling = most; if (s.rattle > 0 || rat > .001f) { snake.render(L, R, N, std::pow(most, .7f), .62f * rat * rat); rat += (s.rattle - rat) * (float)(1 - std::exp(-N / (.02 * fs))); } const float k = (float)(1 - std::exp(-N / (.02 * fs))); for (int i = 0; i < GROUPS; i++) lv[i] += (s.level[i] - lv[i]) * k; const float dv = (s.volume - vol) * k / N, dh = (s.hall - hallNow) * k / N;
            for (int j = 0; j < N; j++) { vol += dv; hallNow += dh; float a = L[j], b = R[j]; sag.run(a, b); tape.run(a, b); const float x[2] = { a, b }; float e[2], in[2], y[2]; stage.run(x, e); for (int c = 0; c < 2; c++) in[c] = x[c] * .5f + e[c] * .6f; hall.run(in, y);
                float z[2]; for (int c = 0; c < 2; c++) z[c] = (x[c] + .9f * hallNow * e[c] + .40f * hallNow * y[c]) * vol * OUT; const float m = std::max(std::fabs(z[0]), std::fabs(z[1]));
                if (!(m < 1e6f)) { hall.reset(); stage.prepare(fs, 18, 26, 11); guard.reset(); tape.prepare((float)fs); tape.set(s.tape); for (int i = 0; i < KETTLES + 3; i++) v[i].s.reset(); for (auto &x : bar) x->s.reset(); buzz.prepare(fs); l[j] = r[j] = 0; continue; } guard.run(z, m); l[j] = z[0]; r[j] = z[1]; }
            l += N; r += N; n -= N; }
        float t[SEEN]{}; for (int i = 0; i < KETTLES + 3; i++) if (!v[i].sleeps) t[v[i].seen] = std::max(t[v[i].seen], v[i].s.level()); for (int i = 0; i < SEEN; i++) glow[i] = t[i];
        float b[BARS][12]{}; for (auto &x : bar) if (!x->sleeps) b[x->kind][x->key % 12] = std::max(b[x->kind][x->key % 12], x->s.level()); for (int k = 1; k < BARS; k++) for (int i = 0; i < 12; i++) barGlow[k][i] = b[k][i]; }
};
}
