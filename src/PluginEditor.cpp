/* SPDX-License-Identifier: GPL-3.0-or-later
 * Copyright (C) 2026 swtdr34mz (KLAPPERSCHLANGE) */
#include "PluginEditor.h"
#include "SwtdGesture.h"
#include "WindowSize.h"
#include "UserPresets.h"
#include "TipsText.h"
#include "ManualText.h"
#include "Where.h"
#include "Pieces.h"
#include "BarsWhere.h"
#include "BarsPieces.h"
using namespace ks_ui; using namespace ksp; using juce::Colour;

/* the layout is that of tools/design/macro.py */
namespace {
const Colour AMBER(0xffffa94a), INK(0xffffc98a);      /* one light for everything that shines: the embers in the drums */
constexpr int KNOBS = 13;
constexpr int rowK[KNOBS] = { MALLET, PLACE, LIFE, ROLL, DAMP, CASSA, TIMPANI, TAIKO, GONG, RATTLE, HALL, SIZE, VOL };
constexpr int rowB[KNOBS] = { MALLET, PLACE, LIFE, ROLL, DAMP, LEVEL, MOTOR, SPEED, BUZZ, RATTLE, HALL, SIZE, VOL };      /* the same screws in front of the bars */
constexpr int col(int i) { return (int)(50 + 1400.0 / KNOBS * (i + 0.5) + 0.5); }
const juce::Rectangle<int> DISPLAY(1124, 889, 292, 33), PREV(1124, 889, 34, 33), NEXT(1382, 889, 34, 33), SAVE(1332, 889, 50, 33), NAME(1158, 889, 174, 33), BRASS(78, 889, 244, 33);
}
juce::Path place::screw(float x)
{
    juce::Path p; const auto a = on(x, 0.690f), b = on(x, 0.262f); constexpr float r = 35.6f; p.addEllipse(a.x - r, a.y - r * FLAT, 2 * r, 2 * r * FLAT); p.addRectangle(a.x - r, a.y, 2 * r, b.y - a.y); p.addEllipse(b.x - r, b.y - r * FLAT, 2 * r, 2 * r * FLAT); return p;
}

Control::Control(Panel &p, int pr, float at) : param(pr), x(at), panel(p)
{
    setMouseCursor(juce::MouseCursor::UpDownResizeCursor); setTitle(DEF[pr].name); const auto r = place::screw(x).getBounds().expanded(9).getSmallestIntegerContainer(); setBounds(r);
    body = place::screw(x); body.applyTransform(juce::AffineTransform::translation(-r.getPosition().toFloat())); cap = place::on(x, 0.716f) - r.getPosition().toFloat();
}
bool Control::hitTest(int px, int py) { return body.contains((float)px, (float)py); }
void Control::paint(juce::Graphics &g)
{
    auto *pr = panel.proc.param(param); drawn = pr->getValue();
    {   /* an inlay of amber in the turned cap, lit from below: it lies in the cap's plane and turns with it */
        juce::Graphics::ScopedSaveState keep(g); g.addTransform(juce::AffineTransform::rotation(juce::degreesToRadians(drawn * 270.0f - 135.0f) - place::lean(x)).scaled(1.0f, place::FLAT).translated(cap));
        { juce::Graphics::ScopedSaveState k2(g); juce::Path disc; disc.addEllipse(-31, -31, 62, 62); g.reduceClipRegion(disc); juce::ColourGradient halo(AMBER.withAlpha(0.42f), 0, -20, AMBER.withAlpha(0.0f), 0, -36, true); halo.addColour(0.45, AMBER.withAlpha(0.17f)); g.setGradientFill(halo); g.fillEllipse(-16, -36, 32, 32); }
        {   /* traces of use, every cap its own, turning with it: a dull thumb mark, a few hair-thin scratches, dirt in the groove round the pin */
            juce::Graphics::ScopedSaveState k3(g); juce::Path disc; disc.addEllipse(-30, -30, 60, 60); g.reduceClipRegion(disc); juce::Random r(param * 7919 + 13);
            for (int i = 0; i < 2; i++) { const float a = r.nextFloat() * 6.28f, d = 10 + 13 * r.nextFloat(), mx = d * std::cos(a), my = d * std::sin(a), m = 9 + 9 * r.nextFloat(); g.setGradientFill(juce::ColourGradient(Colour(0xff2a1a0c).withAlpha(0.13f + 0.17f * r.nextFloat()), mx, my, Colour(0x002a1a0c), mx + m, my, true)); g.fillEllipse(mx - m, my - m, 2 * m, 2 * m); }
            for (int i = 4 + r.nextInt(6); i > 0; i--) { const float a = r.nextFloat() * 6.28f, d = 10 + 18 * r.nextFloat(), w = r.nextFloat() * 6.28f, l = 3 + 10 * r.nextFloat(), x0 = d * std::cos(a), y0 = d * std::sin(a); g.setColour((r.nextInt(3) ? Colour(0xfffff0cc) : Colour(0xff201206)).withAlpha(0.16f + 0.22f * r.nextFloat())); g.drawLine(x0, y0, x0 + l * std::cos(w), y0 + l * std::sin(w), 0.35f + 0.35f * r.nextFloat()); }
            const float t = r.nextFloat() * 6.28f; juce::Path dirt; dirt.addCentredArc(0, 0, 9.2f, 9.2f, 0, t, t + 1.5f + 2.5f * r.nextFloat(), true); g.setColour(Colour(0xff1a0f06).withAlpha(0.25f + 0.2f * r.nextFloat())); g.strokePath(dirt, juce::PathStrokeType(1.2f));
        }
        const juce::Rectangle<float> b(-2.9f, -30.4f, 5.8f, 21.4f); g.setColour(Colour(0xff1b0d04).withAlpha(0.85f)); g.fillRoundedRectangle(b.expanded(0.9f), 1.6f);
        juce::ColourGradient in(Colour(0xffffd9b0), 0, -20, Colour(0xffff9a48), 0, -31, false); in.addColour(0.5, Colour(0xffffc08a)); g.setGradientFill(in); g.fillRoundedRectangle(b, 1.0f);
        g.setGradientFill(juce::ColourGradient(Colour(0xffff8a30).withAlpha(0.55f), 0, -9, Colour(0x00ff8a30), 0, -16, false)); g.fillRoundedRectangle(b, 1.0f); g.setColour(juce::Colours::white.withAlpha(0.30f)); g.fillRect(-0.9f, -28.6f, 1.5f, 17.0f);
    }
    if (panel.proc.midiLearn.isLearning(pr->getParameterIndex())) { g.setColour(AMBER); g.strokePath(body, juce::PathStrokeType(2.5f)); }
}
void Control::mouseEnter(const juce::MouseEvent &) { panel.show(param); }
void Control::mouseExit(const juce::MouseEvent &) { if (!open) panel.show(-1); }
void Control::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param);
    if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    if (e.mods.isCommandDown()) return;      /* (typing a value: swtd::ValueEntry) */
    start = p->getValue(); open = true; swtd::gestureBegin(p); panel.show(param);
}
void Control::mouseDrag(const juce::MouseEvent &e)
{
    if (!open) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, start - (float)e.getDistanceFromDragStartY() / (e.mods.isShiftDown() ? 1100.0f : 240.0f));
    if (std::abs(v - p->getValue()) > 1e-6f) p->setValueNotifyingHost(v);
}
void Control::mouseUp(const juce::MouseEvent &) { if (!open) return; open = false; swtd::gestureEnd(panel.proc.param(param)); if (!isMouseOver()) panel.show(-1); }
void Control::mouseDoubleClick(const juce::MouseEvent &e)
{
    if (e.mods.isPopupMenu()) return;
    auto *p = panel.proc.param(param); swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getDefaultValue()); start = p->getValue();
}
void Control::mouseWheelMove(const juce::MouseEvent &, const juce::MouseWheelDetails &w)
{
    const int s = swtd::wheelSteps(this, w); if (s == 0) return;
    auto *p = panel.proc.param(param); const float v = juce::jlimit(0.0f, 1.0f, p->getValue() + (float)s * 0.02f); if (std::abs(v - p->getValue()) < 1e-6f) return;
    swtd::gestureTouch(this, p); p->setValueNotifyingHost(v);
}


