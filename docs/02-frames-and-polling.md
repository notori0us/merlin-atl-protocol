# 2. Frames and polling

[← 1. Wiring and signals](01-wiring-and-signals.md) · [README](../README.md) · next: [3. Control words →](03-control-words.md)

**In short:** every 25 ms the control unit sends a 24-bit frame and the phone answers
with a 24-bit frame about 90 µs later. A frame is 16 data bits and an 8-bit CRC.

## One poll

```text
 control unit ──► phone                phone ──► control unit
┌──────────────────────┬─────────┐    ┌──────────────────────┬─────────┐
│  control word, 16 b  │ CRC, 8 b│    │  status word, 16 b   │ CRC, 8 b│   ...idle...
└──────────────────────┴─────────┘    └──────────────────────┴─────────┘
│◄──────── 600 µs ──────────────►│◄──►│◄──────── 600 µs ──────────────►│
                                 ~90 µs
│◄───────────────────────── next poll starts 25.00 ms later ──────────────────────►
```

| Quantity | Measured | Patent US 4,454,383 says |
|---|---|---|
| Poll period | 25.00 ms | about 25.3 ms |
| Frame length | 24 bits, 600 to 603 µs | 0.6 ms |
| Gap before the reply | 80 to 105 µs in every normal reply | 75 µs (three bit times) |
| Bit order | most significant bit first | |

- There are no start or stop bits. The step away from idle starts a frame and the bit
  count ends it.
- Both directions use the same frame and the same CRC.
- Each station jack has its own link. A jack is polled whether or not a phone is plugged in.

The picture in the [README](../README.md) shows one real poll.

## A frame, bit by bit

This is the control frame from the README's picture, exactly as it crossed the wire:

```text
first bit sent                                    last bit sent
 0 0 0 0 0 0 0 0   1 0 0 0 1 1 1 1   1 0 1 0 1 0 1 1
└───────────────┘ └───────────────┘ └───────────────┘
      0x00              0x8F              0xAB
└─────────────────────────────────┘ └───────────────┘
     control word 0x008F                check byte
```

