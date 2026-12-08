# 7. Walkthroughs

[← 6. Sounds](06-sounds.md) · [README](../README.md) · next: [8. Open questions →](08-open-questions.md)

Two captures, with a note on each word.

Each line of a capture is one poll:

```text
   time, ms    since last   control word + check   status word + check
  5077.415       25.00      C 008f ab              S 0043 b0
```

The [reference code](../reference/merlin_atl.py) explains any word:
`python3 reference/merlin_atl.py c 008f`.

## A phone is plugged in

A BIS-34D (the 34-button display phone) is plugged into a live jack. Three things happen
in order.

### 1. The empty jack gets its first reply

The control unit polls the jack every 25 ms with a filler and gets nothing back (`S -`).
Then the phone answers: `0043` = on hook, no key down.

```text
 36975.175   25.00  C 1100 a3  S -          filler, no reply
 37000.175   25.00  C 1100 a3  S -          filler, no reply
 37025.175   25.00  C 1100 a3  S -          filler, no reply
 37050.173   25.00  C 1100 a3  S 0043 b0    first reply
 37075.173   25.00  C 1100 a3  S 0043 b0
```

### 2. The control unit sets the phone up

50 ms after the first reply it sends seven words, one per poll. These put the phone in a
known state: all lamps cleared, ringer quiet, loudspeaker off, and the red lamp lit on
Line A.

```text
 37100.170   25.00  C 1800 05  S 0043 b0    80=0   clear the lamps 81 to 8F
 37125.170   25.00  C 1900 13  S 0043 b0    90=0   clear the lamps 91 to 9C
 37150.170   25.00  C 1a00 29  S 0043 b0    A0=0   clear the lamps A1 to AC
 37175.168   25.00  C 1000 b5  S 0043 b0    0x0000 stop any ring
 37200.167   25.00  C 1185 f2  S 0043 b0    18=5   loudspeaker off
 37225.165   25.00  C 1832 fe  S 0043 b0    83=2   lamp 83 (Line A) red: the selected line
 37250.165   25.00  C 1190 9a  S 0043 b0    19=0   (no known job)
```

The first hex digit of a control word is the phase bit and can be ignored when reading:
`1832` and `0832` are both `83=2`.

### 3. The lamp scan begins, and never stops

From here on the control unit does one thing over and over. It goes through every lamp
on the phone, one after another, and says what that lamp should show. `A3=0` means
"lamp A3: off". The phone is idle, so nearly every lamp is told "off".

Every second poll is a filler. So the pattern on the wire is lamp, filler, lamp, filler:

```text
 37275.165   25.00  C 1a10 1b  S 0043 b0    A1=0   lamp A1: off
 37300.162   25.00  C 1a20 4d  S 0043 b0    A2=0   lamp A2: off
 37325.162   25.00  C 1100 a3  S 0043 b0    filler
 37350.163   25.00  C 1a30 7f  S 0043 b0    A3=0   lamp A3: off
 37375.160   25.00  C 1100 a3  S 0043 b0    filler
 37400.160   25.00  C 1a40 e1  S 0043 b0    A4=0   lamp A4: off
 37425.157   25.00  C 0100 58  S 0043 b0    filler (phase bit now 0)
 37450.158   25.00  C 0a50 28  S 0043 b0    A5=0   lamp A5: off
   ...and so on
```

The rest of the pass, without the fillers:

| Time, ms | Words | What they cover |
|---|---|---|
| 37275 to 37800 | `A1=0` to `AC=0` | The right-hand column of twelve buttons |
| 37850 to 38400 | `91=0` to `9C=0` | The left-hand column of twelve |
| 38450 to 38650 | `8A=0`, `88=0`, `86=0`, `84=0`, `82=0` | The ten buttons above the dial pad, even ones first |
| 38700 to 38900 | `89=0`, `87=0`, `85=0`, **`83=2`**, `81=0` | The odd ones. Line A is the only lamp lit |
| 39150 | `8E=0` | Speakerphone lamp off |
| 39250 | `8F=0` | Message lamp off |
| 39300 | `0x0000` | No ring |
| 39350 | `18=5` | Loudspeaker off |
| 39400 | `19=0` | (no known job) |
| 39450 | `A1=0` | The next pass starts, about 2.2 s after the first |

The scan is how a phone that missed a word gets corrected: everything is said again
within 2.2 seconds. When something changes, such as a call arriving, the control unit
sends the new lamp value at once and then carries on with the scan.

## A call rings, is answered, shared, held and picked up again

The same model of phone, at station 10. An outside call arrives on Line A. Rows between
the ones shown are scan words and fillers and are left out (`...`).

Lamps in this capture: `83` = Line A, `85` = Line B, `93` = this station's own button
(**inferred**), `94` = the button for station 11.

### 1. The call arrives

The Line A lamp was `2` (red: selected). It goes to `6`: red steady, green flashing,
"ringing, lift to answer". Half a second later comes the stop word that precedes every
ring, then the ring itself.

