# HANDOFF - KLAPPERSCHLANGE (percussion, calculated, no samples)

## State (25.12.2026)
- Released as 1.0 (VST3, AU, LV2, Standalone): timpani, bass drum, taiko, gong, the snake's rattle. Card and manual are on the homepage.
- Decisions so far: close-up picture without a panel, knobs are the tuning screws of a huge kettle; TAPE is a lamp with four steps like SAG; the lamps' names stand below them; no CLEAN UP switch (automatic, the sustain pedal keeps everything ringing); RATTLE is zero by default.

## Code
- `core/` = shared core of FLUEGELSCHLAG, unchanged. `src/Struck.h` one struck thing, `src/Kit.h` the player (keys, rolls, pedal, hand, mix), `src/Rattle.h` the snake, `src/Measured.h` is written by the tools.
- `src/PluginEditor.*`: `Scene` mixes the pictures (light over the picture at rest), `Control` draws only the inlay of a knob, `place::` = where things are, the same numbers as `tools/design/macro.py`.
- Tests: `cmake -S . -B build -DKS_TOOLS=ON`, targets `ks_engine_test`, `ks_test` (with xvfb, writes pictures).

## Pictures
- Scene: `tools/design/macro.py` (Blender as Python module, `pip install bpy`), quick look: `python3 macro.py OUT 50 20 draft` (4 min on two cores), a part at full size: `... 100 24 draft X Y W H NAME`.
- All pictures: push to a branch `art/...`, `.github/workflows/art.yml` renders 27 parts side by side. Then `gh run download RUN -D DIR`, put the contents of all parts into one folder (keep the `PATCH_x_y_w_h` folders, they say where a part belongs), `python3 compose.py FOLDER ../../res/gui ../../src/Pieces.h`.
- After moving a drum: `python3 macro.py ../../src/Where.h 100 1 where` first (outlines for the mouse).

## Learned
- Hard strokes start 4-8 % sharp and sink within 0.1-0.2 s. All strokes of one drum share their resonances. Never let a high resonance ring longer than a low one: that is hiss of the recording.
- Gong: single lines only below 1.1 kHz, above it bands fed with a swell in three steps.
- Hides: no veins with relief and no strong clouds, it turns into marble at once. Pores and fine fibres make it skin.
- Knobs: light and wear stay where they are, only the knurl (four pictures within a tooth) and the inlay turn.

- A stroke must never take from what still rings (no resting mallet, no cancelling): `join` and `warm` in `Struck.h`, tested for every drum and pace.

## The bars (branch `mallets`, waiting for an okay as test version)
- Marimba, vibraphone, tubular bells, kalimba on the keys from C3 (60) up, parameter `bars` (0 = none: the big drums as in 1.0; projects and own sounds without it load 0), `wide` = on all keys, `level`, `motor`, `speed`, `buzz`. The view (DRUMS | BARS) is kept in the project, not a parameter.
- Sound: `tools/mallets.py` measures (VCSL, CC0) -> `export_mallets.py` -> `src/Mallets.h`; `check_mallets.py REF` compares, `demo_mallets.py` plays. `Struck` (`bar`, `discs()`), `Kit::Bar`, `src/Buzz.h`. Tubes sound an octave below their fourth line.
- Picture: `tools/design/bars.py` is run by `macro.py` when `VIEW=bars`; push to a branch `art/bars...` renders its parts (names `b_...`), `compose_bars.py FOLDER ../../res/gui ../../src/BarsPieces.h`; after moving something first `VIEW=bars python3 macro.py ../../src/BarsWhere.h 100 1 where`. The letters on the marimba were rendered later as PATCH folders, a full run contains them.
- `Bench` in the editor: 48 lights (yellow, red when they die down), `bpush` trembling bars, `bsway` bells, `bdisc` the turning disc.

## Open
- His okay for the bars, then: independent check, homepage picture + manual (`content.py`), release.
- Not tried: a real DAW, a real Mac.
