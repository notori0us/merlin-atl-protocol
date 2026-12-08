# 1. Wiring and signals

[← README](../README.md) · next: [2. Frames and polling →](02-frames-and-polling.md)

**In short:** each phone connects with one 8-wire cord carrying four pairs. One pair is
a digital link, one is 48 V power, and two are analog audio.

> [!WARNING]
> Pin 3 sits at **-48 V** against pin 6. Keep signal leads and logic inputs off it.

## The station jack

```text
   pin   1   2   3   4   5   6   7   8
         │   │   │   │   │   │   │   │
         └─┬─┘   │   └─┬─┘   │   └─┬─┘
         data  -48 V  speech gnd  paging
```

| Pins | Name here | What it carries |
|---|---|---|
| 1, 2 | Data pair | The polled 40 kbit/s link, both directions |
| 3 | -48 V | Power for the phone |
| 6 | Ground | Power return, and the reference for the data pair |
| 4, 5 | Speech pair | One ordinary two-way analog speech circuit. Live only while this phone is on a call, by handset or speakerphone. Carries the far party, your own voice, dial tone, the control unit's tones and touch-tones. Never rings or beeps |
| 7, 8 | Paging pair | Audio the control unit pushes to the loudspeaker without being asked: the beep and voice of a voice-announced intercom call, and group pages. Also the hands-free reply while the phone's Microphone button is on. Silent during a speakerphone call on an outside line (**seen once** per case) |

> [!NOTE]
> Pin numbers are as read on the breakout tap used for the measurements. Whether the
> cords between tap, phone and control unit are straight or reversed was never confirmed,
> so the numbering could be mirrored (1 ↔ 8) against the jack's own. The pairing is not
> affected. AT&T's service manual gives the plug's wire colours but no functions
> (**documented**): 1 white-orange, 2 orange, 3 white-green, 4 blue, 5 white-blue,
> 6 green, 7 white-brown, 8 brown.

## The data pair

The pair has three states: driven one way, driven the other way, and idle with both
wires at the same voltage. There is no clock wire and no start bit. A bit is one
25 µs cell held at one level (NRZ).

- **0** = pin 2 higher than pin 1.
- **1** = pin 1 higher than pin 2.

The CRC can't tell this reading from its mirror image. It was chosen because it
reproduces an example frame printed in a later AT&T patent.

| Quantity | Measured | Patent US 4,454,383 says |
|---|---|---|
| Bit time | 25 µs (40 kbit/s) | 40 kbit/s |
| Frame | 24 bits, 600 to 603 µs | 0.6 ms |
| Idle level, phone connected | 2.35 V on both wires, against pin 6 | about 2.4 V |
| Idle level, empty jack | 1.83 to 1.85 V on a meter. The control unit's bias is weak and the phone raises it | |
| Driven levels, control unit | 3.05 V and 1.6 V (**seen once**) | 3.1 V and 1.7 V: a current source and sink per wire, clamped to a 2.4 V rail through two diodes, about 22 mA in a transition |
| Driven levels, phone | 3.15 V and 1.55 V (**seen once**) | the same circuit |
| Back to idle after a frame | about 50 µs (**seen once**) | |
| Termination | An unplugged phone reads 299 to 307 Ω across pins 1-2, on three models. The unpowered control unit reads an unstable 400 to 734 Ω | 300 Ω at each end |
| Receiver thresholds | See below | logic beyond ±1.2 V differential, idle within ±0.5 V |

**How weak a frame still works?** Nothing has been driven deliberately, but the bench
tap sometimes weakened frames. Phones answered control frames normally
when the weakest bit was 0.65 to 0.79 V differential (15 frames). Two frames whose first
bits were at 0.24 and 0.44 V drew a reply with the error flags set (**seen once**, see
[top bits](02-frames-and-polling.md#the-top-bits-link-flags)). Nothing was seen
between 0.56 and 0.65 V. The control unit's receiver has not been measured (**unknown**).

**Hot-plugging.** One plug-in and one unplug each held both data pins near -5 V
for 50 to 70 ms, with single-sample peaks of -7.7 V and +4.9 V (**seen once** each). Five
other plug events stayed between 0.6 and 3.3 V.

## The audio pairs

Both audio pairs float against the power pair (**inferred**: transformer coupled).

| | Speech pair (4-5) | Paging pair (7-8) |
|---|---|---|
| Speech level | 10 to 70 mV rms, peaks 0.3 V | announcement up to 0.6 V peak to peak (**seen once**) |
| Control unit tones | 67 to 98 mV peak | announce beep 125 mV peak to peak (**seen once**) |
| Touch-tones | about 40 mV + 57 mV peak | none |
| Outside dial tone | 186 mV peak per tone (from the line) | none |
| Hands-free reply | | 20 to 70 mV rms, and 1 mV with the Microphone button off (**seen once**) |
| Transients | off-hook thump 0.4 V rms for 0.2 s. Answering: up to ±2 V | |
| DC step when active | both wires rise about 0.6 V while on a call | both wires rise about 0.2 V during an announcement |
| Resistance into the unpowered control unit | 62 Ω | 55 Ω |

With both ends of a hands-free intercom call talking at once, only 0.2 to 0.4 s bursts got
through (**seen once**). That looks like voice switching, but where it happens is **unknown**.

Who supplies the DC bias on the audio pairs is also **unknown**. The scope's own inputs
set the DC level it showed.

## Power

Measured with a sense resistor in the pin 3 lead. The feed is -48.2 V with nothing
connected.

| Phone state | BIS-34D (display, 34 buttons) | 10-button (**seen once**) | BIS-10 (**seen once**) |
|---|---|---|---|
| Idle, on hook | 22 mA | 15 mA | 16 mA |
| Handset off hook | 26 mA | 17 mA | 19 mA |
| Speakerphone on | 31 mA at low volume | 19 to 28 mA | 23 to 37 mA |
| Program mode, lamps flashing | 26 to 34 mA | | |
| Self-test (all lamps, ringing) | 66 to 70 mA | 30 to 33 mA | 30 to 34 mA |

So a phone draws about 1 W idle and up to about 3 W with everything lit. Speaker and
ringer volume change the load. The BIS-34D's speakerphone figure was taken near minimum
volume, so its true peak is **unknown**.

The feed behaves like about 23 Ω in series, cords and tap included. It is not a plain
resistor from zero: the first 22 mA cost 0.2 to 0.4 V more than that slope predicts
(**seen once**). What is actually in the feed is **unknown**.

AT&T's manuals say a 410 powers up to fourteen units and allow 1000 feet of cable
(**documented**).

## What an unplugged phone looks like to a meter

| Between | BIS-34D | BIS-10 | 10-button |
|---|---|---|---|
| Pins 1-2 | about 300 Ω | about 300 Ω | about 300 Ω |
| Pin 1 or 2 to pin 6 | 21.5 kΩ | 22.5 kΩ | 7.9 MΩ |
| Pins 3-6 | no steady reading (a capacitor charging) | open | 4.8 kΩ after discharge |

Into the unpowered control unit: pins 3-6 read 1.7 kΩ, and pin 1 to pins 3 or 6 reads
6.7 MΩ.

---

next: [2. Frames and polling →](02-frames-and-polling.md)
