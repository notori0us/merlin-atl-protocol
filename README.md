<p align="center">
  <img src="images/merlin-masthead.png" alt="AT&amp;T MERLIN Communications System, the masthead of the 1985 Administration Manual" width="260">
</p>

# AT&T MERLIN ATL protocol

This repository contains the ongoing results of a "black box" reverse engineering effort for an AT&T (later Lucent or Avaya) MERLIN telephone. As of writing, that's around 120+ captures and hundreds of thousands of frames.

To achieve this, I've used 4 different models of voice terminal, connected to a MERLIN 410 base unit with Feature Package 2. The later MLX (MERLIN Legend) and 4400 (Magix) phones use other protocols and are not covered.

![Scope trace of one poll: a 24-bit control frame, a 98 microsecond gap, a 24-bit status frame](images/one-poll.svg)

Overall, the signaling protocol is quite simple:
1. Every 25 ms the control unit sends the phone a 16-bit control word and the phone
answers with a 16-bit status word.
2. **The control unit sends a Control Word:** This can set a lamp, switch the speaker on, or sound a ring.
3. **The voice terminal replies with a Status Word:** This reports the hook switch, the T/P switch, and the key that is being pressed.

This means MERLIN classic phones have the following properties worth knowing:
1. All call logic is in the control unit.
2. Audio is analog on separate pairs.
3. Essentially all logic, from ring preference (and cadence) to sending DTMF tones, is done by the control unit and not the voice terminal.
4. The voice terminal is essentially stateless.

Here's a breakdown of the pins:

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
5. [How the control unit behaves](docs/05-control-unit-behavior.md)
6. [Sounds](docs/06-sounds.md)
7. [Walkthroughs](docs/07-walkthroughs.md): annotated captures
8. [Open questions](docs/08-open-questions.md)

[Glossary](docs/glossary.md) · [Method and sources](docs/method-and-sources.md) ·
[Reference code](reference/merlin_atl.py)

## AI Disclosure

This was a... tedious exercise. AI tooling was used extensively in scenario modeling and data collection. Manual verification was done in many situations, but I have not independently verified _everything_. 

To assist with that, statements generally will carry labels that tell us if we actually saw it and verified it or not:

- *No label*: measured in two or more captures.
- **Seen once**: measured in a single capture or reading.
- **Inferred**: concluded from measurements, not measured itself.
- **Documented**: from an AT&T manual or patent, not checked on the bench.
- **Unknown**: listed in [open questions](docs/08-open-questions.md).

## Status

Everything here comes from passive capture, and I haven't driven a handset with this yet.
