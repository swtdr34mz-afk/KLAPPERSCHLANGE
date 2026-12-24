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
    const int param; const float x; float drawn = -1;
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
private:
    struct Pic { juce::Image im; juce::Rectangle<float> at; };
    void draw(juce::Graphics &, const Pic &, float opacity) const; void plates(juce::Graphics &); void touch(int kind, float v);
    Panel &panel; juce::Path outline[ks::SEEN]; juce::Point<float> middle[ks::SEEN]; std::vector<Pic> pic; int LIGHT = 0, BENT = 0, SWING = 0, GLOW = 0, RATTLE = 0;
    float glow[ks::SEEN + 1] {}, shown[ks::SEEN + 1] {}, bent[ks::SEEN] {}, bentShown[ks::SEEN] {}, phase[ks::SEEN] {}, angle = 0, speed = 0, angleShown = 0, shake = 0, shiver = 0, shakeShown = 0; int seen[ks::SEEN] {}; bool map = false, tabOver = false; int hover = -1, held = -1, heldKey = 0; float heldFor = 0, press = 0, heldEdge = 0; int downY = 0; bool rolls = false; juce::Random rnd { 7 };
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
    Scene window; Screen screen;
    swtd::KofiButton kofi; Help help { "klapperschlange" };
    struct Look { juce::Image all, screws[3]; double px = 0; };      /* the picture, made for one size; the screws at the three other places within a tooth of their knurl */
    const Look &look() const { return zoomed && closer.px > 0 ? closer : plain; }
    juce::Image tag;  juce::Typeface::Ptr face;
private:
    static void make(Look &, double s);
    Look plain, closer; bool zoomed = false;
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
