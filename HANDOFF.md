# HANDOFF - KLAPPERSCHLANGE (percussion, calculated, no samples)

## State (24.12.2026)
- Sound only, listening round 1 is out: one example, first single strokes, then a played part with rolls. No plugin, no panel, no PR yet.
- One plugin for everything: the deep world first (timpani, bass drum, giant drum, gong), then marimba, vibraphone, kalimba, tubular bells.

## Code
- `core/` = the shared core of FLUEGELSCHLAG, unchanged. `src/Struck.h` = one struck thing (drum or gong). `src/Measured.h` is written by the tools, never by hand.
- `tools/render.cpp` plays a list of strokes: `g++ -std=c++17 -O3 -ffast-math -o /tmp/render tools/render.cpp`, then `python3 tools/demo.py OUT.mp3`.
- Measuring: `gcc -O3 -march=native -ffast-math -shared -fPIC -o tools/modal_c.so tools/modal_c.c -lm`; `drums.py REF MODELS`, `gong.py REF MODELS`, `export.py MODELS src/Measured.h`; `check.py REF` = ours against real, band by band.
- REF holds sparse clones of VCSL and VSCO-2-CE (both CC0). VCSL also has marimba, vibraphone, kalimba, tubular bells, frame drum, more timpani.

## Learned
- Hard strokes start 4-8 % sharp and sink within 0.1-0.2 s: straighten the recording before measuring, bend it back in the engine (`tight`).
- All strokes of one drum share their resonances; only level and phase differ. Different takes are tuned differently (up to 3.5 %): bring them together first, mind the sign.
- Never let a high resonance ring longer than a low one: that is hiss of the recording.
- Gong: single lines only below 1.1 kHz. Above, bands fed with a swell in three steps; anything faster hisses at once.
- Rolls are played at the rim (`edge`), otherwise the ground tone piles up.

## Open
- Feedback on round 1. Check rolls against `bassdrum_roll_*` and `Timpani 1/Roll`.
- Later: MIDI map, mallet hardness, damping by hand, timpani pedal (pitch wheel: `tune` is still fixed per drum), then plugin with workflows on `main` first (standard, section 5).
- Avoid piercing highs.
