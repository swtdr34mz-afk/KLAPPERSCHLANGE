/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
/* The player's own sounds: one small file each, in Documents/swtdr34mz/KLAPPERSCHLANGE/Presets (they stay through every update). VOLUME and SAG are not part of a sound. */
#pragma once
#include "PluginProcessor.h"
#include "SwtdFolder.h"

namespace userpresets {
inline juce::File folder()
{
    const juce::File now = swtd::folder::of("KLAPPERSCHLANGE").getChildFile("Presets");
    return now;
}
inline juce::File file(const juce::String &name) { return folder().getChildFile(name + ".klapper"); }
inline juce::StringArray names()
{
    juce::StringArray n; for (auto &f : folder().findChildFiles(juce::File::findFiles, false, "*.klapper")) n.add(f.getFileNameWithoutExtension());
    n.sortNatural(); return n;
}
/* returns the name it was kept under, empty if it could not be written; over = this one may be replaced */
inline juce::String save(KlapperProcessor &p, juce::String name, const juce::String &over)
{
    name = juce::File::createLegalFileName(name.trim()).trim().substring(0, 24).trimCharactersAtEnd(". ").toUpperCase(); if (name.isEmpty()) return {};
    juce::String n = name; for (int i = 2; n != over && file(n).exists(); i++) n = name + " " + juce::String(i);
    juce::XmlElement x("KLAPPER"); x.setAttribute("format", 1);
    for (int i = 0; i < ksp::NPARAM; i++) if (ksp::ofTheSound(i)) x.setAttribute(ksp::DEF[i].id, (double)p.value(i));
    if (!folder().createDirectory() || !x.writeTo(file(n))) return {};
    p.setUserName(n); return n;
}
inline bool load(KlapperProcessor &p, const juce::String &name)
{
    const auto x = juce::parseXML(file(name)); if (x == nullptr || !x->hasTagName("KLAPPER")) return false;
    for (int i = 0; i < ksp::NPARAM; i++) if (ksp::ofTheSound(i)) { auto *q = p.param(i); double v = x->getDoubleAttribute(ksp::DEF[i].id, i == ksp::BARS ? 0.0 : (double)ksp::DEF[i].def);      /* (a sound from before the bars: the big drums stay on the high keys) */ if (!std::isfinite(v)) v = ksp::DEF[i].def; q->setValueNotifyingHost(q->convertTo0to1(juce::jlimit(ksp::DEF[i].lo, ksp::DEF[i].hi, (float)v))); }
    p.setUserName(name); return true;
}
}
