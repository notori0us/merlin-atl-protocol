# Method and sources

[← Glossary](glossary.md) · [README](../README.md)

**In short:** no document gives the pinout, the word formats or the CRC. All three were
measured. The manuals describe features and procedures only, and one patent describes
the framing.

## The bench

| Item | What |
|---|---|
| Control unit | AT&T Merlin 410 with a Feature Package 2 cartridge |
| Phones | BIS-34D (34 buttons, display, speakerphone). BIS-10. A classic 10-button set. A classic 34-button set without display (on the tap once) |
| Outside lines | Two ports of a modern analog telephone gateway, for test calls |
| Scope | Digilent Analog Discovery 3, two channels, 400 kS/s for the data pair |
| Tap | Two 8-pin screw-terminal breakouts back to back, so every pin can be probed with a phone in circuit |
| Sound | A laptop microphone beside the phone, for rings and beeps |

Everything was **passive**. The scope listened. Nothing drove the data pair.

## How it was worked out

1. **Pins.** A meter on an empty jack found the -48 V. The scope found which pair
   carries bursts every 25 ms and which pairs carry audio.
2. **Framing.** The bursts matched patent US 4,454,383: 24 bits at 40 kbit/s, a poll and
   a reply.
3. **The CRC.** Solved from three captured frames plus the one example frame printed in
   a later AT&T patent. Then confirmed on every frame since.
4. **Words.** One thing at a time: press a key, watch the status word. Make a call, watch
   the lamp words. Each button and each feature got its own capture.
5. **Behaviour.** About 160 scripted scenarios, each captured and read back: every
   feature the manuals describe that the bench could exercise.
6. **Sounds.** Each alert word matched to its sound by recording the data pair and a
   microphone together. Pitches and patterns measured from the recordings.
7. **Checks.** Every claim was read back against a raw capture. Differences between two
   situations were only accepted with a control capture under the same settings.

## How much data

| | |
|---|---|
| Data-pair captures | 124 recordings, 3 seconds to about 4 minutes each |
| Frames decoded | 722,380, with no CRC mismatch |
| Microphone and audio-pair recordings | about 50 |
| Lamp looks | two videos at 30 frames per second, aligned to the data pair |
| When | November and December 2026 |

## Patents

| Patent | Subject | What it gave |
|---|---|---|
| US 4,454,383 (Judd, filed 1982) | "Asynchronous data transmission method and circuitry" | The link layer: frame length, bit rate, levels, timing, termination, the phone's validity checks. Not the check algorithm, not the meaning of any bit |
| US 4,477,697 (Judd et al., filed 1982) | "Method and circuitry for encoding telephone ringing signals" | The ring frame and an 8-bit ring word. See the [hypothesis](08-open-questions.md#is-the-alert-code-the-patents-ring-word) |
| US 4,560,837 (Carson et al., filed 1983) | "Call transfer method and circuitry" | Names for the lamp patterns and their timings |
| US 4,629,832 (Carson et al., filed 1984) | "Communication system administration method and circuitry" | The mode switch and administration |
| US 5,048,080 (Bell et al., filed 1990) | "Control and interface apparatus for telephone systems" | One example frame: data `0x0005`, check `0x14`. It fits the CRC found here |
| US 5,097,501 (Kutzavitch, filed 1990) | "Key telephone interface" | The same framing, probably on a later system (**inferred**) |

Only the first was read in full with its figures. The others were read in part, so
treat anything attributed to them as **documented**, not checked.

## Manuals

| Manual | What it gave |
|---|---|
| MERLIN Administration Manual, Feature Package 2 (999-504-136 IS, 1985) | Default button layouts, administration procedures, feature list |
| MERLIN User's Guide, Feature Package 2 (999-500-136 IS, 1985) | Programming codes and procedures for each phone |
| Service and Maintenance Manual, Models 410 and 820 (518-600-012 IS, 1985) | Hardware, switches, wire colours, power limits. Nothing electrical about the link |
| Installation Guide, Models 206 and 410 (518-600-000 IS, 1986) | Switches and power limits. No pinout |
| AT&T System 25 Reference Manual | A different control unit with related phones. Cross-reference only |

None of the four Merlin manuals mentions a display phone. The System 25 manual does, for
its later release. With Feature Package 2 the BIS-34D's display
appears to be just a clock kept in the phone (**inferred** from silence on the wire and
in the manuals).

## Limits

- **One system.** One 410, one feature cartridge, four phone models.
- **Passive.** No tolerance has been tested and no unseen code has been tried.
- **A homemade tap.** It occasionally weakened frames. Those cases are called out where
  they matter.
- **Lost programming.** This 410 forgets its programming at power-off, most likely
  because the memory battery in its cartridge is worn out (**inferred**). No manual read
  so far says what a healthy unit retains.
- **Sound by laptop microphone.** Timing and pitch are good. Loudness is only comparable
  within one recording, and the ringer's timbre was not captured.
- **Feature names** follow the manuals. Where the manuals and the bench disagree (the
  "beep every minute" is a ring every 62.8 s) the bench wins.