```text
  4577.438   25.00  C 1836 3f  S 0043 b0    83=6   Line A is ringing
   ...
  5052.415   25.00  C 0000 4e  S 0043 b0    0x0000 stop word before a ring
  5077.415   25.00  C 008f ab  S 0043 b0    alert 8F: ring
```

### 2. The handset is lifted

The status word changes from `0043` to `0143`: off hook. 175 ms later the control unit
answers. Line A goes to `3` (red and green steady: in use here). No more rings are sent.

```text
  8427.260   25.00  C 0100 58  S 0143 a6    filler. The phone now reports off hook
   ...
  8602.253   25.00  C 1931 de  S 0143 a6    93=1   this station is busy
  8627.253   25.00  C 1833 65  S 0143 a6    83=3   Line A in use here
   ...
  9127.228   25.00  C 0000 4e  S 0143 a6    0x0000 a lone stop word after the lift
```

### 3. Station 11 picks up its handset, then joins the call

First station 11 takes Line B, which shows here as green ("in use elsewhere"). Then it
lets go of Line B and presses Line A. Line A goes to `F`: red and green flashing in
turn, meaning someone else is on your call. The `6` in between is a one-poll step.

```text
  9827.198   25.00  C 1941 40  S 0143 a6    94=1   station 11 is off hook
  9852.195   25.00  C 1851 64  S 0143 a6    85=1   Line B in use elsewhere
   ...
 11102.137   25.00  C 0850 04  S 0143 a6    85=0   Line B free again
 11127.138   25.00  C 0836 c4  S 0143 a6    83=6   (step)
 11152.135   25.00  C 083f 46  S 0143 a6    83=F   Line A is shared
```

### 4. Station 11 hangs up

The same steps in reverse.

```text
 16501.890   25.00  C 0940 20  S 0143 a6    94=0   station 11 is on hook
 16526.890   25.00  C 0836 c4  S 0143 a6    83=6   (step)
 16551.888   25.00  C 1833 65  S 0143 a6    83=3   Line A is ours alone again
```

### 5. Hold is pressed

The phone reports key code `63` for as long as Hold is down, here four polls. The
control unit answers after the release with the hold sequence `7`, `3`, `1`, `8`. Value
`8` is green rapid flash: held by this phone.

```text
 19976.730   25.00  C 1000 b5  S 0163 c2    Hold is down (the 1000 is a scan word)
 20001.730   25.00  C 1100 a3  S 0163 c2
 20026.730   25.00  C 1100 a3  S 0163 c2
 20051.727   25.00  C 0100 58  S 0163 c2
 20076.728   25.00  C 0100 58  S 0143 a6    Hold is released
 20101.725   25.00  C 0837 5f  S 0143 a6    83=7
 20126.725   25.00  C 0837 5f  S 0143 a6    83=7
 20151.723   25.00  C 0833 9e  S 0143 a6    83=3
 20176.722   25.00  C 0831 33  S 0143 a6    83=1
 20201.720   25.00  C 0838 b1  S 0143 a6    83=8   Line A is on hold
```

### 6. The handset is put down

The call stays on hold. 175 ms after the phone reports on hook, the selected line moves
to Line B, so that lifting the handset would start a new call and not retrieve the held
one.

```text
 22051.635   25.00  C 0100 58  S 0043 b0    filler. The phone now reports on hook
   ...
 22226.627   25.00  C 0930 be  S 0043 b0    93=0   this station is no longer busy
 22251.628   25.00  C 0852 a9  S 0043 b0    85=2   Line B is now the selected line
```

### 7. The Line A button is pressed, handset still down

Key code `68` is the Line A button. Line B loses its red lamp, and Line A goes to `A`:
red steady with green rapid flash, meaning held and selected.

```text
 29801.280   25.00  C 1930 45  S 0068 fb    the Line A button is down (the 1930 is a scan word)
 29826.280   25.00  C 1100 a3  S 0068 fb
 29851.278   25.00  C 1850 ff  S 0068 fb    85=0   Line B no longer selected
 29876.278   25.00  C 183a e7  S 0068 fb    83=A   Line A held and selected
 29901.275   25.00  C 1940 db  S 0043 b0    the button is released
```

### 8. The handset is lifted and the call comes back

```text
 35251.030   25.00  C 0100 58  S 0143 a6    filler. Off hook
   ...
 35401.025   25.00  C 0931 25  S 0143 a6    93=1   this station is busy
 35426.022   25.00  C 0833 9e  S 0143 a6    83=3   Line A in use here: the held call is back
```

### 9. Hang up

The call ends. Line A returns to `2`, where it started.

```text
 36850.957   25.00  C 1100 a3  S 0043 b0    filler. On hook
   ...
 37075.947   25.00  C 0930 be  S 0043 b0    93=0   this station is no longer busy
 37100.945   25.00  C 0832 05  S 0043 b0    83=2   Line A idle and selected
```

---

next: [8. Open questions →](08-open-questions.md)
