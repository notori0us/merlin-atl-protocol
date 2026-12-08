# 6. Sounds

[← 5. How the control unit behaves](05-control-unit-behaviour.md) · [README](../README.md) · next: [7. Walkthroughs →](07-walkthroughs.md)

**In short:** there are two kinds of sound in a MERLIN.

- **Rings and beeps** come from the phone's own ringer. The phone builds them from one
  command word each. Nothing travels on an audio pair.
- **Everything heard in the handset or loudspeaker** (dial tone, ringing tone, busy,
  the announce beep, touch-tones, speech) is analog audio made or switched in the
  control unit.

The control unit does all the timing. The phone never repeats a sound on its own.

## The phone's ringer

### Three pitches

| Name here | Frequency | How sure |
|---|---|---|
| **M** (medium) | 757.6 Hz | measured |
| **H** (high) | 1077.6 Hz | measured |
| **L** (low) | 538.8 Hz | **inferred** as H ÷ 2. Read directly as 537 to 538 Hz |

Each is a square-like wave.

A **beep** is a steady M tone.

A **ring** is "warbled": the tone is switched fully on for half a period and fully off
for the other half, about 20 times a second, with no change of pitch. One period is
50.16 ms for M and 50.11 ms for H and L. That is 38 cycles of M, 54 of H or 27 of L
(**inferred**), so tone and warble come from one counter.

### One ring frame

Every ring is built on a 1.2 s frame in two halves of 0.6 s. The alert type picks the
first half. The ring choice fills the second half as three slots of 0.2 s.

```text
        0 s                    0.6 s      0.8 s      1.0 s      1.2 s
        ├───────────────────────┼──────────┼──────────┼──────────┤
        │       first half      │  slot 1  │  slot 2  │  slot 3  │
        └───────────────────────┴──────────┴──────────┴──────────┘
 0F     │ M  M  M  M  M  M  M  M│  by ring choice                │   outside ring
 17     │ M  M  M ·  ·  ·  ·  · │  by ring choice                │   transfer ring
 03     │ ·  ·  ·  ·  ·  ·  ·  ·│  by ring choice                │   program reminder
```

Some codes drawn to scale:

![Ring patterns of seven alert codes on a 1.2 second time axis](../images/ring-patterns.svg)

Type `17` sounds M for the first 0.2 s only. The frame is measured for the recorded
codes and **inferred** as a general rule.

### The eight ring choices

The ring choice is a 3-bit number. Bit 0 sets slot 1, bit 1 slot 2, bit 2 slot 3:
0 = L, 1 = H. Choice 4, the factory default, is the exception: M in all three slots.

| Ring choice | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Slots 1 2 3 | L L L | H L L | L H L | H H L | M M M | H L H | L H H | H H H |
| Outside ring code | `0F` | `2F` | `4F` | `6F` | `8F` | `AF` | `CF` | `EF` |
| Reminder code | `03` | `23` | `43` | `63` | `83` | `A3` | `C3` | `E3` |

All eight reminder codes were recorded. Of the outside and transfer rings, only choices
1 and 4 were (`2F`, `8F`, `37`, `97`). The rest of that row follows from the rule.

Because the default has M in every slot, the default outside ring sounds like one plain
1.2 s warble.

### Every alert code

| Code | What is heard | Level |
|---|---|---|
| `8F` | A 1.2 s ring | full |
| `8B` | The `8F` ring | quiet, −10 dB |
| `97` | A 0.2 s burst, silence until 0.6 s, then a 0.6 s burst | full, 4 to 5 dB under `8F` |
| `93` | The `97` figure | quiet, −9.5 dB |
| `83` | 0.6 s of silence, then a 0.6 s ring | quiet, −13 to −15 dB |
| `96` | One short warbled ring, 0.2 to 0.27 s. AT&T calls it a beep. It is a ring | full |
| `92` | The `96` figure | quiet, −9 to −10 dB |
| `0E` | One beep of 0.587 s, steady M | full |
| `0A` | The `0E` beep. From the ringer, even though the phone is off hook | quiet, −12 to −13 dB |
| `05` | Steady M for as long as the sender holds the button | full, 3.5 dB under `8F` |
| `01` | As `05` | quiet, −12.6 dB |
| `D6` | One short low ring: 207 to 210 ms of L, warbled (**seen once**) | not compared |
| `BE` | Two beeps. Heard once, not recorded | |

### Sounds with no command

| Sound | What it is |
|---|---|
| Key click | Two broadband clicks, 25 to 35 ms each, 70 to 80 ms apart, on every key press. Nothing is sent for it, so the phone makes it (**inferred**) |
| Self-test | With the T/P switch at T the phone rings continuously and flashes all lamps by itself |
| Announce beep | 651 Hz for about a third of a second, from the loudspeaker. It is audio from the control unit, below |

