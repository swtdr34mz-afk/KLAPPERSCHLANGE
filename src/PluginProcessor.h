/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
#pragma once
#include <juce_audio_processors/juce_audio_processors.h>
#include <atomic>
#include "Kit.h"
#include "SwtdMidiLearn.h"
#include "SwtdTuning.h"

/* the parameters (their IDs never change after a release) */
namespace ksp {
enum Param { VOL, MALLET, PLACE, LIFE, ROLL, DAMP, CASSA, TIMPANI, TAIKO, GONG, HALL, SIZE, TAPE, RATTLE, SAG, BARS, WIDE, LEVEL, MOTOR, SPEED, BUZZ, NPARAM };
juce::String shownAs(int param, float value);      /* a value as the display and the host show it */
inline bool inSteps(int p) { return p == TAPE || p == SAG; }      /* off, light, medium, heavy: the two lamps */
inline bool chosen(int p) { return p == BARS || p == WIDE; }      /* one of a few words */
inline bool ofTheSound(int p) { return p != VOL && p != SAG && p != WIDE; }      /* the rest belongs to the player, not to a sound */
struct Def { const char *id, *name; float lo, hi, def, mid; const char *unit; };       /* mid: the value at the knob's middle */
inline const Def DEF[NPARAM] = {
    { "vol", "VOLUME", -30, 6, 0, -9, "dB" }, { "mallet", "MALLET", -1, 1, 0, 0, "" }, { "place", "PLACE", 0, 1, 0, 0.5f, "" }, { "life", "LIFE", 0, 2, 1, 1, "" }, { "roll", "ROLL", 5, 20, 11.5f, 11.5f, "/s" }, { "damp", "DAMP", 0, 1, 0, 0.5f, "" },
    { "cassa", "BASS DRUM", -40, 6, 0, -8, "mix" }, { "timpani", "TIMPANI", -40, 6, 0, -8, "mix" }, { "taiko", "TAIKO", -40, 6, 0, -8, "mix" }, { "gong", "GONG", -40, 6, 0, -8, "mix" },
    { "hall", "HALL", 0, 1, 0.5f, 0.5f, "" }, { "size", "SIZE", 0.6f, 9, 2.9f, 2.9f, "sec" }, { "tape", "TAPE", 0, 3, 0, 1.5f, "" },
    { "rattle", "RATTLE", 0, 1, 0, 0.5f, "" }, { "sag", "SAG", 0, 3, 1, 1.5f, "" },
    { "bars", "BARS", 0, 4, 1, 2, "" }, { "wide", "BARS ON ALL KEYS", 0, 1, 0, 0.5f, "" }, { "level", "LEVEL", -40, 6, 0, -8, "mix" }, { "motor", "MOTOR", 0, 1, 0.55f, 0.5f, "" }, { "speed", "SPEED", 1, 10, 4.6f, 4.6f, "/s" }, { "buzz", "BUZZ", 0, 1, 0, 0.5f, "" } };
inline const char *const GROUP[NPARAM] = { "output", "play", "play", "play", "play", "play", "drums", "drums", "drums", "drums", "room", "room", "output", "drums", "feel", "bars", "bars", "bars", "bars", "bars", "bars" };
struct Set { int p; float v; };
struct Preset { const char *name; std::vector<Set> set; };
/* INIT and three sounds to learn from; whatever is not named stands on its start value */
inline const std::vector<Preset> &presets()
{
    static const std::vector<Preset> p {
        { "INIT", {} },
        { "CANYON STORM", { { MALLET, 0.22f }, { LIFE, 1.2f }, { CASSA, 1.5f }, { TAIKO, 1 }, { GONG, 1 }, { HALL, 0.80f }, { SIZE, 5.2f }, { TAPE, 1 }, { RATTLE, 0.36f }, { BARS, 3 } } },
        { "DRY BONES", { { MALLET, 0.45f }, { PLACE, 0.22f }, { ROLL, 14 }, { DAMP, 0.38f }, { GONG, -4 }, { HALL, 0.10f }, { SIZE, 0.9f }, { TAPE, 1 }, { RATTLE, 0.55f }, { BARS, 1 }, { BUZZ, 0.42f } } },
        { "MOON RITUAL", { { MALLET, -0.65f }, { LIFE, 1.45f }, { ROLL, 9 }, { TAIKO, -3 }, { GONG, 2.5f }, { HALL, 0.72f }, { SIZE, 7.5f }, { BARS, 2 }, { MOTOR, 0.78f }, { SPEED, 3.2f } } } };
    return p;
}
}

class KlapperProcessor : public juce::AudioProcessor, public swtd::MidiLearnHost
{
public:
    swtd::MidiLearn midiLearn;
    swtd::MidiLearn &getMidiLearn() override { return midiLearn; }
    KlapperProcessor();
    void prepareToPlay(double sampleRate, int samplesPerBlock) override;
    void releaseResources() override {}
    bool isBusesLayoutSupported(const BusesLayout &layouts) const override;
    void processBlock(juce::AudioBuffer<float> &, juce::MidiBuffer &) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorEditor *createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return "KLAPPERSCHLANGE"; }
    bool acceptsMidi() const override { return true; }
    bool producesMidi() const override { return false; }
    bool isMidiEffect() const override { return false; }
    double getTailLengthSeconds() const override { return 20.0; }
    int getNumPrograms() override { return (int)ksp::presets().size(); }
    int getCurrentProgram() override { return program; }
    void setCurrentProgram(int index) override;
    const juce::String getProgramName(int index) override { return index >= 0 && index < getNumPrograms() ? ksp::presets()[(size_t)index].name : ""; }
    void changeProgramName(int, const juce::String &) override {}
    void getStateInformation(juce::MemoryBlock &) override;
    void setStateInformation(const void *, int) override;

    juce::RangedAudioParameter *param(int p) const { return params[p]; }
    float value(int p) const { return raw[p]->load(); }
    const ks::Kit &drums() const { return kit; }      /* for the panel: strokes, light, the roll */
    /* the mouse plays too: a key goes down (0..1), rolls, goes up */
    struct Touch { int kind = 0, key = 0; float v = 0, edge = 0; int bars = 0; };      /* bars: on which of the four, 0: a drum */
    void play(const Touch &t) { int a, na, b, nb; fifo.prepareToWrite(1, a, na, b, nb); if (na > 0) { queue[(size_t)a] = t; fifo.finishedWrite(1); } }
    juce::String userName() const { const juce::ScopedLock l(nameLock); return user; }      /* the player's own sound that is loaded, else empty */
    void setUserName(const juce::String &n) { const juce::ScopedLock l(nameLock); user = n; }
    double uiScale = 0.0; std::atomic<int> view { 0 };      /* which picture was open: the drums, the bars */
    std::atomic<int> program { 0 };
    juce::AudioProcessorValueTreeState apvts;
private:
    swtd::Tuning tuning;                                                /* M1CR0 or another MTS-ESP master sets the scale of the timpani */
    static juce::AudioProcessorValueTreeState::ParameterLayout layout();
    void handle(const juce::MidiMessage &);
    ks::Kit kit; ks::Settings settings() const;
    juce::RangedAudioParameter *params[ksp::NPARAM] {};
    std::atomic<float> *raw[ksp::NPARAM] {};
    juce::AbstractFifo fifo { 64 }; std::array<Touch, 64> queue; juce::CriticalSection nameLock; juce::String user;
    std::vector<float> L, R;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR(KlapperProcessor)
};
