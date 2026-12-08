# AT&T Merlin ATL protocol

The signalling between a classic AT&T Merlin control unit (206, 410, 820) and its
phones, measured on a Merlin 410 with Feature Package 2 and four phone models. MLX
(Merlin Legend) and 4400 (Magix) phones use other protocols and are not covered.

![Scope trace of one poll: a 24-bit control frame, a 98 microsecond gap, a 24-bit status frame](images/one-poll.svg)

Every 25 ms the control unit sends the phone a 16-bit control word and the phone
answers with a 16-bit status word. The control word sets a lamp, switches the
loudspeaker or sounds a ring. The status word reports the hook switch, the T/P switch
and the key that is down. All call logic is in the control unit. Audio is analog on
separate pairs.

| | |
|---|---|
| Jack | 8 pins: 1-2 data, 3 = -48 V, 6 = ground, 4-5 speech, 7-8 paging audio |
| Data pair | 40 kbit/s, three levels, about ±1.45 V differential around a 2.35 V idle (levels **seen once**) |
| Frame | 16 data bits + CRC-8 (polynomial `0x9B`, init `0xFF`, final XOR `0xFF`), MSB first |
| Poll | every 25.00 ms, reply about 90 µs after the control frame |
| Control word | phase bit, 8-bit address, 4-bit value. `81`-`AC` lamps, `18` loudspeaker, `10` filler, `00XY` alert |
| Status word | bit 8 off hook, bit 10 P, bit 11 T, low byte key code (`42` / `43` = no key) |

## Contents

1. [Wiring and signals](docs/01-wiring-and-signals.md)
2. [Frames and polling](docs/02-frames-and-polling.md)
3. [Control words](docs/03-control-words.md): lamps, loudspeaker, rings
4. [Status words](docs/04-status-words.md): hook, switch, key codes
5. [How the control unit behaves](docs/05-control-unit-behaviour.md)
6. [Sounds](docs/06-sounds.md)
7. [Walkthroughs](docs/07-walkthroughs.md): annotated captures
8. [Open questions](docs/08-open-questions.md)

[Glossary](docs/glossary.md) · [Method and sources](docs/method-and-sources.md) ·
[Reference code](reference/merlin_atl.py)

## Evidence labels

Statements are measured in two or more captures unless labelled:

- **Seen once**: measured in a single capture or reading.
- **Inferred**: concluded from measurements, not measured itself.
- **Documented**: from an AT&T manual or patent, not checked on the bench.
- **Unknown**: listed in [open questions](docs/08-open-questions.md).

## Status

Everything here comes from passive capture of one system. Nothing has been driven by
home-made hardware yet, so timing tolerances and codes the 410 never sends are untested.
