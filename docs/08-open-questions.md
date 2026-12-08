# 8. Open questions

[← 7. Walkthroughs](07-walkthroughs.md) · [README](../README.md) · next: [Glossary →](glossary.md)

**In short:** passive capture is finished. Most of what is open needs hardware that
drives a phone, or equipment that was not on the bench.

## Needs something that drives the link

| Question | Note |
|---|---|
| How much timing error does each side accept? Reply delay, poll period, bit rate | Sets the clock accuracy an emulator needs |
| What signal levels does each receiver need, and what does the control unit's receiver look like? | Sets the line interface |
| What do lamp values `7`, `9`, `B`, `C` and `E` look like? | The 410 never sends four of them. `7` is too short to read from video: two frames showed both lamps lit |
| What do the alert codes the 410 never sends sound like? | Tests the ring-word hypothesis below |
| Does a phone do anything with addresses nobody sends? `11`-`17`, `1A`-`7F`, `8B`-`8D`, `9D`-`9F`, `AD`-`FF` | The display of the BIS-34D may live there |
| What exactly do addresses `19`, `80`, `90` and `A0` do? | Sent all the time, purpose not proven |
| Do the link flags (bits 15 and 14) work as guessed? What does each side do after a CRC error? | Needs a frame corrupted or withheld on purpose |
| Where is the hang-up threshold between 50 and 200 ms? What is the shortest key press the 410 accepts? | Needs a fake phone with exact timing |
| Does anything besides bit 0 of the idle code tell the 410 what model a phone is? | Needs a fake phone |
| What does a phone report with two keys down? | Never tried, even by hand |
| What is the least a phone needs from a control unit to work at all? | First step of building one |

## Two hypotheses

Both fit the captures. Neither has been tested by driving the link.

### Is the alert code the patent's ring word?

US 4,477,697 defines an 8-bit "ring data word". Read bit for bit as the alert code:

```text
 bit    7  6  5      4  3       2        1  0
      ┌──────────┬─────────┬────────┬──────────┐
      │  suffix  │ prefix  │ volume │ envelope │
      └──────────┴─────────┴────────┴──────────┘
```

| Field | Values, per the patent |
|---|---|
| Envelope (bits 1, 0) | `00` off. `01` steady. `10` short (prefix only). `11` long (prefix and suffix) |
| Volume (bit 2) | 1 = full, 0 = lower |
| Prefix (bits 4, 3) | `00` none. `01` medium tone for 600 ms ("outside"). `10` medium tone for the first 200 ms ("inside"). `11` tone, gap, tone of 100 ms each ("priority") |
| Suffix (bits 7 to 5) | With a long envelope: three 200 ms slots, 0 = low and 1 = high, and `100` = medium in all three |

**For it:** a synthesiser built on this table reproduces all 20 recorded codes. One
code, `D6`, was predicted from the table before it was ever recorded (0.2 s, low pitch,
warbled) and then matched: 207 to 210 ms at about 535 Hz, warbled.

**Not settled:** the patent's own tone generator does not match the measured pitches.
`BE` (predicted: tone, gap, tone of 100 ms each) is not recorded. No code the 410
doesn't send has been tried.

### Are bits 15 and 14 a retransmission scheme?

The reading in [frames and polling](02-frames-and-polling.md#the-top-bits-link-flags):
control bit 15 = "no valid reply to my last poll", status bit 15 = "your last frame was
bad", bit 14 = an acknowledgement of the other side's flag.

**For it:** the flagged exchanges on record fit, except that control bit 14 followed
status bit 15 only two times out of three. And the link patent
describes such a scheme without giving the encoding.

**Against, or at least odd:** in five of five cases the reply before the first flagged
control word was perfectly valid at the tap. What those five share is that the control
unit's own frame just before was weak on pin 1. Why that leads to bit 15 is unknown. The
bench tap itself is the likely cause.

## Needs other equipment

| Question | Needs |
|---|---|
| How does a control unit write to the display of a display phone? This 410 never does | A Merlin II or a System 25 (release 1, version 2) control unit, or documents |
| Do the 206, the 820 and the Merlin Plus behave the same? Do other feature cartridges? | Those units |
| The 410 with no feature cartridge at all ("Standard Features") | Pulling the cartridge |
| What is on a phone's "Other" jack, used for accessories? | Careful probing. Not started |
| Hands-Free Unit, Headset Adapter, General Purpose Adapter, the 5-button phone | Those accessories |
| Is the 1.025 s ring tick one clock for the whole system or one per station? | Two taps at once |
| What is inside a phone: the transceiver, the ringer, any custom chips? | Opening one |
| What is in the control unit's power feed and audio bias? | A schematic or a teardown |

## Loose ends in what was measured

- **Hold reminder and Transfer Return timing.** The hold reminder fits a 5.234 s beat.
  Where that beat comes from, and why Transfer Return varies from 12.7 to 18.4 s at one
  setting, is unknown.
- **Why the ring tick slips.** It slips late by 1 to 3 polls now and then. Probably the
  control unit's processor being busy (**inferred**).
- **The start-up wait.** 6.5 s from power-on to the first lamp word in three captures.
  What ends it is unknown.
- **Odd ring periods.** In one recording every second ring held a few warble periods with
  the waveform upside down. Inaudible, unexplained.
- **The 0.587 s beep.** It is neither 12 warble periods nor a round number.
- **The tones' 0.263 s unit.** Not a whole number of polls. Its source is unknown.
- **Voice switching on the paging pair.** (**Seen once.**) Something lets only one end of a hands-free
  call through at a time. Where it sits is unknown.
- **Pin numbering.** Whether the bench cords were straight or reversed was not confirmed,
  see [wiring](01-wiring-and-signals.md#the-station-jack).
- **A handful of features never captured:** conference with an intercom party, transfer to a busy
  station, call pickup of a call ringing only elsewhere, and a few programming codes.

---

next: [Glossary →](glossary.md)
