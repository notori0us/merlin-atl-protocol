# 4. Status words: what the phone says

[← 3. Control words](03-control-words.md) · [README](../README.md) · next: [5. How the control unit behaves →](05-control-unit-behaviour.md)

**In short:** the phone reports two switches and one key. All are levels: the
word gives the current state and repeats on every poll. There are no press or release
events.

```text
 bit   15   14   13   12   11   10    9    8     7  6  5  4  3  2  1  0
      ┌────┬────┬────┬────┬────┬────┬────┬─────┬────────────────────────┐
      │ ?  │ ?  │ 0  │ 0  │ T  │ P  │ 0  │ OFF │        key code        │
      └────┴────┴────┴────┴────┴────┴────┴─────┴────────────────────────┘
```

| Field | Meaning |
|---|---|
| bits 15, 14 | [Link flags](02-frames-and-polling.md#the-top-bits-link-flags). Normally 0 |
| T (bit 11) | The T/P switch is at T (test) |
| P (bit 10) | The T/P switch is at P (program) |
| OFF (bit 8) | The handset is off the cradle. The Speaker key does not set this |
| key code | The key that is down, or the idle code if none is |
| bits 13, 12, 9 | Never set, in any capture |

The switch bits combine freely with each other and with a key. Examples:

| Word | Meaning |
|---|---|
| `0x0043` | On hook, no key (a BIS-34D) |
| `0x0042` | On hook, no key (any other model) |
| `0x0143` | Handset off hook |
| `0x0163` | Off hook and Hold is down |
| `0x0543` | Off hook, T/P switch at P |

The format and the key codes are the same on all four models tested, in every mode.

## The idle code

With no key down the low byte is `0x43` on the BIS-34D and `0x42` on the other three
models. Bit 0 probably means "display fitted" (**inferred**).

It is the only thing in the protocol that tells models apart, and the control unit's
traffic does not change with it.

## Keys

One key at a time is all that has been seen. What a phone reports with two keys down is
**unknown**.

### Dial pad

| | Column 1 | Column 2 | Column 3 |
|---|---|---|---|
| **Row 1** | 1 = `48` | 2 = `50` | 3 = `58` |
| **Row 2** | 4 = `49` | 5 = `51` | 6 = `59` |
| **Row 3** | 7 = `4A` | 8 = `52` | 9 = `5A` |
| **Row 4** | \* = `4B` | 0 = `53` | # = `5B` |

The code is `0x48 + 8 × (column − 1) + (row − 1)`. It looks like a raw position in the
key matrix (**inferred**).

### Fixed buttons

| Button | Code | | Button | Code |
|---|---|---|---|---|
| Conference | `6A` | | Speaker | `4C` |
| Drop | `6B` | | Message | `4D` |
| Transfer | `62` | | Recall | `4E` |
| Hold | `63` | | | |

### Buttons with lamps

![Button map of a BIS-34D: key code and lamp address of every button](../images/bis-34d-button-map.svg)

Each cell is **key code → lamp address**. The tables are laid out like the phone: top
row of the table is the top button. The 10-button sets have only the first table.

Beside the dial pad (all models):

| Column 1 | Column 2 |
|---|---|
| `7A` → `89` | `72` → `8A` |
| `79` → `87` | `71` → `88` |
| `78` → `85` | `70` → `86` |
| `68` → `83` | `60` → `84` |
| `69` → `81` | `61` → `82` |

The two 12-button columns of a 34-button set:

| First column | Second column |
|---|---|
| `67` → `9C` | `7F` → `AC` |
| `5F` → `9B` | `77` → `AB` |
| `57` → `9A` | `6F` → `AA` |
| `56` → `99` | `6E` → `A9` |
| `5E` → `98` | `76` → `A8` |
| `66` → `97` | `7E` → `A7` |
| `65` → `96` | `7D` → `A6` |
| `5D` → `95` | `75` → `A5` |
| `55` → `94` | `6D` → `A4` |
| `54` → `93` | `6C` → `A3` |
| `5C` → `92` | `74` → `A2` |
| `64` → `91` | `7C` → `A1` |

All the key codes are measured. The lamp addresses follow a simple rule: within a column
they count up from the bottom button, and beside the dial pad odd addresses are column 1
and even ones column 2. Fourteen of the addresses have never been seen lit (`84`, `91`,
`92`, `A2` to `AC`), so those rest on the rule (**inferred**).

What a button *does* is not part of the protocol. The control unit decides. On a 410
with factory settings the bottom two beside the dial pad are Intercom (`81`, `82`) and
the four above them in column 1 are Lines A to D (`83`, `85`, `87`, `89`). On the
attendant's 34-button phone the 12-button columns are mostly one-touch buttons for the
other stations (AT&T calls them Auto Dial buttons).

Low bytes never sent by any phone: `44`-`47`, `4F`, `73`, `7B`.

## Timing: how long is a key press?

| What | Observed |
|---|---|
| Key press | Shows for 75 to 225 ms typically. A 75 ms press (three polls) was acted on |
| Going off hook | A single poll (25 ms) is acted on |
| Going on hook during a call | 50 ms is ignored. 200 ms ends the call. The threshold in between is **unknown** |
| T/P switch leaving P | Often passes through T for 75 to 500 ms. The control unit ignores it |
| A worn P contact | Bit 10 chattered for seconds on one old phone. Program mode was still entered (**seen once**) |

The control unit typically reacts 50 ms (two polls) after a change first shows up,
sometimes 25 or 75 ms.

## What the phone never reports

Some things are handled inside the phone. The control unit sees nothing of them and
sends nothing for them:

- The **HFAI** and **Microphone** buttons, and so the hands-free microphone.
- The BIS-34D's four clock buttons and its display.
- The volume controls and the key click.
- The self-test at T, beyond bit 11. The phone flashes all its lamps and rings by itself,
  even before the control unit has spoken to it.

Everything else lives in the control unit: stored numbers, the ring choice, call
restrictions, feature settings, pulse or tone dialling.

---

next: [5. How the control unit behaves →](05-control-unit-behaviour.md)