Pearl::Pearl(Panel &p, int pr, int v, juce::Point<int> at, juce::Rectangle<int> area) : param(pr), value(v), panel(p), centre(at) { setBounds(area); setMouseCursor(juce::MouseCursor::PointingHandCursor); setTitle(shownAs(pr, (float)v)); }
bool Pearl::on() const { return juce::roundToInt(panel.proc.value(param)) == value; }
void Pearl::tick(float dt) { const float to = std::array<float, 4> { 0.0f, 0.34f, 0.62f, 1.0f }[(size_t)juce::jlimit(0, 3, juce::roundToInt(panel.proc.value(param)))]; glow = glow < 0 ? to : glow + (to - glow) * juce::jmin(1.0f, dt * 16); if (std::abs(glow - to) < 0.01f) glow = to; if (std::abs(glow - shown) > 0.004f || panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) repaint(); }
void Pearl::paint(juce::Graphics &g)
{
    shown = glow; const auto c = (centre - getPosition()).toFloat(); const float k = juce::jmax(0.0f, glow); juce::Graphics::ScopedSaveState all(g);
    g.addTransform(juce::AffineTransform::scale(1.0f, place::FLAT, c.x, c.y));
    auto disc = [&](float r, juce::ColourGradient q) { g.setGradientFill(q); g.fillEllipse(c.x - r, c.y - r, 2 * r, 2 * r); };
    if (k < 1) { g.setColour(Colour(0xff080a0e).withAlpha(0.42f * (1 - k))); g.fillEllipse(c.x - 14.2f, c.y - 14.2f, 28.4f, 28.4f); }       /* unlit: the pearl rests in its own shade */
    {   /* traces of use, every pearl its own: a dull spot from the finger, a hair-thin scratch or two, grease at the rim */
        juce::Random r(param * 131 + value * 977 + 5); const float a = r.nextFloat() * 6.28f, d = 2 + 5 * r.nextFloat(), m = 7 + 5 * r.nextFloat(); juce::Graphics::ScopedSaveState keep(g); juce::Path round; round.addEllipse(c.x - 13.6f, c.y - 13.6f, 27.2f, 27.2f); g.reduceClipRegion(round);
        const juce::Point<float> q(c.x + d * std::cos(a), c.y + d * std::sin(a)); g.setGradientFill(juce::ColourGradient(Colour(0xff4a4034).withAlpha(0.16f + 0.12f * r.nextFloat()), q.x, q.y, Colour(0x004a4034), q.x + m, q.y, true)); g.fillEllipse(q.x - m, q.y - m, 2 * m, 2 * m);
        for (int i = 2 + r.nextInt(3); i > 0; i--) { const float b = r.nextFloat() * 6.28f, e = 10 * r.nextFloat(), w = r.nextFloat() * 6.28f, l = 4 + 9 * r.nextFloat(), x = c.x + e * std::cos(b), y = c.y + e * std::sin(b); g.setColour((r.nextInt(2) ? juce::Colours::white : juce::Colours::black).withAlpha(0.14f + 0.14f * r.nextFloat())); g.drawLine(x, y, x + l * std::cos(w), y + l * std::sin(w), 0.5f); }
        const float t = r.nextFloat() * 6.28f; juce::Path rim; rim.addCentredArc(c.x, c.y, 13, 13, 0, t, t + 1.2f + 1.5f * r.nextFloat(), true); g.setColour(Colour(0xff1d1812).withAlpha(0.20f + 0.15f * r.nextFloat())); g.strokePath(rim, juce::PathStrokeType(1.3f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
    }
    if (k > 0.01f) {
        const float rim = 27.0f; juce::ColourGradient halo(AMBER.withAlpha(0.40f * k), c.x, c.y, AMBER.withAlpha(0.0f), c.x + rim, c.y, true); halo.addColour(0.50, AMBER.withAlpha(0.30f * k)); halo.addColour(0.74, AMBER.withAlpha(0.08f * k)); disc(rim, halo);
        /* low: an ember in dark glass, high: white-hot */
        const auto core = Colour(0xffe8761c).interpolatedWith(Colour(0xfffff0d8), k * k), mid = Colour(0xffa8480c).interpolatedWith(Colour(0xffffc070), k), rimC = Colour(0xff3a1604).interpolatedWith(Colour(0xffe0761a), k);
        juce::ColourGradient in(core.withAlpha(0.97f), c.x, c.y, rimC.withAlpha(0.55f + 0.27f * k), c.x + 14.4f, c.y, true); in.addColour(0.42, mid.withAlpha(0.90f)); disc(14.4f, in); }
    if (panel.proc.midiLearn.isLearning(panel.proc.param(param)->getParameterIndex())) { g.setColour(AMBER); g.drawRoundedRectangle(getLocalBounds().toFloat().reduced(2), 6, 2); }
}
void Pearl::mouseDown(const juce::MouseEvent &e)
{
    auto *p = panel.proc.param(param); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; }
    const float to = p->convertTo0to1((float)((juce::roundToInt(panel.proc.value(param)) + 1) % 4)); if (std::abs(to - p->getValue()) > 1e-6f) { swtd::gestureTouch(this, p); p->setValueNotifyingHost(to); }
    if (param == SAG) winsize::keep("sag", juce::roundToInt(panel.proc.value(SAG)));
    panel.say(juce::String(DEF[param].name) + "   " + shownAs(param, panel.proc.value(param)));
}

/* ---- the scene: five kettles from low to high, bass drum, taiko, gong (ks::SEEN_...), outlines and pictures as tools/design made them */
namespace {
const char *const DRUM[ks::SEEN] = { "TIMPANI", "TIMPANI", "TIMPANI", "TIMPANI", "TIMPANI", "BASS DRUM", "TAIKO", "GONG" };
constexpr int FIRST[5] = { 38, 43, 48, 53, 57 };      /* what the mouse plays on a kettle nobody has played yet */
juce::String keyName(int k) { return juce::MidiMessage::getMidiNoteName(k, true, true, 3); }
/* a colour picture over black becomes light: its brightest channel is how much it covers */
juce::Image lightOf(const pics::Rgb &a)
{
    juce::Image im(juce::Image::ARGB, a.w, a.h, true, juce::SoftwareImageType()); juce::Image::BitmapData b(im, juce::Image::BitmapData::writeOnly);
    for (int y = 0; y < a.h; y++) { const uint8_t *s = &a.p[(size_t)(y * a.w * 3)]; for (int x = 0; x < a.w; x++, s += 3) { const uint8_t m = juce::jmax(s[0], s[1], s[2]); if (m > 2) ((juce::PixelARGB *)b.getPixelPointer(x, y))->setARGB(m, s[0], s[1], s[2]); } }
    return im;
}
}
Scene::Scene(Panel &p) : panel(p)
{
    setOpaque(true); int i = 0; for (auto &q : PIECE) { const juce::String n(q.name); auto first = [&](const char *t, int &at) { if (n == juce::String(t) + "0_jpg") at = i; }; first("light", LIGHT); first("bent", BENT); first("gong", SWING); first("glow", GLOW); first("rattle", RATTLE); i++; }
    for (int d = 0; d < ks::SEEN; d++) { juce::Point<float> sum; for (int k = 0; k < 32; k++) { const juce::Point<float> at(OUTLINE[d][k][0], OUTLINE[d][k][1]); if (k == 0) outline[d].startNewSubPath(at); else outline[d].lineTo(at); sum += at; } outline[d].closeSubPath(); middle[d] = sum / 32.0f; seen[d] = panel.proc.drums().hits[d].load(); }
}
void Scene::fit(int w, int h)
{
    const float s = (float)w / 1500.0f; const int n = (int)std::size(PIECE); std::vector<juce::Image> made((size_t)n); juce::ignoreUnused(h);
    pics::each(n, [&](int i) { const auto &q = PIECE[i]; const auto a = pics::sized(q.name, juce::jmax(1, juce::roundToInt(q.w * s)), juce::jmax(1, juce::roundToInt(q.h * s))); const char c = q.name[0]; made[(size_t)i] = c == 'l' || (c == 'g' && q.name[1] == 'l') ? lightOf(a) : pics::image(a); });
    pic.clear(); for (int i = 0; i < n; i++) pic.push_back({ pics::finished(made[(size_t)i]), { PIECE[i].x, PIECE[i].y, PIECE[i].w, PIECE[i].h } }); repaint();
}
juce::Rectangle<int> Scene::around(int k) { return place::screw((float)col(k)).getBounds().expanded(2).getSmallestIntegerContainer(); }
int Scene::who(juce::Point<float> p) const { if (p.y > place::rim(p.x) - 54) return -1; for (int d : { 2, 0, 4, 1, 3, 5, 6, 7 }) if (outline[d].contains(p)) return d; return -1; }
float Scene::edgeAt(int d, juce::Point<float> p) const
{
    const auto v = p - middle[d]; const float l = v.getDistanceFromOrigin(); if (l < 1) return 0; float far = l; while (far < 400 && outline[d].contains(middle[d] + v * (far / l))) far += 2; return juce::jlimit(0.0f, 1.0f, (l / far - 0.42f) / 0.5f);
}
/* ---- the mouse plays: a click strikes where it lands, held it rolls, up is louder */
void Scene::touch(int kind, float v) { panel.proc.play({ kind, heldKey, v, heldEdge }); }
void Scene::mouseMove(const juce::MouseEvent &e)
{
    const bool t = tab().contains(e.getPosition()); if (t != tabOver) { tabOver = t; repaint(tab().expanded(4)); }
    const int h = t ? -1 : who(e.position); setMouseCursor(t || h >= 0 ? juce::MouseCursor::PointingHandCursor : juce::MouseCursor::NormalCursor); if (h != hover) { hover = h; if (h >= 0) panel.say(DRUM[h], 900); }
}
void Scene::mouseExit(const juce::MouseEvent &) { hover = -1; if (tabOver) { tabOver = false; repaint(tab().expanded(4)); } }
void Scene::mouseDown(const juce::MouseEvent &e)
{
    panel.done(false); if (tab().contains(e.getPosition())) { keys(!map); return; }
    if (e.mods.isPopupMenu()) return;
    held = who(e.position); if (held < 0) return;
    heldKey = held == ks::SEEN_CASSA ? 24 : held == ks::SEEN_TAIKO ? 28 : held == ks::SEEN_GONG ? 31 : juce::jmax(FIRST[held] * (panel.proc.drums().lastKey[held] == 0), panel.proc.drums().lastKey[held].load());
    heldEdge = edgeAt(held, e.position); heldFor = 0; rolls = false; downY = e.y; press = 0.45f; touch(1, e.mods.isShiftDown() ? 0.42f : e.mods.isAltDown() || e.mods.isCtrlDown() ? 1.0f : 0.76f);
}
void Scene::mouseDrag(const juce::MouseEvent &e) { if (held >= 0) press = juce::jlimit(0.06f, 1.0f, 0.45f + (float)(downY - e.y) / 220.0f); }
void Scene::mouseUp(const juce::MouseEvent &) { if (held >= 0) touch(0, 0); held = -1; rolls = false; }
bool Scene::still() const { for (int d = 0; d < ks::SEEN; d++) if (shown[d] > 0 || bentShown[d] > 0) return false; if (shown[ks::SEEN] > 0) return false; return angleShown == 0 && shakeShown == 0; }
void Scene::step(float dt)
{
    const auto &kit = panel.proc.drums(); auto area = [&](int i) { return pic.empty() ? getLocalBounds() : pic[(size_t)i].at.getSmallestIntegerContainer().expanded(1); };
    if (held >= 0) { heldFor += dt; if (heldFor > 0.28f) { rolls = true; touch(2, press); } }
    for (int d = 0; d < ks::SEEN; d++) {
        const float to = juce::jmax(juce::jlimit(0.0f, 1.0f, std::pow(kit.glow[d].load() * 0.30f, 0.58f)) - 0.035f, hover == d ? 0.10f : 0.0f); glow[d] += (to - glow[d]) * juce::jmin(1.0f, dt * (to > glow[d] ? 60.0f : 11.0f)); if (glow[d] < 0.006f && to <= 0) glow[d] = 0;
        if (std::abs(glow[d] - shown[d]) > 0.005f || (glow[d] == 0 && shown[d] != 0)) { shown[d] = glow[d]; repaint(area(LIGHT + d)); if (d == ks::SEEN_GONG) repaint(area(GLOW)); }
        if (d < ks::SEEN_GONG) { phase[d] += dt * (d == ks::SEEN_CASSA ? 58.0f : d == ks::SEEN_TAIKO ? 74.0f : 88.0f + 6.0f * (float)d); if (phase[d] > 628.0f) phase[d] -= 628.318f; const float a = juce::jmax(0.0f, glow[d] - (hover == d ? 0.10f : 0.0f)); bent[d] = a < 0.03f ? 0.0f : juce::jmin(1.0f, a * 1.3f) * (0.5f + 0.5f * std::sin(phase[d])); if (std::abs(bent[d] - bentShown[d]) > 0.02f || (bent[d] == 0 && bentShown[d] != 0)) { bentShown[d] = bent[d]; repaint(area(BENT + d)); } }
        if (const int h = kit.hits[d].load(); h != seen[d]) { seen[d] = h; const float v = kit.power[d].load(); if (d == ks::SEEN_GONG) speed -= 15.0f * v * v + 2.0f * v; shiver = juce::jmin(1.0f, shiver + 0.55f * v * v); } }
    {   /* the huge hide below answers to all of them together */
        float sum = 0; for (int d = 0; d < ks::SEEN; d++) { const float a = juce::jmax(0.0f, glow[d] - (hover == d ? 0.10f : 0.0f)); sum += a * a; } const float to = juce::jmin(1.0f, 0.62f * std::sqrt(sum)); auto &q = glow[ks::SEEN]; q += (to - q) * juce::jmin(1.0f, dt * (to > q ? 34.0f : 7.0f)); if (q < 0.006f && to <= 0) q = 0;
        if (std::abs(q - shown[ks::SEEN]) > 0.006f || (q == 0 && shown[ks::SEEN] != 0)) { shown[ks::SEEN] = q; repaint(area(LIGHT + ks::SEEN)); } }
    /* the gong is a pendulum of a good metre */
    speed += (-angle * 12.0f - speed * 0.85f) * dt; angle = juce::jlimit(-6.0f, 6.0f, angle + speed * dt); if (std::abs(angle) < 0.03f && std::abs(speed) < 0.10f) angle = speed = 0;
    if (std::abs(angle - angleShown) > 0.02f || (angle == 0 && angleShown != 0)) { angleShown = angle; repaint(area(SWING)); }
    /* the rattle: as hard as you roll, a short shiver for a hard stroke */
    shiver *= std::exp(-dt * 5.5f); const float want = juce::jmax(kit.rolling.load(), shiver > 0.16f ? shiver * 0.8f : 0.0f); shake = want > 0.03f ? juce::jlimit(-9.0f, 9.0f, (3.0f + 6.5f * want) * (rnd.nextBool() ? 1.0f : -1.0f) * (0.6f + 0.4f * rnd.nextFloat())) : 0.0f;
    if (std::abs(shake - shakeShown) > 0.05f) { shakeShown = shake; repaint(area(RATTLE)); }
}
void Scene::draw(juce::Graphics &g, const Pic &p, float k) const { if (k > 0.003f && g.getClipBounds().toFloat().intersects(p.at)) { g.setOpacity(juce::jmin(1.0f, k)); g.drawImageTransformed(p.im, juce::AffineTransform::scale(p.at.getWidth() / (float)p.im.getWidth(), p.at.getHeight() / (float)p.im.getHeight()).translated(p.at.getX(), p.at.getY())); } }
void Scene::plates(juce::Graphics &g)      /* which key strikes what */
{
    auto plate = [&](juce::Point<float> c, const juce::StringArray &t, float w) { const float h = 13.0f + 20.0f * (float)t.size(); juce::Rectangle<float> r(w, h); r.setCentre(c); g.setColour(Colour(0xff0a0705).withAlpha(0.88f)); g.fillRoundedRectangle(r, 6); g.setColour(AMBER.withAlpha(0.75f)); g.drawRoundedRectangle(r.reduced(0.7f), 5.4f, 1.1f);
        for (int i = 0; i < t.size(); i++) { g.setColour(i == 0 ? INK : INK.withAlpha(0.78f)); g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(i == 0 ? 20.0f : 16.5f).withExtraKerningFactor(0.03f)); g.drawText(t[i], juce::Rectangle<float>(r.getX(), r.getY() + 6.5f + 20.0f * (float)i, w, 20.0f), juce::Justification::centred, false); } };
    static const int from[6] = { 36, 41, 46, 51, 56, 60 }; static const juce::Point<float> on[5] = { { 160, 470 }, { 470, 270 }, { 790, 460 }, { 1092, 300 }, { 1318, 500 } }; for (int i = 0; i < 5; i++) plate(on[i], { keyName(from[i]) + " - " + keyName(from[i + 1] - 1) }, 128);
    plate(middle[ks::SEEN_CASSA], { "C   D", "C#  RIM", "D#  MUTED" }, 128); plate(middle[ks::SEEN_TAIKO], { "E   F", "F#  RIM" }, 128); plate({ middle[ks::SEEN_GONG].x, 100 }, { "G   A", "B  HARD MALLET", "G#  STOP" }, 150);
    static const char *const lies[ks::BARS] = { "", "MARIMBA", "VIBRAPHONE", "TUBULAR BELLS", "KALIMBA" }; const int up = juce::jlimit(0, 4, juce::roundToInt(panel.proc.value(BARS))); const juce::String play = "MOD WHEEL  ROLL     PITCH WHEEL  PEDAL     A#  STOP ALL";
    if (up == 0) plate({ 750, 588 }, { "THE BIG ONES: THE SAME KEYS IN EVERY OCTAVE BELOW C1 AND ABOVE B2", play }, 640);
    else if (panel.proc.value(WIDE) > 0.5f) plate({ 750, 588 }, { juce::String(lies[up]) + " LIES ON ALL KEYS NOW", "TO CHANGE IT:  BARS, THEN KEYS" }, 640);
    else plate({ 750, 588 }, { "THE BIG ONES: THE SAME KEYS IN EVERY OCTAVE BELOW C1", play + "     FROM C3 UP  " + lies[up] }, 640);
}
void Scene::paint(juce::Graphics &g)
{
    const auto &look = panel.look(); if (!look.all.isValid() || pic.empty()) { g.fillAll(Colour(0xff0b0806)); return; }
    const auto whole = getLocalBounds().toFloat(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.setOpacity(1); g.drawImage(look.all, whole);
    for (int d = 0; d < 7; d++) draw(g, pic[(size_t)(BENT + d)], bentShown[d]);
    panel.front(g, tabOver, map);
    const float at = (angleShown + 6) * 0.5f; const int a = juce::jlimit(0, 5, (int)at); const float f = at - (float)a; const int two = GLOW - SWING;      /* the pictures lie in pairs: the gong, its light */
    if (angleShown != 0) { draw(g, pic[(size_t)(SWING + 2 * a)], 1); draw(g, pic[(size_t)(SWING + 2 * (a + 1))], f); }
    if (shakeShown != 0) { static const float R[5] = { -9, -4, 0, 4, 9 }; int i = 0; while (i < 3 && shakeShown > R[i + 1]) i++; draw(g, pic[(size_t)(RATTLE + i)], 1); draw(g, pic[(size_t)(RATTLE + i + 1)], (shakeShown - R[i]) / (R[i + 1] - R[i])); }
    for (int d = 0; d <= ks::SEEN; d++) draw(g, pic[(size_t)(LIGHT + d)], shown[d]);
    if (const float k = shown[ks::SEEN_GONG]; k > 0) { draw(g, pic[(size_t)(SWING + two + 2 * a)], k * (1 - f)); draw(g, pic[(size_t)(SWING + two + 2 * (a + 1))], k * f); }
    if (map) { g.setGradientFill(juce::ColourGradient(Colour(0xff050302).withAlpha(0.34f), 0, 540, Colour(0x00050302), 0, 690, false)); g.fillRect(0, 0, 1500, 690); plates(g); }
}

/* sixty screws' teeth, the maker's brass, KEYS: in front of both pictures. The names over the drums cover nothing here, so it can all be drawn before them */
void Panel::front(juce::Graphics &g, bool tabOver, bool map)
{
    const auto &look = this->look();
    for (int k = 0; k < KNOBS; k++) {      /* sixty teeth, four pictures within one: the knurl runs under the finger while light and wear stay where they are */
        const int t = juce::roundToInt(proc.param((bars ? rowB : rowK)[k])->getValue() * 180.0f) % 4; if (t == 0 || !g.getClipBounds().intersects(Scene::around(k))) continue;
        juce::Graphics::ScopedSaveState keep(g); g.reduceClipRegion(place::screw((float)col(k))); g.setOpacity(1); g.drawImage(look.screws[t - 1], juce::Rectangle<float>(0, 600, 1500, 200)); }
    { const auto m = BRASS.toFloat(); g.setGradientFill(juce::ColourGradient(Colour(0xff14110f), m.getCentreX(), m.getCentreY(), Colour(0xff090706), m.getX(), m.getY(), true)); g.fillRoundedRectangle(m, 3); if (tag.isValid()) { g.setOpacity(0.86f); g.drawImage(tag, juce::Rectangle<float>(m.getX() + 10, m.getY() + 4.5f, 156, 24), juce::RectanglePlacement::centred); g.setOpacity(1.0f); } }
    const auto t = Scene::tab().toFloat(); const Colour burnt(0xff17100c); if (tabOver || map) { juce::Graphics::ScopedSaveState k(g); g.addTransform(juce::AffineTransform::scale(1.0f, 0.42f, t.getCentreX(), t.getCentreY())); juce::ColourGradient in(Colour(0xffffd08a).withAlpha(map ? 0.75f : 0.50f), t.getCentreX(), t.getCentreY(), AMBER.withAlpha(0.0f), t.getCentreX() + 46, t.getCentreY(), true); in.addColour(0.55, AMBER.withAlpha(map ? 0.42f : 0.26f)); g.setGradientFill(in); g.fillEllipse(t.getCentreX() - 46, t.getCentreY() - 46, 92, 92); }      /* burnt into the hide like the other names */
    g.setColour(burnt.withAlpha(0.88f)); g.drawRoundedRectangle(t.reduced(1.0f), 5, 1.5f); g.setFont(juce::Font(juce::FontOptions(face)).withHeight(18.5f).withExtraKerningFactor(0.06f)); g.setColour(burnt.withAlpha(0.95f)); g.drawText(map ? "CLOSE" : "KEYS", t, juce::Justification::centred, false);
}

/* ---- the bars */
namespace {
const char *const BAR[ks::BARS] = { "", "MARIMBA", "VIBRAPHONE", "TUBULAR BELLS", "KALIMBA" }; const char *const NOTE[12] = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" };
inline bool sharpNote(int n) { return n == 1 || n == 3 || n == 6 || n == 8 || n == 10; }
}
Bench::Bench(Panel &p) : panel(p)
{
    setOpaque(true); int i = 0; for (auto &q : BAR_PIECE) { const juce::String n(q.name); if (n == "bl000_jpg") LIGHT = i; if (n == "bpush_jpg") PUSH = i; if (n == "bsway0_jpg") SWAY = i; if (n == "bdisc0_jpg") DISC = i; if (n == "brattle0_jpg") RATTLE = i; i++; }
    for (int k = 0; k < 4; k++) for (int n = 0; n < 12; n++) { juce::Point<float> sum; for (int c = 0; c < 4; c++) { const juce::Point<float> at(BAR_AT[k][n][c][0], BAR_AT[k][n][c][1]); if (c == 0) outline[k][n].startNewSubPath(at); else outline[k][n].lineTo(at); sum += at; } outline[k][n].closeSubPath(); centre[k][n] = sum / 4.0f; seen[k][n] = panel.proc.drums().barHits[k + 1][n].load(); }
    for (int n = 0; n < 12; n++) { const auto b = outline[2][n].getBounds(); strip[n].addRectangle(b.getCentreX() - 25.3f, 0, 50.6f, 330); }
    for (auto &c : centre[2]) c.y = 110;
}
void Bench::fit(int w, int h)
{
    size = (double)w; const float s = (float)w / 1500.0f; const int n = (int)std::size(BAR_PIECE); std::vector<juce::Image> made_((size_t)n), red((size_t)n); juce::ignoreUnused(h);
    pics::each(n, [&](int i) { const auto &q = BAR_PIECE[i]; const auto a = pics::sized(q.name, juce::jmax(1, juce::roundToInt(q.w * s)), juce::jmax(1, juce::roundToInt(q.h * s))); if (q.name[1] != 'l') { made_[(size_t)i] = pics::image(a); return; } made_[(size_t)i] = lightOf(a); auto dim = a; for (size_t o = 0; o + 2 < dim.p.size(); o += 3) { const float m = (float)juce::jmax(dim.p[o], dim.p[o + 1], dim.p[o + 2]) / 255.0f, v = 255.0f * std::pow(m, 1.25f); dim.p[o] = (uint8_t)(0.86f * v); dim.p[o + 1] = (uint8_t)((0.16f + 0.20f * m) * v); dim.p[o + 2] = (uint8_t)(0.03f * v); } red[(size_t)i] = lightOf(dim); });
    pic.clear(); for (int i = 0; i < n; i++) pic.push_back({ pics::finished(made_[(size_t)i]), { BAR_PIECE[i].x, BAR_PIECE[i].y, BAR_PIECE[i].w, BAR_PIECE[i].h }, red[(size_t)i].isValid() ? pics::finished(red[(size_t)i]) : juce::Image() }); repaint();
}
Bench::Bar Bench::who(juce::Point<float> p) const
{
    if (p.y > place::rim(p.x) - 54) return {};
    for (int k : { 3, 1, 0, 2 }) for (int turn = 0; turn < 2; turn++) for (int n = 0; n < 12; n++) if (sharpNote(n) == ((turn == 0) != (k == 2)) && outline[k][n].contains(p)) return { k + 1, n };
    return {};
}
int Bench::plateAt(juce::Point<float> p) const
{
    for (int k = 0; k < 4; k++) { juce::Path q; for (int c = 0; c < 4; c++) { const juce::Point<float> at(PLATE_AT[k][c][0], PLATE_AT[k][c][1]); if (c == 0) q.startNewSubPath(at); else q.lineTo(at); } q.closeSubPath(); if (q.contains(p) || p.getDistanceFrom({ JEWEL_AT[k][0], JEWEL_AT[k][1] }) < 17) return k + 1; }
    return 0;
}
void Bench::choose(int kind)
{
    auto *p = panel.proc.param(BARS); const int now = juce::roundToInt(panel.proc.value(BARS)), to = now == kind ? 0 : kind; swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->convertTo0to1((float)to)); panel.say(to == 0 ? "NONE: THE BIG DRUMS" : BAR[to], 1600);
}
void Bench::touch(int kind, float v) const { panel.proc.play({ kind, heldKey, v, 0, held.kind }); }
void Bench::mouseMove(const juce::MouseEvent &e)
{
    const bool t = Scene::tab().contains(e.getPosition()); if (t != tabOver) { tabOver = t; repaint(Scene::tab().expanded(4)); }
    overPlate = t ? 0 : plateAt(e.position); const Bar h = t || overPlate > 0 ? Bar() : who(e.position); setMouseCursor(t || overPlate > 0 || h.kind > 0 || (map && wide().contains(e.getPosition())) ? juce::MouseCursor::PointingHandCursor : juce::MouseCursor::NormalCursor);
    if (overPlate > 0) panel.say(BAR[overPlate], 900); else if (!(h == hover) && h.kind > 0) panel.say(juce::String(BAR[h.kind]) + "   " + NOTE[h.note], 900);
    hover = h;
}
void Bench::mouseExit(const juce::MouseEvent &) { hover = {}; overPlate = 0; if (tabOver) { tabOver = false; repaint(Scene::tab().expanded(4)); } }
void Bench::mouseDown(const juce::MouseEvent &e)
{
    panel.done(false); if (Scene::tab().contains(e.getPosition())) { keys(!map); return; }
    if (map && wide().contains(e.getPosition())) { auto *p = panel.proc.param(WIDE); if (e.mods.isPopupMenu()) { swtd::MidiLearn::showMenuFor(*this, p); return; } swtd::gestureTouch(this, p); p->setValueNotifyingHost(p->getValue() > 0.5f ? 0.0f : 1.0f); repaint(); return; }
    if (const int k = plateAt(e.position); k > 0) { if (e.mods.isPopupMenu()) swtd::MidiLearn::showMenuFor(*this, panel.proc.param(BARS)); else choose(k); return; }
    if (e.mods.isPopupMenu()) return;
    held = who(e.position); if (held.kind == 0) return;
    if (const int now = juce::roundToInt(panel.proc.value(BARS)); now != 0 && now != held.kind) choose(held.kind);      /* what one plays lies on the keys too */
    const int oct = panel.proc.drums().lastOct[held.kind].load(); heldKey = (oct > 0 ? oct : 5) * 12 + held.note; heldFor = 0; downY = e.y; press = 0.45f; touch(1, e.mods.isShiftDown() ? 0.42f : e.mods.isAltDown() || e.mods.isCtrlDown() ? 1.0f : 0.76f);
}
void Bench::mouseDrag(const juce::MouseEvent &e) { if (held.kind > 0) press = juce::jlimit(0.06f, 1.0f, 0.45f + (float)(downY - e.y) / 220.0f); }
void Bench::mouseUp(const juce::MouseEvent &) { if (held.kind > 0) touch(0, 0); held = {}; }
bool Bench::still() const { for (int k = 0; k < 4; k++) for (int n = 0; n < 12; n++) if (shown[k][n] > 0 || bentShown[k][n] > 0) return false; for (float x : swingShown) if (x != 0) return false; return shakeShown == 0; }
void Bench::step(float dt)
{
    const auto &kit = panel.proc.drums(); auto area = [&](int i) { return pic.empty() ? getLocalBounds() : pic[(size_t)i].at.getSmallestIntegerContainer().expanded(1); };
    if (held.kind > 0) { heldFor += dt; if (heldFor > 0.28f) touch(2, press); }
    phase += dt * 82.0f; if (phase > 628.0f) phase -= 628.318f;
    for (int k = 0; k < 4; k++) for (int n = 0; n < 12; n++) {
        const bool h = hover == Bar { k + 1, n }; const float to = juce::jmax(juce::jlimit(0.0f, 1.0f, std::pow(kit.barGlow[k + 1][n].load() * 0.34f, 0.55f)) - 0.035f, h ? 0.10f : 0.0f); auto &q = glow[k][n]; q += (to - q) * juce::jmin(1.0f, dt * (to > q ? 60.0f : 11.0f)); if (q < 0.006f && to <= 0) q = 0;
        if (std::abs(q - shown[k][n]) > 0.005f || (q == 0 && shown[k][n] != 0)) { shown[k][n] = q; repaint(area(LIGHT + k * 12 + n)); }
        if (k != 2) { const float a = juce::jmax(0.0f, q - (h ? 0.10f : 0.0f)); auto &b = bent[k][n]; b = a < 0.10f ? 0.0f : juce::jmin(1.0f, a * 1.2f) * (0.5f + 0.5f * std::sin(phase * (1.0f + 0.03f * (float)n))); if (std::abs(b - bentShown[k][n]) > 0.03f || (b == 0 && bentShown[k][n] != 0)) { bentShown[k][n] = b; repaint(outline[k][n].getBounds().getSmallestIntegerContainer().expanded(4)); } }
        if (const int c = kit.barHits[k + 1][n].load(); c != seen[k][n]) { seen[k][n] = c; if (k == 2) speed[n] -= 14.0f; } }
    /* a bell hangs on its cord: a slow pendulum */
    for (int n = 0; n < 12; n++) { auto &a = swing[n]; auto &v = speed[n]; v += (-a * 46.0f - v * 1.1f) * dt; a = juce::jlimit(-3.0f, 3.0f, a + v * dt); if (std::abs(a) < 0.03f && std::abs(v) < 0.2f) a = v = 0; if (std::abs(a - swingShown[n]) > 0.02f || (a == 0 && swingShown[n] != 0)) { swingShown[n] = a; repaint(strip[n].getBounds().getSmallestIntegerContainer().expanded(1)); } }
    /* the disc turns as long as the motor runs */
    if (panel.proc.value(MOTOR) > 0.01f && panel.proc.value(SPEED) > 0) { const float t = kit.turn.load(); if (std::abs(t - turnShown) > 0.004f) { turnShown = t; repaint(area(DISC)); } } else if (turnShown > 0) { turnShown = 0; repaint(area(DISC)); }
    for (int k = 0; k < 4; k++) { const float to = juce::roundToInt(panel.proc.value(BARS)) == k + 1 ? 1.0f : overPlate == k + 1 ? 0.35f : 0.0f; auto &q = lamp[k]; q += (to - q) * juce::jmin(1.0f, dt * 14); if (std::abs(q - to) < 0.01f) q = to; if (std::abs(q - lampShown[k]) > 0.004f) { lampShown[k] = q; repaint(juce::Rectangle<float>(60, 60).withCentre({ JEWEL_AT[k][0], JEWEL_AT[k][1] }).getSmallestIntegerContainer()); } }
    if (const float s = panel.window.rattleNow(); std::abs(s - shakeShown) > 0.05f) { shakeShown = s; repaint(area(RATTLE)); }
}
void Bench::draw(juce::Graphics &g, const Pic &p, float k) const { if (k > 0.003f && g.getClipBounds().toFloat().intersects(p.at)) { g.setOpacity(juce::jmin(1.0f, k)); g.drawImageTransformed(p.im, juce::AffineTransform::scale(p.at.getWidth() / (float)p.im.getWidth(), p.at.getHeight() / (float)p.im.getHeight()).translated(p.at.getX(), p.at.getY())); } }
void Bench::plates(juce::Graphics &g)
{
    auto plate = [&](juce::Rectangle<float> r, const juce::StringArray &t, bool bright) { g.setColour(Colour(0xff0a0705).withAlpha(0.90f)); g.fillRoundedRectangle(r, 6); g.setColour(AMBER.withAlpha(bright ? 1.0f : 0.75f)); g.drawRoundedRectangle(r.reduced(0.7f), 5.4f, bright ? 1.8f : 1.1f);
        for (int i = 0; i < t.size(); i++) { g.setColour(i == 0 ? INK : INK.withAlpha(0.78f)); g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(i == 0 ? 20.0f : 16.5f).withExtraKerningFactor(0.03f)); g.drawText(t[i], juce::Rectangle<float>(r.getX(), r.getY() + (r.getHeight() - 20.0f * (float)t.size()) / 2 + 20.0f * (float)i, r.getWidth(), 20.0f), juce::Justification::centred, false); } };
    static const juce::Point<float> on[4] = { { 330, 300 }, { 1190, 460 }, { 1160, 130 }, { 747, 470 } }; const int now = juce::roundToInt(panel.proc.value(BARS)); const bool all = panel.proc.value(WIDE) > 0.5f;
    for (int k = 0; k < 4; k++) { const int lo = all ? ks::BAR_LOW[k + 1] : juce::jmax(ks::SPLIT, ks::BAR_LOW[k + 1]); plate(juce::Rectangle<float>(190, 58).withCentre(on[k]), { BAR[k + 1], keyName(lo) + " - " + keyName(ks::BAR_HIGH[k + 1]) }, now == k + 1); }
    plate(wide().toFloat(), { all ? "BARS ON ALL KEYS:  ON" : "BARS ON ALL KEYS:  OFF" }, all);
    plate({ 430, 564, 640, 54 }, { all ? "THE CHOSEN ONE LIES ON EVERY KEY" : "BELOW C3 THE DRUMS, FROM C3 UP THE CHOSEN ONE", "MOD WHEEL  ROLL     SUSTAIN PEDAL  LETS IT RING     CLICK A BRASS PLATE TO CHOOSE" }, false);
}
void Bench::paint(juce::Graphics &g)
{
    const auto &look = panel.look(); if (!look.all.isValid() || pic.empty()) { g.fillAll(Colour(0xff0b0806)); return; }
    const auto whole = getLocalBounds().toFloat(); g.setImageResamplingQuality(juce::Graphics::mediumResamplingQuality); g.setOpacity(1); g.drawImage(look.all, whole);
    for (int n = 0; n < 12; n++) if (swingShown[n] != 0 && g.getClipBounds().toFloat().intersects(strip[n].getBounds())) { juce::Graphics::ScopedSaveState keep(g); g.reduceClipRegion(strip[n].getBounds().getSmallestIntegerContainer()); const float at = (swingShown[n] + 3) / 1.5f; const int a = juce::jlimit(0, 3, (int)at); draw(g, pic[(size_t)(SWAY + a)], 1); draw(g, pic[(size_t)(SWAY + a + 1)], at - (float)a); }
    for (int turn = 0; turn < 2; turn++) for (int k : { 0, 1, 3 }) for (int n = 0; n < 12; n++) if (sharpNote(n) == (turn == 1) && bentShown[k][n] > 0 && g.getClipBounds().toFloat().intersects(outline[k][n].getBounds())) { juce::Graphics::ScopedSaveState keep(g); g.reduceClipRegion(outline[k][n]); draw(g, pic[(size_t)PUSH], bentShown[k][n]); }
    panel.front(g, tabOver, map);
    if (turnShown > 0) { const float at = turnShown * 8.0f; const int a = juce::jlimit(0, 7, (int)at); draw(g, pic[(size_t)(DISC + a)], 1); draw(g, pic[(size_t)(DISC + (a + 1) % 8)], at - (float)a); }
    if (shakeShown != 0) { static const float R[5] = { -9, -4, 0, 4, 9 }; int i = 0; while (i < 3 && shakeShown > R[i + 1]) i++; draw(g, pic[(size_t)(RATTLE + i)], 1); draw(g, pic[(size_t)(RATTLE + i + 1)], (shakeShown - R[i]) / (R[i + 1] - R[i])); }
    for (int k = 0; k < 4; k++) for (int n = 0; n < 12; n++) if (const float v = shown[k][n]; v > 0) {      /* bright it is yellow, dying down it is red */
        const auto &p = pic[(size_t)(LIGHT + k * 12 + n)]; const float u = juce::jlimit(0.0f, 1.0f, (v - 0.16f) / 0.50f), hot = u * u * (3 - 2 * u); draw(g, { p.ember, p.at, {} }, juce::jmin(1.0f, v * 1.9f) * (1 - hot)); draw(g, p, hot * juce::jmin(1.0f, 0.55f + 0.45f * v)); }
    for (int k = 0; k < 4; k++) if (const float l = lampShown[k]; l > 0.01f) {      /* the stone over the name: an ember behind dark glass */
        const float x = JEWEL_AT[k][0], y = JEWEL_AT[k][1]; juce::Graphics::ScopedSaveState keep(g); g.addTransform(juce::AffineTransform::scale(1.0f, k == 3 ? 0.92f : k == 2 ? 1.0f : 0.72f, x, y));
        juce::ColourGradient halo(AMBER.withAlpha(0.42f * l), x, y, AMBER.withAlpha(0.0f), x + 27, y, true); halo.addColour(0.42, AMBER.withAlpha(0.24f * l)); halo.addColour(0.72, AMBER.withAlpha(0.06f * l)); g.setGradientFill(halo); g.fillEllipse(x - 27, y - 27, 54, 54);
        const float r = k == 2 ? 7.6f : k == 3 ? 6.6f : 8.6f; juce::ColourGradient in(Colour(0xfffff0d8).withAlpha(l), x, y, Colour(0xffe0761a).withAlpha(0.85f * l), x + r, y, true); in.addColour(0.45, Colour(0xffffc070).withAlpha(0.95f * l)); g.setGradientFill(in); g.fillEllipse(x - r, y - r, 2 * r, 2 * r); }
    if (map) { g.setGradientFill(juce::ColourGradient(Colour(0xff050302).withAlpha(0.34f), 0, 540, Colour(0x00050302), 0, 690, false)); g.fillRect(0, 0, 1500, 690); plates(g); }
}
bool Views::hitTest(int x, int y) { const juce::Point<int> p(x + getX(), y + getY()); return box(0).contains(p) || box(1).contains(p); }
void Views::mouseMove(const juce::MouseEvent &e) { const auto p = e.getPosition() + getPosition(); const int o = box(0).contains(p) ? 0 : box(1).contains(p) ? 1 : -1; if (o != over) { over = o; repaint(); } }
void Views::mouseDown(const juce::MouseEvent &e) { panel.done(false); if (e.mods.isPopupMenu()) return; panel.view(box(1).contains(e.getPosition() + getPosition()) ? 1 : 0); }
void Views::paint(juce::Graphics &g)
{
    g.setOrigin(-getX(), -getY()); const Colour burnt(0xff17100c);
    for (int i = 0; i < 2; i++) {
        const auto t = box(i).toFloat(); const bool on = panel.view() == i; if (on || over == i) { juce::Graphics::ScopedSaveState k(g); g.reduceClipRegion(getBounds()); g.addTransform(juce::AffineTransform::scale(1.0f, 0.42f, t.getCentreX(), t.getCentreY())); juce::ColourGradient in(Colour(0xffffd08a).withAlpha(on ? 0.78f : 0.42f), t.getCentreX(), t.getCentreY(), AMBER.withAlpha(0.0f), t.getCentreX() + 46, t.getCentreY(), true); in.addColour(0.55, AMBER.withAlpha(on ? 0.44f : 0.20f)); g.setGradientFill(in); g.fillEllipse(t.getCentreX() - 46, t.getCentreY() - 46, 92, 92); }
        g.setColour(burnt.withAlpha(on ? 0.95f : 0.70f)); g.drawRoundedRectangle(t.reduced(1.0f), 5, 1.5f); g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(18.5f).withExtraKerningFactor(0.06f)); g.setColour(burnt.withAlpha(on ? 1.0f : 0.80f)); g.drawText(i == 0 ? "DRUMS" : "BARS", t, juce::Justification::centred, false); }
}
void Panel::view(int which)
{
    if ((which == 1) == bars) return;
    bars = which == 1; proc.view = which; window.keys(false); bench.keys(false); for (auto *c : controls) c->setVisible(c->fits(bars)); window.setVisible(!bars); bench.setVisible(bars); shown = -1; if (lastScale > 0) fit(lastScale, lastNear); repaint();
}