### Where this comes from

AT&T's patent US 4,477,697 describes this construction (**documented**): a 1200 ms ring
in a 5200 ms cycle, a 600 ms prefix, a 600 ms suffix of three 200 ms segments, tones of
530, 750 and 1060 Hz, 20 Hz modulation. The construction matches. The numbers don't
quite: the real pitches are 1.0 to 1.7 % higher, and there is no single 20 Hz warble.

The patent also defines an 8-bit "ring data word". The alert code looks like that word
bit for bit, which would predict sounds for codes the 410 never sends. That is still a
[hypothesis](08-open-questions.md#is-the-alert-code-the-patents-ring-word).

## The control unit's tones

These are what an intercom caller hears on the speech pair. The 410 has four pitches,
all one clock divided by 11, 9, 8 and 6.

| Tone | Frequency | Pattern | When |
|---|---|---|---|
| Intercom dial tone | 355.1 Hz | steady | Intercom selected and off hook. Stops at the first digit |
| Intercom ringing tone | 434.0 Hz | 1.05 s on in every 4.21 s | The called phone is ringing |
| Busy tone | 488.3 Hz | 0.53 s on, 0.53 s off | The called jack has no phone. Also when the phone has Do Not Disturb on (**seen once**) |
| Announce beep | 651.1 Hz | once, about 0.32 s | A voice-announced call is going through. Then the speech path opens. Also sent to the called phone on the paging pair |
| Error tone | 434.0 and 651.1 Hz alternating | changes every 0.26 s, no gap | A number that does not exist (**seen once**) |

- Level: 90 to 100 mV on the speech pair. The beep is about 2.7 dB lower.
- Each tone is a square wave with its harmonics rolled off. It fits a single RC low-pass
  at 1.83 kHz (the circuit is **inferred**).
- All the patterns are multiples of one unit of 0.263 s.
- The clock is 3906.4 Hz as measured. That is probably 1 MHz ÷ 256 = 3906.25 Hz
  (**inferred**).

The caller's ringing tone and the called phone's ring run on separate timers (4.21 s
and 5.125 s). They start 0.4 s apart and drift.

**What a caller does not get:** touch-tones for intercom digits, or any tone on a group
page.

## Touch-tones (DTMF)

The phone sends only key codes. The control unit makes the tones for the outside line,
and the user hears them on the speech pair.

Measured on one line, all twelve keys:

| | 1215 Hz | 1336.7 Hz | 1485.3 Hz |
|---|---|---|---|
| **697.5 Hz** | 1 | 2 | 3 |
| **771.1 Hz** | 4 | 5 | 6 |
| **853.2 Hz** | 7 | 8 | 9 |
| **943.6 Hz** | \* | 0 | # |

- These sit 0.05 to 0.56 % above the standard 697 / 770 / 852 / 941 and
  1209 / 1336 / 1477 Hz.
- The two tones of a key are in an exact ratio of small whole numbers: rows are one
  clock ÷ 115, 104, 94, 85 and columns are the same clock ÷ 66, 60, 54. The clock is
  about 80 kHz (**inferred**).
- Each of the four lines has its own generator, and they differ by up to 0.36 % from
  each other. So the clocks are not crystals (**inferred**).
- Level: low tone 37 to 43 mV peak, high tone 53 to 56 mV peak. Clean sines.

| Case | Tone length | Gap |
|---|---|---|
| Keyed by hand | As long as the key is held | |
| Stored number | 55 to 75 ms | about 43 ms |
| A programmed pause | | 1.65 s. The manual says 1.5 s |

## A recipe for each sound

This reproduces the recordings. It was checked numerically against 43 recorded alerts
of 20 codes: pitches within 0.6 %, the slot pattern right every time. Nobody has yet
compared it by ear, and the ringer's timbre is not reproduced.

| Sound | Recipe |
|---|---|
| Ringer pitch M, H, L | Toggle an output every 660, 464 or 928 µs (**inferred**) |
| Warble | Drive for 38 (M), 54 (H) or 27 (L) toggle times, then mute for the same. Restart the tone at every on-half (**inferred**) |
| Ring | First half: 12 warble periods of M, per the alert type. Then three slots of 4 periods each, per the ring choice |
| Short ring `96`, `92` | M warbled for 4 periods |
| Beep `0E`, `0A` | Steady M for 587 ms |
| Beep `05`, `01` | Steady M from the word until the stop word |
| Quiet forms | The same figure 9 to 13 dB lower |
| Control unit tones | Square wave at 3906.25 Hz ÷ 11, 9, 8 or 6, through one RC low-pass at 1.83 kHz |
| Touch-tones | Two sines at 80 000 ÷ n Hz. Rows n = 115, 104, 94, 85. Columns n = 66, 60, 54 |

---

next: [7. Walkthroughs →](07-walkthroughs.md)
