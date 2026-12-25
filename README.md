# KLAPPERSCHLANGE

Struck instruments, calculated: five timpani, bass drum, taiko and gong, and a rattlesnake that came for the vibrations. No samples. VST3, AU, LV2 and Standalone.

![the panel](docs/panel.png)

Every drum is one skin that keeps moving when the next stroke comes, so a roll never repeats itself. A hard stroke tightens the skin and the tone sinks back. The gong passes its energy on from the low tones to the high ones, as a real one does.

## Playing

| Keys | |
| --- | --- |
| C1 to B2 | timpani, two octaves in tune |
| below and above, in every octave | C D bass drum, C# its rim, D# muted; E F taiko, F# its rim; G A gong, B a hard mallet, G# a hand stops it; A# stops everything |

The mod wheel or aftertouch rolls every held key, the pitch wheel is the pedal of the timpani, every drum rings out by itself (DAMP puts a hand on it when you let go, the sustain pedal keeps it away). With the mouse: click a drum, hold to roll.

## Measured, not recorded

The numbers in `src/Measured.h` were measured on recordings from [VCSL](https://github.com/sgossner/VCSL) and [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) by Versilian Studios (CC0). No recording is part of the plugin.

## Building

`git clone --recursive`, then `cmake -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --config Release`. The pictures are rendered by `tools/design`.

Unofficial and independent. GPL-3.0-or-later.