Panel::Panel(KlapperProcessor &p) : proc(p), window(*this), bench(*this), views(*this), screen(*this)
{
    setSize(W, H); setOpaque(true);
    { const auto m = pics::data("BarlowSemiBold_ttf"); face = juce::Typeface::createSystemTypefaceFor(m.getData(), m.getSize()); }
    window.setBounds(getLocalBounds()); addAndMakeVisible(window); bench.setBounds(getLocalBounds()); addChildComponent(bench); views.setBounds(656, 826, 188, 41); addAndMakeVisible(views); screen.setBounds(DISPLAY); addAndMakeVisible(screen);
    auto pearl = [&](int pr, int v, juce::Point<int> at, juce::Rectangle<int> r) { addAndMakeVisible(pearls.add(new Pearl(*this, pr, v, at, r))); };
    pearl(SAG, 0, { 500, 893 }, { 464, 868, 72, 74 }); pearl(TAPE, 0, { 1000, 893 }, { 964, 868, 72, 74 });
    for (int i = 0; i < KNOBS; i++) addAndMakeVisible(controls.add(new Control(*this, rowK[i], (float)col(i))));
    for (int i = 0; i < KNOBS; i++) if (rowB[i] != rowK[i]) addChildComponent(controls.add(new Control(*this, rowB[i], (float)col(i))));
    help.withManual(kManual, "KLAPPERSCHLANGE"); help.setBounds(253, 892, 27, 27); addAndMakeVisible(help); kofi.setBounds(286, 892, 27, 27); addAndMakeVisible(kofi);
    tag = pics::load("swtdr34mztag_png");
    entry.setBounds(NAME.reduced(2, 2)); entry.setFont(juce::Font(juce::FontOptions(face)).withHeight(20)); entry.setJustification(juce::Justification::centred); entry.setInputRestrictions(24); entry.setSelectAllWhenFocused(true); entry.setTextToShowWhenEmpty("NAME", AMBER.withAlpha(0.4f));
    entry.setColour(juce::TextEditor::backgroundColourId, Colour(0xff17100a)); entry.setColour(juce::TextEditor::outlineColourId, AMBER.withAlpha(0.5f)); entry.setColour(juce::TextEditor::focusedOutlineColourId, AMBER); entry.setColour(juce::TextEditor::textColourId, INK); entry.setColour(juce::TextEditor::highlightColourId, AMBER.withAlpha(0.35f)); entry.setColour(juce::TextEditor::highlightedTextColourId, juce::Colours::white);
    entry.onReturnKey = [this] { done(true); }; entry.onEscapeKey = [this] { done(false); }; addChildComponent(entry);
    if (proc.view.load() == 1) view(1);
    startTimerHz(60);
}
bool Control::fits(bool bars) const { const auto &row = bars ? rowB : rowK; return std::find(std::begin(row), std::end(row), param) != std::end(row); }
/* a section: the knobs under its name, the name itself is the click */
std::vector<szoom::Section> Panel::sections()
{
    std::vector<szoom::Section> v;
    for (auto q : { std::pair<int, int> { 0, 4 }, { 5, 9 }, { 10, 12 } }) {
        const float x0 = (float)col(q.first) - 52, x1 = (float)col(q.second) + 52, m = (x0 + x1) / 2, top = juce::jmin(place::rim(x0), place::rim(x1), place::rim(juce::jlimit(x0, x1, 750.0f))) - 90, low = juce::jmax(place::rim(x0), place::rim(x1)) + 106;
        v.push_back({ { x0, top, x1 - x0, low - top }, juce::Rectangle<float>(0, 0, 104, 24).withCentre({ m, place::rim(m) + 103 }) }); }
    return v;
}
void Panel::fit(double s, double near)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; bool changed = zoomed != (near > 0); zoomed = near > 0; near = juce::jmin(near, 2.0); lastScale = s; lastNear = near; const int v = view(); auto &pl = plain[v], &cl = closer[v];
    if (std::abs(s - pl.px) > 1e-4) { if (bars) bench.fit(at(W), at(H)); else window.fit(at(W), at(H)); make(pl, s, bars); changed = true; }
    if (zoomed && near <= s) near = s;
    if (zoomed && std::abs(near - cl.px) > 1e-4) { make(cl, near, bars); changed = true; }
    if (changed) { window.repaint(); bench.repaint(); }
}
void Panel::make(Look &l, double s, bool bars)
{
    auto at = [s](int v) { return juce::jmax(1, juce::roundToInt(v * s)); }; l.px = s; juce::Image m[4];
    pics::each(4, [&](int i) { m[i] = i == 0 ? pics::image(pics::sized(bars ? "bars_jpg" : "scene_jpg", at(W), at(H))) : pics::image(pics::sized((bars ? "bscrews" : "screws") + juce::String(i) + "_jpg", at(W), at(200))); });
    l.all = pics::finished(m[0]); for (int i = 0; i < 3; i++) l.screws[i] = pics::finished(m[i + 1]);
}
juce::String Panel::line() const { return shown >= 0 ? juce::String(DEF[shown].name) + "   " + shownAs(shown, proc.value(shown)) : note.isNotEmpty() ? note : soundName(); }
void Screen::paint(juce::Graphics &g)
{
    g.setOrigin(-getX(), -getY()); const auto r = DISPLAY.toFloat(); g.setGradientFill(juce::ColourGradient(Colour(0xff17110a), r.getCentreX(), r.getCentreY(), Colour(0xff080503), r.getX(), r.getY(), true)); g.fillRoundedRectangle(r, 3);
    const juce::String t = panel.line();
    { auto f = juce::Font(juce::FontOptions(panel.face)).withHeight(21).withExtraKerningFactor(0.06f); const float w = juce::GlyphArrangement::getStringWidth(f, t), room = (float)NAME.getWidth() - 8; if (w > room) f = f.withHeight(juce::jmax(12.0f, 21 * room / w)); g.setFont(f); }
    for (int i = 0; i < 8; i++) { const float a = (float)i * juce::MathConstants<float>::pi / 4; g.setColour(AMBER.withAlpha(0.055f)); g.drawText(t, NAME.toFloat().translated(2.2f * std::cos(a), 2.2f * std::sin(a)), juce::Justification::centred, false); }
    g.setColour(INK); g.drawText(t, NAME, juce::Justification::centred, false);
    auto arrow = [&](juce::Rectangle<int> b, float d) { const auto c = b.getCentre().toFloat(); juce::Path p; p.addTriangle(c.x - d * 4, c.y - 7, c.x - d * 4, c.y + 7, c.x + d * 7, c.y); g.setColour(AMBER.withAlpha(0.9f)); g.fillPath(p); };
    arrow(PREV, -1); arrow(NEXT, 1);
    g.setColour(AMBER.withAlpha(0.8f)); g.setFont(juce::Font(juce::FontOptions(panel.face)).withHeight(14).withExtraKerningFactor(0.06f)); g.drawText(panel.asking() ? "OK" : "SAVE", SAVE, juce::Justification::centred, false); g.drawRoundedRectangle(SAVE.toFloat().withSizeKeepingCentre(46, 20), 4, 1.0f);
    { juce::Graphics::ScopedSaveState s(g); juce::Path c; c.addRoundedRectangle(r, 3); g.reduceClipRegion(c); g.setGradientFill(juce::ColourGradient(juce::Colours::white.withAlpha(0.10f), r.getX() + 60, r.getY(), juce::Colours::transparentWhite, r.getX() + 90, r.getBottom() + 6, false)); g.fillRect(r);
      g.setGradientFill(juce::ColourGradient(juce::Colours::black.withAlpha(0.55f), 0, r.getY(), juce::Colours::transparentBlack, 0, r.getY() + 7, false)); g.fillRect(r); }      /* the frame's own shade on the glass */
}
void Panel::show(int p) { shown = p; screen.repaint(); }
void Panel::say(const juce::String &t, double ms) { note = t; noteEnd = juce::Time::getMillisecondCounterHiRes() + ms; screen.repaint(); }
/* the row: the built-in sounds, then the player's own */
void Panel::step(int d)
{
    done(false); const auto own = userpresets::names(); const int f = proc.getNumPrograms(), n = f + own.size(); const auto u = proc.userName(); const int at = u.isNotEmpty() && own.contains(u) ? f + own.indexOf(u) : proc.program.load(), to = (at + d + n) % n;
    if (to < f) proc.setCurrentProgram(to); else userpresets::load(proc, own[to - f]);
}
void Panel::askName() { entry.setText(proc.userName(), false); entry.setVisible(true); entry.grabKeyboardFocus(); screen.repaint(); }
void Panel::done(bool keep)
{
    if (!entry.isVisible()) return;
    const auto t = entry.getText(); if (keep && t.trim().isEmpty()) return;
    entry.setVisible(false); screen.repaint();
    if (keep) { note = userpresets::save(proc, t, proc.userName()).isNotEmpty() ? "SAVED" : "NOT SAVED"; noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; }
}
void Panel::menu()
{
    enum { ASK = 1, OVER, DEL, OPEN, FACTORY = 100, OWN = 1000 }; const auto u = proc.userName(); const auto own = userpresets::names(); juce::PopupMenu m;
    for (int i = 0; i < proc.getNumPrograms(); i++) m.addItem(FACTORY + i, proc.getProgramName(i), true, u.isEmpty() && i == proc.program);
    if (!own.isEmpty()) { m.addSectionHeader("YOUR SOUNDS"); for (int i = 0; i < own.size(); i++) m.addItem(OWN + i, own[i], true, own[i] == u); }
    m.addSeparator(); if (u.isNotEmpty()) m.addItem(OVER, "Save \"" + u + "\""); m.addItem(ASK, "Save as..."); if (u.isNotEmpty() && own.contains(u)) { juce::PopupMenu d; d.addItem(DEL, "Yes, delete it"); m.addSubMenu("Delete \"" + u + "\"", d); } m.addItem(OPEN, "Open the folder");
    juce::Component::SafePointer<Panel> me(this);
    m.showMenuAsync(juce::PopupMenu::Options().withTargetComponent(this).withTargetScreenArea(localAreaToGlobal(DISPLAY)), [me, own, u](int r) {
        if (me == nullptr || r == 0) return;
        auto &p = me->proc;
        if (r >= OWN) userpresets::load(p, own[r - OWN]);
        else if (r >= FACTORY) p.setCurrentProgram(r - FACTORY);
        else if (r == ASK) me->askName();
        else if (r == OVER) { me->note = userpresets::save(p, u, u).isNotEmpty() ? "SAVED" : "NOT SAVED"; me->noteEnd = juce::Time::getMillisecondCounterHiRes() + 1300; me->screen.repaint(); }
        else if (r == DEL) { userpresets::file(u).moveToTrash(); p.setCurrentProgram(p.program); }
        else if (r == OPEN) { userpresets::folder().createDirectory(); userpresets::folder().startAsProcess(); }
    });
}
juce::String Panel::at(juce::Point<int> p) const { return SAVE.contains(p) ? "SAVE" : NAME.contains(p) ? "THE DISPLAY" : ""; }
void Screen::mouseDown(const juce::MouseEvent &e)
{
    const auto at = e.getPosition() + getPosition();
    if (SAVE.contains(at)) { if (panel.asking()) panel.done(true); else panel.askName(); }
    else if (PREV.contains(at)) panel.step(-1);
    else if (NEXT.contains(at)) panel.step(1);
    else panel.menu();
}
void Help::paint(juce::Graphics &g)
{
    const auto c = getLocalBounds().toFloat().reduced(1); const bool over = isMouseOver();
    g.setColour(Colour(0xff0b1012).withAlpha(over ? 1.0f : 0.85f)); g.fillEllipse(c); g.setColour(Colour(0xffffa94a).withAlpha(over ? 1.0f : 0.8f)); g.drawEllipse(c.reduced(0.6f), 1.2f);
    g.setFont(juce::Font(juce::FontOptions(c.getWidth() * 0.68f, juce::Font::bold))); g.drawText("?", c.translated(0, -0.3f), juce::Justification::centred);
}
void Panel::tick(float dt)
{
    if (proc.view.load() != view()) view(proc.view.load());      /* a project was loaded */
    window.step(dt); bench.step(dt); for (auto *k : pearls) k->tick(dt);
    for (auto *c : controls) { if (!c->isVisible()) continue; auto *p = proc.param(c->param); if (std::abs(p->getValue() - c->drawn) > 1e-5f) { c->repaint(); if (bars) bench.repaint(c->getBounds()); else window.repaint(c->getBounds()); if (c->param == shown) screen.repaint(); } else if (proc.midiLearn.isLearning(p->getParameterIndex())) c->repaint(); }
    if (note.isNotEmpty() && juce::Time::getMillisecondCounterHiRes() > noteEnd) { note = {}; screen.repaint(); }
    if (const auto now = soundName(); seen != now) { seen = now; screen.repaint(); }
}
void Panel::timerCallback() { const double now = juce::Time::getMillisecondCounterHiRes(); const float dt = last > 0 ? (float)juce::jlimit(0.001, 0.05, (now - last) * 0.001) : 0.016f; last = now; tick(dt); }

