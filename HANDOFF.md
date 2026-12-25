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

## Open
- Feedback of the first users.
- Then marimba, vibraphone, kalimba, tubular bells (measuring tools are ready, VCSL has them).

## In progress on branch `mallets`: marimba, vibraphone, tubular bells, kalimba
- Sound core done, not yet in the plugin: `src/Mallets.h` (44 notes, numbers only, namespace `ks::mallets`), played by `Struck` (`bar`, `discs()` = vibraphone motor). `Kit` and the panel do not know them yet.
- Tools: `mallets.py` measures (VCSL, CC0) -> `export_mallets.py` -> `check_mallets.py REF` compares with the recordings -> `demo_mallets.py OUT.mp3` listening example (needs `/tmp/render` from `render.cpp`).
- Tubes sound an octave below their fourth line; `Thing.note` is the heard pitch. Bars have one stroke per strength (no pairs).
- Next: okay for the sound, then keys (plan: drums stay below C3, bars from C3 up), motor/pedal controls, panel pictures in the same close-up quality, test version (`test` + `hold`).
