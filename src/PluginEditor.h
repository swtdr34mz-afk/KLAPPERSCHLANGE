/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
/* Close up: five kettles, bass drum, taiko and gong run out of the picture, below lies the rim of a huge kettle whose tuning screws are the knobs.
 * A drum that is struck glows through its hide and lights what stands around it, the hide trembles, the gong swings, the rattle shakes while you roll.
 * All of it is one rendered picture (tools/design), this code mixes the light and turns the screws.
 */
#pragma once
#include "PluginProcessor.h"
#include "Pictures.h"
#include "SwtdKofi.h"
#include "SwtdHelp.h"
#include "SwtdWelcome.h"
#include "SectionZoom.h"

namespace ks_ui {
/* where things are in the picture (tools/design/macro.py): the huge kettle's rim, 27 units of 100 across, seen from 40 degrees above */
namespace place {
constexpr float FLAT = 0.76604f, RISE = 64.279f;      /* what the tilt leaves of a depth, what it makes of a height */
inline float rim(float x) { const float u = (x - 750.0f) / 2700.0f; return 702.0f + 2700.0f * FLAT * (1.0f - std::sqrt(1.0f - u * u)); }
inline float lean(float x) { return -std::asin((x - 750.0f) / 2700.0f); }
inline juce::Point<float> on(float x, float height) { return { x, rim(x) - RISE * height }; }      /* above the middle of the hoop */
juce::Path screw(float x);      /* the outline of the knob there */
}
class Panel;
class Control : public juce::Component      /* a tuning screw: its picture is in the scene, this draws the inlay that shows where it stands */
{
public:
    Control(Panel &p, int param, float x);
    void paint(juce::Graphics &) override;
    bool hitTest(int, int) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseDrag(const juce::MouseEvent &) override;
    void mouseUp(const juce::MouseEvent &) override;
    void mouseDoubleClick(const juce::MouseEvent &) override;
    void mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &) override;
    void mouseEnter(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    const int param; const float x; float drawn = -1; bool fits(bool bars) const;      /* is it one of this picture's screws? */
private:
    Panel &panel; juce::Path body; juce::Point<float> cap; float start = 0; bool open = false;
};
class Pearl : public juce::Component        /* a lamp of dark glass, lit from within */
{
public:
    Pearl(Panel &p, int param, int value, juce::Point<int> at, juce::Rectangle<int> area);
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    bool on() const; void tick(float dt);
    const int param, value;
private:
    Panel &panel; const juce::Point<int> centre; float glow = -1, shown = -1;
};
class Scene : public juce::Component       /* the whole picture: the drums, their light, the gong that swings, the rattle, the screws */
{
public:
    explicit Scene(Panel &);
    void paint(juce::Graphics &) override;
    void mouseMove(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseDrag(const juce::MouseEvent &) override;
    void mouseUp(const juce::MouseEvent &) override;
    void step(float dt);
    void fit(int w, int h);
    int who(juce::Point<float>) const;       /* the drum there (ks::SEEN_...), -1: none */
    float edgeAt(int drum, juce::Point<float>) const;       /* 0 in the middle, 1 at the hoop */
    float light(int i) const { return glow[i]; } bool still() const;
    static juce::Rectangle<int> around(int knob);
    void keys(bool open) { map = open; repaint(); } bool showsKeys() const { return map; }
    static juce::Rectangle<int> tab() { return { 371, 892, 80, 27 }; }
    float rattleNow() const { return shake; }
private:
    struct Pic { juce::Image im; juce::Rectangle<float> at; };
    void draw(juce::Graphics &, const Pic &, float opacity) const; void plates(juce::Graphics &); void touch(int kind, float v);
    Panel &panel; juce::Path outline[ks::SEEN]; juce::Point<float> middle[ks::SEEN]; std::vector<Pic> pic; int LIGHT = 0, BENT = 0, SWING = 0, GLOW = 0, RATTLE = 0;
    float glow[ks::SEEN + 1] {}, shown[ks::SEEN + 1] {}, bent[ks::SEEN] {}, bentShown[ks::SEEN] {}, phase[ks::SEEN] {}, angle = 0, speed = 0, angleShown = 0, shake = 0, shiver = 0, shakeShown = 0; int seen[ks::SEEN] {}; bool map = false, tabOver = false; int hover = -1, held = -1, heldKey = 0; float heldFor = 0, press = 0, heldEdge = 0; int downY = 0; bool rolls = false; juce::Random rnd { 7 };
};
/* the second picture: marimba, vibraphone, tubular bells, kalimba. A bar that is struck glows along its grain and trembles, a bell swings, the disc turns in the vibraphone's tube */
class Bench : public juce::Component
{
public:
    explicit Bench(Panel &);
    void paint(juce::Graphics &) override;
    void mouseMove(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseDrag(const juce::MouseEvent &) override;
    void mouseUp(const juce::MouseEvent &) override;
    void step(float dt);
    void fit(int w, int h); double made() const { return size; }
    struct Bar { int kind = 0, note = 0; bool operator==(const Bar &o) const { return kind == o.kind && note == o.note; } };      /* kind: ks::Bars, 0: none */
    Bar who(juce::Point<float>) const; int plateAt(juce::Point<float>) const;      /* the brass plate there: 1..4, else 0 */
    juce::Point<float> middle(int kind, int note) const { return centre[kind - 1][note]; }
    void choose(int kind);      /* this one lies on the keys from C3 up; the one that lies there already: none */
    void keys(bool open) { map = open; repaint(); } bool showsKeys() const { return map; } bool still() const;
    static juce::Rectangle<int> wide() { return { 610, 522, 280, 32 }; }
private:
    struct Pic { juce::Image im; juce::Rectangle<float> at; juce::Image ember; };      /* ember: the same light when it dies down, red instead of yellow */
    void draw(juce::Graphics &, const Pic &, float opacity) const; void plates(juce::Graphics &); void touch(int kind, float v) const;
    Panel &panel; std::vector<Pic> pic; int LIGHT = 0, PUSH = 0, SWAY = 0, DISC = 0, RATTLE = 0; double size = 0;
    juce::Path outline[4][12], strip[12]; juce::Point<float> centre[4][12]; float glow[4][12] {}, shown[4][12] {}, bent[4][12] {}, bentShown[4][12] {}, phase = 0, swing[12] {}, speed[12] {}, swingShown[12] {}, lamp[4] {}, lampShown[4] {}, turnShown = -1, shakeShown = 0; int seen[4][12] {};
    bool map = false, tabOver = false; Bar hover, held; int heldKey = 0, downY = 0, overPlate = 0; float heldFor = 0, press = 0;
};
class Views : public juce::Component       /* DRUMS | BARS, burnt into the hide */
{
public:
    explicit Views(Panel &p) : panel(p) { setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle("DRUMS | BARS"); }
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
    void mouseMove(const juce::MouseEvent &) override;
    void mouseExit(const juce::MouseEvent &) override { over = -1; repaint(); }
    bool hitTest(int x, int y) override;
    static juce::Rectangle<int> box(int i) { return { i == 0 ? 664 : 756, 833, 80, 27 }; }
private:
    Panel &panel; int over = -1;
};
class Screen : public juce::Component      /* the sounds: back, the name, SAVE, on */
{
public:
    explicit Screen(Panel &p) : panel(p) {}
    void paint(juce::Graphics &) override;
    void mouseDown(const juce::MouseEvent &) override;
private:
    Panel &panel;
};
class Help : public swtd::HelpButton
{
public:
    using swtd::HelpButton::HelpButton;
    void paint(juce::Graphics &) override;
};
class Panel : public juce::Component, private juce::Timer
{
public:
    static constexpr int W = 1500, H = 960;
    explicit Panel(KlapperProcessor &);
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colour(0xff0b0806)); }
    void step(int dir);
    void askName(); void menu(); void done(bool keep); bool asking() const { return entry.isVisible(); } juce::String line() const;
    juce::String at(juce::Point<int>) const;
    juce::String soundName() const { const auto u = proc.userName(); return u.isNotEmpty() ? u : proc.getProgramName(proc.program); }
    void fit(double scale, double near = 0);     /* near: the size under a section zoom, 0: none */
    static std::vector<szoom::Section> sections();
    void show(int p); void say(const juce::String &t, double ms = 1300);
    void tick(float dt);
    KlapperProcessor &proc;
    juce::OwnedArray<Control> controls; juce::OwnedArray<Pearl> pearls;
    Scene window; Bench bench; Views views; Screen screen;
    void view(int which); int view() const { return bars ? 1 : 0; }      /* 0 the drums, 1 the bars */
    void front(juce::Graphics &, bool lit, bool open);      /* what both pictures have in front: screws, brass, KEYS */
    swtd::KofiButton kofi; Help help { "klapperschlange" };
    struct Look { juce::Image all, screws[3]; double px = 0; };      /* the picture, made for one size; the screws at the three other places within a tooth of their knurl */
    const Look &look() const { const int v = view(); return zoomed && closer[v].px > 0 ? closer[v] : plain[v]; }
    juce::Image tag;  juce::Typeface::Ptr face;
private:
    static void make(Look &, double s, bool bars);
    Look plain[2], closer[2]; bool zoomed = false, bars = false; double lastScale = 0, lastNear = 0;
    void timerCallback() override;
    juce::TextEditor entry; int shown = -1; juce::String seen, note; double noteEnd = 0, last = 0;
};
}
class KlapperEditor : public juce::AudioProcessorEditor, private juce::Timer
{
public:
    explicit KlapperEditor(KlapperProcessor &);
    ~KlapperEditor() override;
    void paint(juce::Graphics &g) override { g.fillAll(juce::Colour(0xff0b0a0a)); }
    void resized() override;
    void sharp() { stopTimer(); timerCallback(); timerCallback(); }
    ks_ui::Panel panel;
    szoom::Driver zoom;                      /* (after the panel: gone before it) */
    juce::Component *welcomeCard() const { return card.get(); }
private:
    void timerCallback() override;
    std::unique_ptr<swtd::Tips> tips; std::unique_ptr<swtd::ValueEntry> values; std::unique_ptr<welcome::Card> card;
    double wanted() const;
    KlapperProcessor &proc; bool ready = false; double nearBefore = 0;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(KlapperEditor)
};