KlapperEditor::KlapperEditor(KlapperProcessor &p) : AudioProcessorEditor(p), panel(p), zoom(*this, panel, Panel::W, Panel::H, Colour(0xffffa94a), Colour(0xffffa94a)), proc(p)
{
    addAndMakeVisible(panel); zoom.setSections(Panel::sections());
    setResizable(true, true); setResizeLimits(Panel::W * 2 / 5, Panel::H * 2 / 5, Panel::W * 2, Panel::H * 2); getConstrainer()->setFixedAspectRatio((double)Panel::W / Panel::H);
    const bool kept = proc.uiScale > 0.1; double s = kept ? proc.uiScale : winsize::last(0);
    if (auto *d = juce::Desktop::getInstance().getDisplays().getPrimaryDisplay()) { const auto a = d->userArea; const double part = s > 0.1 ? 0.92 : 0.70, most = juce::jmin(a.getWidth() * part / Panel::W, a.getHeight() * part / Panel::H); s = s > 0.1 ? juce::jmin(s, most) : juce::jmin(1.0, most); }
    if (s <= 0.1) s = 0.8;
    s = juce::jlimit(0.4, 2.0, s); setSize(juce::roundToInt(Panel::W * s), juce::roundToInt(Panel::H * s)); ready = true; sharp();
    tips = std::make_unique<swtd::Tips>(this, "klapperschlange", kTips);
    tips->setFinder([this](juce::Component &c, juce::Point<int> at) {
        swtd::Found f; if (auto *k = dynamic_cast<ks_ui::Control *>(&c)) { f.param = proc.param(k->param); f.label = DEF[k->param].name; }
        else if (auto *b = dynamic_cast<ks_ui::Pearl *>(&c)) f.label = DEF[b->param].name;
        else if (&c == &panel.window) f.label = Scene::tab().contains(at) ? "KEYS" : "THE DRUMS";
        else if (&c == &panel.bench) f.label = Scene::tab().contains(at) ? "KEYS" : panel.bench.plateAt(at.toFloat()) > 0 ? "BRASS PLATE" : panel.bench.showsKeys() && Bench::wide().contains(at) ? "BARS ON ALL KEYS" : "THE BARS";
        else if (&c == &panel.views) f.label = "DRUMS | BARS";
        else if (&c == &panel.screen) f.label = panel.at(at + panel.screen.getPosition());
        return f; });
    values = std::make_unique<swtd::ValueEntry>(this, *tips);
    welcome::firstRun("KLAPPERSCHLANGE", false);
    if (welcome::pending("KLAPPERSCHLANGE")) {
        welcome::Card::Info i; i.plugin = "KLAPPERSCHLANGE"; i.title = "Klapperschlange"; i.signature = { "CANYON STORM", "DRY BONES", "MOON RITUAL" }; i.glow = Colour(0xffffa94a);
        card = std::make_unique<welcome::Card>(i); card->onClose = [me = juce::Component::SafePointer<KlapperEditor>(this)] { if (me != nullptr) me->card.reset(); }; addAndMakeVisible(*card); card->setBounds(getLocalBounds());
    }
}
KlapperEditor::~KlapperEditor() { stopTimer(); if (proc.uiScale > 0.1) winsize::remember(proc.uiScale); }
double KlapperEditor::wanted() const
{
    double screen = 1; if (auto *d = juce::Desktop::getInstance().getDisplays().getDisplayForRect(getScreenBounds())) screen = d->scale;
    return juce::jlimit(0.3, 2.5, (double)getWidth() / Panel::W * screen * (double)juce::jmax(0.1f, juce::Component::getApproximateScaleFactorForComponent(this)));
}
void KlapperEditor::timerCallback()      /* also when the window moves to a screen with other pixels */
{
    const double s = wanted(), near = zoom.zoomedSection() < 0 ? 0.0 : s * panel.getTransform().mat00 * Panel::W / juce::jmax(1, getWidth());
    if (std::abs(near - nearBefore) < 1e-4) panel.fit(s, near);      /* (under way to a section: wait) */
    nearBefore = near; startTimer(150);
}
void KlapperEditor::resized()
{
    const float s = (float)getWidth() / (float)Panel::W; panel.setTopLeftPosition(0, 0); zoom.resized(); if (card != nullptr) card->setBounds(getLocalBounds());
    if (ready) { proc.uiScale = s; startTimer(160); }       /* while it is drawn larger the pictures only stretch */
}
