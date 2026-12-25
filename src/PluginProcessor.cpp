/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
#include "WindowSize.h"
#include "PluginProcessor.h"
#include "PluginEditor.h"
using namespace ksp;

juce::String ksp::shownAs(int param, float v)
{
    auto &d = DEF[param];
    if (inSteps(param)) { const char *n[] = { "OFF", "LIGHT", "MEDIUM", "HEAVY" }; return n[juce::jlimit(0, 3, juce::roundToInt(v))]; }
    if (param == BARS) { const char *n[] = { "OFF", "MARIMBA", "VIBRAPHONE", "TUBULAR BELLS", "KALIMBA" }; return n[juce::jlimit(0, 4, juce::roundToInt(v))]; }
    if (param == WIDE) return v > 0.5f ? "ON" : "OFF";
    const juce::String u(d.unit);
    if (u == "mix" && v < -39.5f) return "OFF";
    if (u == "dB" || u == "mix") return (v > 0.05f ? "+" : "") + juce::String(std::abs(v) < 0.05f ? 0.0f : v, 1) + " dB";
    if (u == "sec") return juce::String(v, 1) + " s";
    if (u == "/s") return juce::String(v, 1) + " / s";
    const int pc = juce::roundToInt(v * 100); return (d.lo < 0 && pc > 0 ? "+" : "") + juce::String(pc);
}
juce::AudioProcessorValueTreeState::ParameterLayout KlapperProcessor::layout()
{
    juce::AudioProcessorValueTreeState::ParameterLayout l;
    for (int p = 0; p < NPARAM; p++) {
        auto &d = DEF[p];
        const juce::ParameterID id { d.id, 1 };
        const juce::String name = juce::String(GROUP[p]) + " " + juce::String(d.name).toLowerCase();
        if (inSteps(p)) { l.add(std::make_unique<juce::AudioParameterChoice>(id, name, juce::StringArray { "off", "light", "medium", "heavy" }, (int)d.def)); continue; }
        if (p == BARS) { l.add(std::make_unique<juce::AudioParameterChoice>(id, "bars from C3 up", juce::StringArray { "off", "marimba", "vibraphone", "tubular bells", "kalimba" }, (int)d.def)); continue; }
        if (p == WIDE) { l.add(std::make_unique<juce::AudioParameterBool>(id, "bars on all keys", false)); continue; }
        juce::NormalisableRange<float> r(d.lo, d.hi);
        r.setSkewForCentre(d.mid);
        l.add(std::make_unique<juce::AudioParameterFloat>(id, name, r, d.def, juce::AudioParameterFloatAttributes()
            .withStringFromValueFunction([p](float v, int) { return shownAs(p, v); })
            .withValueFromStringFunction([p](const juce::String &t) { if (t.trim().equalsIgnoreCase("off")) return DEF[p].lo; const float v = t.getFloatValue(); return juce::String(DEF[p].unit).isEmpty() ? v * 0.01f : v; })));
    }
    return l;
}
KlapperProcessor::KlapperProcessor()
    : AudioProcessor(BusesProperties().withOutput("Output", juce::AudioChannelSet::stereo(), true)), apvts(*this, nullptr, "KLAPPERSCHLANGE", layout())
{
    for (int p = 0; p < NPARAM; p++) { params[p] = apvts.getParameter(DEF[p].id); raw[p] = apvts.getRawParameterValue(DEF[p].id); }
    if (const int k = juce::jlimit(0, 3, winsize::kept("sag", (int)DEF[SAG].def)); k != (int)DEF[SAG].def) params[SAG]->setValueNotifyingHost((float)k / 3.0f);
}
bool KlapperProcessor::isBusesLayoutSupported(const BusesLayout &l) const
{
    auto o = l.getMainOutputChannelSet();
    return o == juce::AudioChannelSet::mono() || o == juce::AudioChannelSet::stereo();
}
ks::Settings KlapperProcessor::settings() const
{
    ks::Settings s; s.mallet = value(MALLET); s.place = value(PLACE); s.life = value(LIFE); s.roll = value(ROLL); s.damp = value(DAMP);
    for (int i = 0; i < ks::GROUPS; i++) { static const int from[] = { CASSA, TIMPANI, TAIKO, GONG }; s.level[i] = juce::Decibels::decibelsToGain(value(from[i]), -39.5f); }
    s.hall = value(HALL); s.size = value(SIZE); { static const float T[4] = { 0, 0.30f, 0.60f, 1 }; s.tape = T[juce::jlimit(0, 3, juce::roundToInt(value(TAPE)))]; } s.volume = juce::Decibels::decibelsToGain(value(VOL), -30.0f); s.sag = juce::roundToInt(value(SAG)); s.rattle = value(RATTLE);
    s.bars = juce::roundToInt(value(BARS)); s.wide = value(WIDE) > 0.5f; s.barLevel = juce::Decibels::decibelsToGain(value(LEVEL), -39.5f); s.motor = value(MOTOR); s.speed = value(SPEED); s.buzz = value(BUZZ); return s;
}
void KlapperProcessor::prepareToPlay(double sr, int block)
{
    kit.prepare(sr, settings()); setLatencySamples(kit.latency());
    L.assign((size_t)juce::jmax(block, 512), 0.0f); R = L;
}
void KlapperProcessor::handle(const juce::MidiMessage &m)
{
    if (m.isNoteOn()) { if (!tuning.skips(m.getNoteNumber())) kit.noteOn(m.getNoteNumber(), m.getFloatVelocity()); }
    else if (m.isNoteOff()) kit.noteOff(m.getNoteNumber());
    else if (m.isPitchWheel()) kit.bend(5.0f * (float)(m.getPitchWheelValue() - 8192) / 8192.0f);      /* the pedal of the timpani: a fourth up or down */
    else if (m.isChannelPressure()) kit.pressAll((float)m.getChannelPressureValue() / 127.0f);
    else if (m.isAftertouch()) kit.press(m.getNoteNumber(), (float)m.getAfterTouchValue() / 127.0f);
    else if (m.isController() && m.getControllerNumber() == 1) kit.roll((float)m.getControllerValue() / 127.0f);
    else if (m.isController() && m.getControllerNumber() == 64) kit.sustain(m.getControllerValue() >= 64);
    else if (m.isAllNotesOff() || m.isAllSoundOff()) kit.stopAll();
}
void KlapperProcessor::processBlock(juce::AudioBuffer<float> &buf, juce::MidiBuffer &midi)
{
    juce::ScopedNoDenormals nd; tuning.update(); kit.tuned = tuning.semis;
    const int n = buf.getNumSamples();
    if (L.empty()) return;
    { int a, na, b, nb; fifo.prepareToRead(fifo.getNumReady(), a, na, b, nb); auto take = [&](int from, int count) { for (int i = from; i < from + count; i++) { const auto &t = queue[(size_t)i]; if (t.bars > 0) { if (t.kind == 1) kit.barClick(t.bars, t.key, t.v); else if (t.kind == 2) kit.barPress(t.bars, t.key, t.v); else kit.barOff(t.bars, t.key); } else if (t.kind == 1) kit.drumOn(t.key, t.v, t.edge); else if (t.kind == 2) kit.press(t.key, t.v); else kit.noteOff(t.key); } }; take(a, na); take(b, nb); fifo.finishedRead(na + nb); }
    kit.set(settings());
    /* in pieces of the buffer's size: a host may send more than it announced, and nothing is allocated here */
    auto out = [&](int from, int to) { while (from < to) { const int c = juce::jmin(to - from, (int)L.size()); kit.render(L.data(), R.data(), c);
        if (buf.getNumChannels() >= 2) { buf.copyFrom(0, from, L.data(), c); buf.copyFrom(1, from, R.data(), c); }
        else if (buf.getNumChannels() == 1) for (int i = 0; i < c; i++) buf.setSample(0, from + i, 0.5f * (L[(size_t)i] + R[(size_t)i]));
        from += c; } };
    int pos = 0;
    for (const auto meta : midi) {
        const int at = juce::jlimit(0, n, meta.samplePosition);
        if (at > pos) { out(pos, at); pos = at; }
        const auto msg = meta.getMessage();
        if (!midiLearn.handle(msg, *this)) handle(msg);
    }
    if (pos < n) out(pos, n);
    for (int ch = 2; ch < buf.getNumChannels(); ch++) buf.clear(ch, 0, n);
}
void KlapperProcessor::setCurrentProgram(int index)
{
    if (index < 0 || index >= getNumPrograms()) return;
    program = index; setUserName({});
    float v[NPARAM]; for (int p = 0; p < NPARAM; p++) v[p] = DEF[p].def;
    for (auto &s : presets()[(size_t)index].set) v[s.p] = s.v;
    for (int p = 0; p < NPARAM; p++) if (ofTheSound(p)) params[p]->setValueNotifyingHost(params[p]->convertTo0to1(v[p]));
}
void KlapperProcessor::getStateInformation(juce::MemoryBlock &dest)
{
    auto st = apvts.copyState();
    st.setProperty("uiScale", uiScale, nullptr); st.setProperty("view", view.load(), nullptr); st.setProperty("program", program.load(), nullptr); st.setProperty("user", userName(), nullptr);
    midiLearn.save(st, *this);
    if (auto xml = st.createXml()) copyXmlToBinary(*xml, dest);
}
void KlapperProcessor::setStateInformation(const void *data, int size)
{
    if (auto xml = getXmlFromBinary(data, size))
        if (xml->hasTagName(apvts.state.getType())) {
            auto t = juce::ValueTree::fromXml(*xml);
            uiScale = (double)t.getProperty("uiScale", 0.0); view = juce::jlimit(0, 1, (int)t.getProperty("view", 0));
            program = juce::jlimit(0, getNumPrograms() - 1, (int)t.getProperty("program", 0)); setUserName(t.getProperty("user", "").toString());
            /* a project from before the bars: the keys from C3 up stay what they were */
            if (!t.getChildWithProperty("id", DEF[BARS].id).isValid()) { juce::ValueTree q("PARAM"); q.setProperty("id", DEF[BARS].id, nullptr); q.setProperty("value", 0.0f, nullptr); t.appendChild(q, nullptr); }
            midiLearn.load(t, *this); apvts.replaceState(t);
        }
}
juce::AudioProcessorEditor *KlapperProcessor::createEditor() { return new KlapperEditor(*this); }
juce::AudioProcessor *JUCE_CALLTYPE createPluginFilter() { return new KlapperProcessor(); }
