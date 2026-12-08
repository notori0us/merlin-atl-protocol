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

A BIS-34D (the 34-button display phone) is plugged into a live jack. The control unit
has been polling the empty jack with fillers and getting no reply.

```text
 36975.175   25.00  C 1100 a3  S -          filler, no reply: the jack is empty
 37000.175   25.00  C 1100 a3  S -
 37025.175   25.00  C 1100 a3  S -
 37050.173   25.00  C 1100 a3  S 0043 b0    FIRST REPLY: on hook, no key, display phone
 37075.173   25.00  C 1100 a3  S 0043 b0
 37100.170   25.00  C 1800 05  S 0043 b0    80=0   clear lamp block 8x
 37125.170   25.00  C 1900 13  S 0043 b0    90=0   clear lamp block 9x
 37150.170   25.00  C 1a00 29  S 0043 b0    A0=0   clear lamp block Ax
 37175.168   25.00  C 1000 b5  S 0043 b0    0x0000 stop any alert
 37200.167   25.00  C 1185 f2  S 0043 b0    18=5   loudspeaker off
 37225.165   25.00  C 1832 fe  S 0043 b0    83=2   Line A is the selected line: red lamp
 37250.165   25.00  C 1190 9a  S 0043 b0    19=0   (no known job)
 37275.165   25.00  C 1a10 1b  S 0043 b0    A1=0   the lamp scan starts here...
 37300.162   25.00  C 1a20 4d  S 0043 b0    A2=0
 37325.162   25.00  C 1100 a3  S 0043 b0    filler
 37350.163   25.00  C 1a30 7f  S 0043 b0    A3=0
 37375.160   25.00  C 1100 a3  S 0043 b0    filler
 37400.160   25.00  C 1a40 e1  S 0043 b0    A4=0
 37425.157   25.00  C 0100 58  S 0043 b0    filler. The phase bit has just flipped: 1100 → 0100
 37450.158   25.00  C 0a50 28  S 0043 b0    A5=0
 37475.158   25.00  C 0100 58  S 0043 b0    filler
 37500.155   25.00  C 0a60 7e  S 0043 b0    A6=0
   ...
 37800.145   25.00  C 0ac0 11  S 0043 b0    AC=0   end of the Ax column
 37825.143   25.00  C 0100 58  S 0043 b0    filler
 37850.142   25.00  C 0910 da  S 0043 b0    91=0   the 9x column
   ...
 38400.120   25.00  C 19c0 d0  S 0043 b0    9C=0
 38425.120   25.00  C 0100 58  S 0043 b0    filler
 38450.120   25.00  C 08a0 91  S 0043 b0    8A=0   beside the dial pad: 8A 88 86 84 82, then 89 87 85 83 81
 38475.118   25.00  C 0100 58  S 0043 b0    filler
 38500.118   25.00  C 0880 f5  S 0043 b0    88=0
```

- The control unit reacts 50 ms after the first reply.
- The first words go out one per poll. After that every other poll is a filler.
- The phase bit flips every 20 polls: the first hex digit changes from `1` to `0` at
  37425 and back to `1` at 37925.

## A call rings, is answered, shared, held and picked up again

The same phone, at station 10. An outside call arrives on Line A. Times are seconds
from the start of the capture. `C` lines are from the control unit, `S` lines are a
change in what the phone reports.

Button lamps in this capture: `83` = Line A, `85` = Line B, `93` = the button that is this station's own by default (**inferred**), `94` = the button for station 11.

| Time | Who | Word | What is happening |
|---|---|---|---|
| 4.577 | C | `83=6` | **A call arrives on Line A.** It was the selected line (red). Now red steady and green flashing: "ringing, lift to answer" |
| 5.052 | C | `0x0000` | The stop word that precedes every alert |
| 5.077 | C | alert `8F` | **Ring.** The first ring waits for the 1.025 s tick, here 0.5 s after the lamp |
| 8.427 | S | `0043` → `0143` | **The handset is lifted** |
| 8.602 | C | `93=1` | 175 ms later. Read as this station's own busy lamp (**inferred**) |
| 8.627 | C | `83=3` | Line A in use here: red and green steady. No more rings are sent |
| 9.127 | C | `0x0000` | A lone stop word. The rule puts it on the first tick after a lift |
| 9.827 | C | `94=1` | Station 11 has lifted its handset |
| 9.852 | C | `85=1` | It took Line B: green here, "in use elsewhere" |
| 11.102 | C | `85=0` | Station 11 lets go of Line B... |
| 11.127 | C | `83=6` | ...and presses Line A, joining this call. A one-poll step |
| 11.152 | C | `83=F` | **Line A is shared**: red and green flash in turn |
| 16.502 | C | `94=0` | Station 11 hangs up |
| 16.527 | C | `83=6` | The one-poll step back |
| 16.552 | C | `83=3` | Line A is ours alone again |
| 19.977 | S | `0143` → `0163` | **Hold is pressed** (key code `63`), still off hook |
| 20.077 | S | `0163` → `0143` | Hold is released, 100 ms later |
| 20.102 | C | `83=7` | The Hold sequence: `7` for two polls... |
| 20.152 | C | `83=3` | ...`3`... |
| 20.177 | C | `83=1` | ...`1`... |
| 20.202 | C | `83=8` | ...and **held**: green rapid flash |
| 22.052 | S | `0143` → `0043` | **The handset is put down** |
| 22.227 | C | `93=0` | 175 ms later: the same lamp off |
| 22.252 | C | `85=2` | The selected line moves to Line B, so a lift will not retrieve the held call |
| 29.801 | S | `0043` → `0068` | **The Line A button is pressed**, on hook (key code `68`) |
| 29.851 | C | `85=0` | 50 ms later: Line B is no longer selected |
| 29.876 | C | `83=A` | Line A is held *and* selected: red steady, green rapid flash |
| 29.901 | S | `0068` → `0043` | The button is released |
| 35.251 | S | `0043` → `0143` | **The handset is lifted** |
| 35.401 | C | `93=1` | The same lamp on |
| 35.426 | C | `83=3` | The held call is back |
| 36.851 | S | `0143` → `0043` | Hung up. The call ends |

The polls around the Hold key. The phone sends `0163` for as long as the key is down.
Here the control unit answered one poll after the release:

```text
 19976.730   25.00  C 1000 b5  S 0163 c2    Hold is down (the 1000 is the scan's own stop word)
 20001.730   25.00  C 1100 a3  S 0163 c2
 20026.730   25.00  C 1100 a3  S 0163 c2
 20051.727   25.00  C 0100 58  S 0163 c2
 20076.728   25.00  C 0100 58  S 0143 a6    released
 20101.725   25.00  C 0837 5f  S 0143 a6    83=7
 20126.725   25.00  C 0837 5f  S 0143 a6    83=7 again
 20151.723   25.00  C 0833 9e  S 0143 a6    83=3
 20176.722   25.00  C 0831 33  S 0143 a6    83=1
 20201.720   25.00  C 0838 b1  S 0143 a6    83=8: held
```

---

next: [8. Open questions →](08-open-questions.md)
