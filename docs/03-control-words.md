# 3. Control words: what the control unit says

[← 2. Frames and polling](02-frames-and-polling.md) · [README](../README.md) · next: [4. Status words →](04-status-words.md)

**In short:** a control word is an 8-bit address and a 4-bit value. It sets one lamp,
switches the loudspeaker, or sounds one ring or beep. Nothing else is ever sent.

```text
 bit   15   14   13   12   11 10  9  8  7  6  5  4    3  2  1  0
      ┌────┬────┬────┬────┬────────────────────────┬─────────────┐
      │ NA │ ?  │ 0  │ PH │        address         │    value    │
      └────┴────┴────┴────┴────────────────────────┴─────────────┘
```

| Field | Meaning |
|---|---|
| NA (bit 15) | "Last poll not answered", a [link flag](02-frames-and-polling.md#the-top-bits-link-flags). Normally 0 |
| ? (bit 14) | Link flag, meaning **unknown**. Normally 0 |
| bit 13 | Always 0 |
| PH (bit 12) | The phase bit: a 1 Hz square wave, see below |
| address | What the word is about |
| value | What to do with it |

In this write-up `83=6` means address `83`, value `6`. On the wire that is `0x0836` or,
with the phase bit set, `0x1836`. They are the same command.

## All the words there are

| Address | Meaning |
|---|---|
| `00`-`0F` | Not an address. The word `0x00XY` is [alert code](#alert-words-rings-and-beeps) `XY`. `0x0000` means stop, or no alert |
| `10` | Filler. Value always 0 |
| `18` | [Loudspeaker control](#address-18-the-loudspeaker) |
| `19` | Always 0, sent in every scan. No known job (**unknown**) |
| `80`, `90`, `A0` | Value 0, once each when a phone attaches and on entering program mode, just before all lamps are resent. Probably "clear this lamp block" (**inferred**) |
| `81`-`8A` | Lamps of the ten buttons above the dial pad (every model) |
| `8E` | Speakerphone lamp: 1 = on |
| `8F` | Message lamp: 1 = lit (**seen once**) |
| `91`-`9C` | Lamps of the first 12-button column (34-button sets). Some are **inferred**, see the [key and lamp map](04-status-words.md#buttons-with-lamps) |
| `A1`-`AC` | Lamps of the second 12-button column. Most are **inferred**, same map |

No word has ever been sent to any other address. In particular this 410 never writes
to the BIS-34D's display, which appears to be a clock kept inside the phone (**inferred**). So the display
format can't be learned from this control unit.

The button map of a BIS-34D. Each lamp button shows its key code and its lamp address:

![Button map of a BIS-34D: key code and lamp address of every button](../images/bis-34d-button-map.svg)

The same map as tables is in [status words](04-status-words.md#buttons-with-lamps).

## The filler

When the control unit has nothing to say it sends `10=0`: `0x0100`, or `0x1100` with the
phase bit. At idle every other poll is a filler, so commands go out every 50 ms. When it
is reacting to something it sends one command per poll and the fillers give way.

## The phase bit

Bit 12 flips every 20 polls (500 ms) in every word, fillers included. That makes a 1 Hz
square wave shared by control unit and phone.

It is the timebase for slow-flashing lamps: the green lamp of values 4, 6, D and F is lit
while the bit is 1 (checked against video, within 30 to 50 ms). So all slow-flashing
lamps on a phone should flash together (**inferred**).

## The lamp scan

The control unit resends every lamp, the loudspeaker state and a stop-alert word in an
endless loop:

```text
A1 A2 A3 A4 A5 A6 A7 A8 A9 AA AB AC
91 92 93 94 95 96 97 98 99 9A 9B 9C
8A 88 86 84 82  89 87 85 83 81
(four empty slots)  8E  (one empty slot)  8F  0x0000  18  19
...and again
```

That is 39 words in 44 slots of 50 ms, so one pass takes **2.200 s**. A change is also
sent at once, out of order, and the scan carries on.

- The same scan goes to every model. A 10-button phone gets words for lamps it does not
  have.
- An empty jack gets no scan, only fillers.

## Lamp values

Each lamp button has a red and a green LED. The value is a code, not four separate bits.
Red means "mine, selected". Green shows activity.

The word is static. The phone makes the flashing itself.

| Value | Red | Green | The 410 uses it for |
|---|---|---|---|
| `0` | off | off | Idle |
| `1` | off | steady | In use at another phone. A station's busy lamp. A feature that is switched on |
| `2` | steady | off | This phone's selected line |
| `3` | steady | steady | The line this phone is using |
| `4` | off | slow flash, 0.5 s on, 0.5 s off | A call ringing or waiting that is not the selected one |
| `5` | off | wink: mostly on, brief blinks off | Held, or being transferred, by another phone |
| `6` | steady | slow flash | Ringing and selected: lifting the handset answers it |
| `8` | off | rapid flash, 100 ms period | Held by this phone. Also: the station on that button is calling, paging or signalling you |
| `A` | steady | rapid flash | A held line selected while the handset is down. The look is **seen once** |
| `D` | on with a brief blink off every 0.4 s | slow flash | Program mode: line set to Delayed Ring. The look is **seen once** |
| `F` | 0.5 s on, 0.5 s off | 0.5 s on, 0.5 s off, lit while red is dark | Your line with another phone bridged on. The look is **seen once** |
| `7` | ? | ? | A step of 25 to 100 ms when Hold or Transfer is pressed. Look **unknown**, perhaps red + wink |
| `9`, `B`, `C`, `E` | | | Never sent. **Unknown** |

Two seconds of each value. Slow flashes follow the phase bit:

![Timing of the red and green LED for each lamp value](../images/lamp-values.svg)

There is some structure: adding 2 to a green pattern adds steady red (`1`→`3`, `4`→`6`,
`8`→`A`). `C` to `F` seem to be a family of their own.

Flash rates were measured from 30 frame-per-second video (**seen once**): slow flash
1.000 s, rapid flash 100 ms, wink 0.40 s with the dark part one or two video frames long.
AT&T's patents name the patterns (**documented**): flash 500/500 ms, flutter 50/50 ms,
wink 350 ms on and 50 ms off. The wink of value `5` has not been filmed.

The full story of which lamp shows what, and the short steps lamps pass through, is in
[how the control unit behaves](05-control-unit-behaviour.md#how-a-line-lamp-shows-the-lines-state).

## Address 18: the loudspeaker

Address `18` tells the phone what its loudspeaker should play. The handset follows the
hook switch inside the phone and needs no command (**inferred**).

| Value | Loudspeaker | Speakerphone lamp `8E` |
|---|---|---|
| `5` | Off: idle, or a call on the handset | 0 |
| `4` | Speakerphone: plays the speech pair (pins 4-5). With the handset up too, both play | 1 |
| `1` | Voice announcement: plays the paging pair (pins 7-8). The control unit sends a beep first, and the Microphone button lets the user talk back | 1 |
| `3` | Group page: as `1`, but no beep is sent | 1 |

Values `0`, `2` and `6` to `F` have never been sent.

The control unit sends the lamp word `8E` to match every time. Whether a phone would
light it without being told is **unknown**.

## Alert words: rings and beeps

A control word whose address starts with 0 is an alert. Its low byte is the alert code:

```text
 alert code    7  6  5    4  3  2  1  0
              ┌─────────┬────────────────┐
              │ ring    │   alert type   │
              │ choice  │                │
              └─────────┴────────────────┘
```

- **Ring choice** (0 to 7): the phone's "personalized ring". The factory setting is 4.
  The control unit stores it. The phone stores nothing.
- **Alert type**: which sound figure to play.

### The rules

1. **One word, one sound.** The phone starts the sound within one poll and plays it once.
   It never repeats anything by itself. To ring again, the control unit sends the word
   again. The exception is the signal beep (`05`, `01`), which sounds until the next
   `0x0000`.
2. **Always `0x0000` first.** Every alert word is preceded, one poll earlier, by `0x0000`
   (368 times out of 368).
3. **Loud or quiet.** Bit 2 of the type picks the level. Set = full volume, used when
   the phone is idle. Clear = the same figure 9 to 13 dB quieter, used when the phone is
   off hook or its speaker is busy. So the codes come in pairs: `8F`/`8B`, `97`/`93`,
   `96`/`92`, `0E`/`0A`, `05`/`01`.
4. **Rings carry the ring choice, beeps don't.** Types `03`, `0F` and `17` use the
   station's ring choice in the top three bits. Beeps always have 0 there.

### The codes

Codes are shown for the factory ring choice, 4. With ring choice 1, for example, `8F`
becomes `2F`.

| Code | Sound | The 410 sends it for | Repeats |
|---|---|---|---|
| `8F` | Long ring, 1.2 s | An outside call ringing | every 5.125 s |
| `8B` | The same, quiet | Call waiting: a second outside call while off hook | once |
| `97` | Short ring, gap, longer ring | A transferred call ringing. Also a transfer coming back to its sender | every 5.125 s |
| `93` | The same, quiet | An announced transfer, while the speaker carries the announcement | once |
| `83` | 0.6 s of silence, then a 0.6 s ring, quiet | Reminder that the phone is in program mode | every 5.125 s |
| `96` | Short ring, 0.2 s | Hold reminder. Also "the line you asked for is free" | about once a minute, or once |
| `92` | The same, quiet | Hold reminder to a phone that is off hook (**seen once**) | once |
| `D6` | Short low ring, 0.21 s, about 535 Hz (sound **seen once**) | A key refused in administration mode | once per refused key |
| `BE` | Two beeps (heard, not recorded) | System Reset confirmed (**seen once**) | once |
| `0E` | Beep, 0.6 s | Intercom call to a phone that has voice announcements switched off | every 5.125 s |
| `0A` | The same, quiet | Intercom call that can't be announced because the phone is busy | once |
| `05` | Steady beep | Manual Signaling: someone is holding your button on their phone | until `0x0000` |
| `01` | The same, quiet | The same, to a phone that is off hook | until `0x0000` |
| `00` | Silence | Stop. Also sent before each alert, in every scan, at power-on and at attach | |

`D6` and `BE` carry fixed values (6 and 5) in the ring-choice field. `D6` did not change
when the ring choice was changed.

What the sounds are made of, and the eight ring choices, are in [sounds](06-sounds.md).
When and how often the control unit sends each code is in
[how the control unit behaves](05-control-unit-behaviour.md#rings-and-the-1025-s-tick).

### Three sounds have no alert word

- The **key click** is made by the phone itself.
- The **self-test ring** with the T/P switch at T is the phone's own.
- The **announce beep** before a voice announcement is audio from the control unit on
  the paging pair.

---

next: [4. Status words →](04-status-words.md)