The [check byte](#the-check-byte) for `0x008F` works out to `0xAB`, so the frame is good. Word `0x008F` has address high nibble 0,
which makes it an alert: [ring once](03-control-words.md#alert-words-rings-and-beeps).
The phone's reply was `0x0043` with check `0xB0`:
[on hook, no key down](04-status-words.md).

## What a phone does with a frame

From the patent, **documented** and not tested here:

- It samples the line at six times the bit rate.
- It drops a frame if the line is quiet at bit 14 or 16, if the line is not quiet three
  bit times after bit 24, or if the CRC fails.
- It keeps its receiver off for 10 ms after replying. So a poll sent less than about
  11 ms after the previous one is not heard.

How far the timing can drift before either side gives up is **unknown**. Nothing has been
driven yet.

## The life of a port

A port is always in one of three states.

```mermaid
stateDiagram-v2
    direction LR
    empty: No phone
    live: Phone answering
    lost: Phone stopped answering
    [*] --> empty: power-on
    empty --> live: first reply
    live --> lost: a poll goes unanswered
    lost --> empty: 10 to 12 polls later
    lost --> live: a reply arrives
```

| State | What the control unit sends |
|---|---|
| **No phone** | Fillers only (`0x0100` / `0x1100`), every 25 ms, for ever |
| **Phone answering** | The attach sequence once, then the [lamp scan](03-control-words.md#the-lamp-scan) for ever, with commands slipped in as things happen |
| **Phone stopped answering** | The word that went unanswered, repeated with bit 15 set, for 10 to 12 polls. Then a few more scan words, `19=0`, `18=5`, and back to fillers |

The `lost → live` arrow is **inferred**. It has only been seen as single flagged polls
(see the top bits, below), never deliberately tested.

### Power-on

| Step | What is sent |
|---|---|
| 1 | One word `0x0000` |
| 2 | Silence for 0.65 to 0.68 s: no polls at all |
| 3 | One word `0x1000`. With no phone answering it is repeated 12 times as `0x9000` |
| 4 | Fillers. About 5 s after step 1, `19=0` and `18=5` once |
| 5 | If a phone is answering: the attach sequence, 6.45 to 6.74 s after step 1 (three captures) |

A phone answers from the very first poll, so it is ready long before the control unit
is. It will sit on fillers for as long as it takes. One power-on differed (**seen once**):
the pause was 1.66 s and the second word was `0x0000` again.

### A phone starts answering

Within 50 ms of the first reply the control unit sends, on consecutive polls:

| Word | Meaning |
|---|---|
| `80=0`, `90=0`, `A0=0` | Clear the three lamp blocks (**inferred** from where they appear) |
| `0x0000` | Stop any alert |
| `18=5` | Loudspeaker off |
| `83=2` (or whichever line is selected) | Light the selected line's red lamp |
| `19=0` | Always sent, no known job |

After these the [lamp scan](03-control-words.md#the-lamp-scan) runs for as long as the
phone answers. The words after the three clears vary between captures. The sequence is the same
for every phone model. There is an annotated real example in the
[walkthroughs](07-walkthroughs.md#a-phone-is-plugged-in).

Two special cases, both **seen once**:

- **Plugged in with the T/P switch at P:** the same sequence, then at once the
  program-mode lamps and reminder.
- **Plugged in with the switch held at T:** fillers only while it stays at T. The attach
  sequence comes 50 ms after the switch leaves T. Meanwhile the phone runs its own lamp
  and ring test with no help.

### A phone stops answering

| Capture | Flagged words | Then |
|---|---|---|
| BIS-10 unplugged | 10 decoded (`0x9100` twice, `0x8100` eight times). The three polls before them were lost in the unplug transient | `8E=0`, `8F=0`, `0x0000`, `19=0`, `18=5`, fillers |
| 10-button unplugged | 12: the unanswered lamp word `9C=0`, sent as `0x89C0` eight times, then `0x99C0` four times | `8A=0`, `88=0`, `86=0`, `19=0`, `18=5`, fillers |
| 10-button unplugged again | 12: the unanswered filler, as `0x8100` eleven times and `0x9100` once | `A8=0`, `A9=0`, `AA=0`, `19=0`, `18=5`, fillers |

The flagged word is always the previous address and value, sent again with the current
[phase bit](03-control-words.md#the-phase-bit). Hence `0x89C0` becoming `0x99C0` half-way through.

## The top bits: link flags

Bits 15 and 14 of both words belong to the link, not to lamps or keys. What is certain
and what is not:

| Bit | Reading | How sure |
|---|---|---|
| Control bit 15 | "My last poll was not answered" | **Inferred**, from the unplug and power-on runs above |
| Status bit 14 | Acknowledges a control word that had bit 15 | Seen 7 times out of 7, meaning **inferred** |
| Status bits 15 + 14 | "Your last frame arrived damaged" | Seen 3 times, each time answering one of the only three control frames that were damaged on the wire. Meaning **inferred** |
| Control bit 14 | Follows a reply that had status bit 15 | Seen twice, missed once. **Unknown** |
| Control bit 13, status bits 13, 12, 9 | Never set, in any capture | |

The link patent describes a retransmission scheme without giving its encoding, and this
is probably it. That stays a hypothesis: no experiment has withheld or corrupted a frame
on purpose.

Outside unplugs and power-on these flags are rare: eight exchanges in 124 captures.
Wiggling the bench tap's breadboard produced two of them in five seconds (**seen once**),
so most are probably the tap's doing and not something a healthy system does.

## The check byte

**CRC-8, polynomial `0x9B`** (x⁸ + x⁷ + x⁴ + x³ + x + 1), start value `0xFF`, result
inverted (XOR `0xFF`), no bit reflection, computed over the 16 data bits, most
significant bit first.

```python
def crc8(word):
    c = 0xFF
    for byte in (word >> 8, word & 0xFF):
        c ^= byte
        for _ in range(8):
            c = ((c << 1) ^ 0x9B) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c ^ 0xFF
```

Not one mismatch in 722,380 decoded frames. Test values:

| Word | Check | | Word | Check |
|---|---|---|---|---|
| `0x0100` | `0x58` | | `0x0043` | `0xB0` |
| `0x1100` | `0xA3` | | `0x0042` | `0x2B` |
| `0x0000` | `0x4E` | | `0x008F` | `0xAB` |
| `0x1000` | `0xB5` | | `0x8100` | `0x77` |
| `0x0005` | `0x14` | | `0x9100` | `0x8C` |

The pair `0x0005` → `0x14` comes from a patent, not the bench: it is the one example
frame printed in US 5,048,080. The 410 also sends this word, as alert `05`.

---

next: [3. Control words →](03-control-words.md)
