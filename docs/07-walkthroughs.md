# 7. Walkthroughs

[← 6. Sounds](06-sounds.md) · [README](../README.md) · next: [8. Open questions →](08-open-questions.md)

Two captures, shown as listings. Each line is one poll, 25 ms apart: the raw control
word and status word in hex, then what each one means.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
   5077.415  008f     0043    RING   outside call, ring 4                    on hook
```

- `LAMP` names the button and how its lamp looks. The names are this phone's layout:
  Line A is lamp `83`, Line B is `85`, its own station button is `93` (**inferred**),
  station 11's button is `94`. Other lamps are given by address.
- `-` is a filler. `STOP` is the word `0x0000`. `SPKR` is the loudspeaker.
- Capitals in the right-hand column mark a change: `HANDSET UP`, `HOLD down`.
- Check bytes are left out. `...` skips polls that carry only scan words and fillers.

The [reference code](../reference/merlin_atl.py) explains any word:
`python3 reference/merlin_atl.py c 008f`.

## A phone is plugged in

A BIS-34D (the 34-button display phone) is plugged into a live jack. Three things happen
in order.

### 1. The empty jack gets its first reply

The control unit polls the jack every 25 ms with a filler and gets nothing back.
Then the phone answers: `0043` = on hook, no key down.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  36975.175  1100     -       -                                              no reply
  37000.175  1100     -       -                                              no reply
  37025.175  1100     -       -                                              no reply
  37050.173  1100     0043    -                                              on hook
  37075.173  1100     0043    -                                              on hook
```

### 2. The control unit sets the phone up

50 ms after the first reply it sends seven words, one per poll. These put the phone in a
known state: all lamps cleared, ringer quiet, loudspeaker off, and the red lamp lit on
Line A.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  37100.170  1800     0043    CLEAR  lamps 81 to 8F                          on hook
  37125.170  1900     0043    CLEAR  lamps 91 to 9C                          on hook
  37150.170  1a00     0043    CLEAR  lamps A1 to AC                          on hook
  37175.168  1000     0043    STOP                                           on hook
  37200.167  1185     0043    SPKR   off                                     on hook
  37225.165  1832     0043    LAMP   Line A        red                       on hook
  37250.165  1190     0043    ADDR   19 = 0 (no known job)                   on hook
```

The first hex digit of a control word is the phase bit and can be ignored when reading:
`1832` and `0832` are both `83=2`.

### 3. The lamp scan begins, and never stops

From here on the control unit does one thing over and over. It goes through every lamp
on the phone, one after another, and says what that lamp should show. `A3=0` means
"lamp A3: off". The phone is idle, so nearly every lamp is told "off".

Every second poll is a filler. So the pattern on the wire is lamp, filler, lamp, filler:

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  37275.165  1a10     0043    LAMP   A1            off                       on hook
  37300.162  1a20     0043    LAMP   A2            off                       on hook
  37325.162  1100     0043    -                                              on hook
  37350.163  1a30     0043    LAMP   A3            off                       on hook
  37375.160  1100     0043    -                                              on hook
  37400.160  1a40     0043    LAMP   A4            off                       on hook
  37425.157  0100     0043    -                                              on hook
  37450.158  0a50     0043    LAMP   A5            off                       on hook
             ...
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

### 1. The call arrives

The Line A lamp was `2` (red: selected). It goes to `6`: red steady, green flashing,
"ringing, lift to answer". Half a second later comes the stop word that precedes every
ring, then the ring itself.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
   4577.438  1836     0043    LAMP   Line A        red + green flash         on hook
             ...
   5052.415  0000     0043    STOP                                           on hook
   5077.415  008f     0043    RING   outside call, ring 4                    on hook
```

### 2. The handset is lifted

The status word changes from `0043` to `0143`: off hook. 175 ms later the control unit
answers. Line A goes to `3` (red and green steady: in use here). No more rings are sent.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
   8427.260  0100     0143    -                                              HANDSET UP
             ...
   8602.253  1931     0143    LAMP   own station   green                     off hook
   8627.253  1833     0143    LAMP   Line A        red + green               off hook
             ...
   9127.228  0000     0143    STOP                                           off hook
```

### 3. Station 11 picks up its handset, then joins the call

First station 11 takes Line B, which shows here as green ("in use elsewhere"). Then it
lets go of Line B and presses Line A. Line A goes to `F`: red and green flashing in
turn, meaning someone else is on your call. The `6` in between is a one-poll step.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
   9827.198  1941     0143    LAMP   station 11    green                     off hook
   9852.195  1851     0143    LAMP   Line B        green                     off hook
             ...
  11102.137  0850     0143    LAMP   Line B        off                       off hook
  11127.138  0836     0143    LAMP   Line A        red + green flash         off hook
  11152.135  083f     0143    LAMP   Line A        red/green in turn         off hook
```

### 4. Station 11 hangs up

The same steps in reverse.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  16501.890  0940     0143    LAMP   station 11    off                       off hook
  16526.890  0836     0143    LAMP   Line A        red + green flash         off hook
  16551.888  1833     0143    LAMP   Line A        red + green               off hook
```

### 5. Hold is pressed

The phone reports key code `63` for as long as Hold is down, here four polls. The
control unit answers after the release with the hold sequence `7`, `3`, `1`, `8`. Value
`8` is green rapid flash: held by this phone.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  19976.730  1000     0163    STOP   (scan)                                  off hook, HOLD down
  20001.730  1100     0163    -                                              off hook, HOLD down
  20026.730  1100     0163    -                                              off hook, HOLD down
  20051.727  0100     0163    -                                              off hook, HOLD down
  20076.728  0100     0143    -                                              off hook
  20101.725  0837     0143    LAMP   Line A        value 7 (step)            off hook
  20126.725  0837     0143    LAMP   Line A        value 7 (step)            off hook
  20151.723  0833     0143    LAMP   Line A        red + green               off hook
  20176.722  0831     0143    LAMP   Line A        green                     off hook
  20201.720  0838     0143    LAMP   Line A        green rapid flash         off hook
```

### 6. The handset is put down

The call stays on hold. 175 ms after the phone reports on hook, the selected line moves
to Line B, so that lifting the handset would start a new call and not retrieve the held
one.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  22051.635  0100     0043    -                                              HANDSET DOWN
             ...
  22226.627  0930     0043    LAMP   own station   off                       on hook
  22251.628  0852     0043    LAMP   Line B        red                       on hook
```

### 7. The Line A button is pressed, handset still down

Key code `68` is the Line A button. Line B loses its red lamp, and Line A goes to `A`:
red steady with green rapid flash, meaning held and selected.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  29801.280  1930     0068    LAMP   own station   off  (scan)               on hook, LINE A down
  29826.280  1100     0068    -                                              on hook, LINE A down
  29851.278  1850     0068    LAMP   Line B        off                       on hook, LINE A down
  29876.278  183a     0068    LAMP   Line A        red + green rapid flash   on hook, LINE A down
  29901.275  1940     0043    LAMP   station 11    off  (scan)               on hook
```

### 8. The handset is lifted and the call comes back

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  35251.030  0100     0143    -                                              HANDSET UP
             ...
  35401.025  0931     0143    LAMP   own station   green                     off hook
  35426.022  0833     0143    LAMP   Line A        red + green               off hook
```

### 9. Hang up

The call ends. Line A returns to `2`, where it started.

```text
    time ms  control  status  what the control unit said                     what the phone said
  ---------  -------  ------  ---------------------------------------------  -------------------
  36850.957  1100     0043    -                                              HANDSET DOWN
             ...
  37075.947  0930     0043    LAMP   own station   off                       on hook
  37100.945  0832     0043    LAMP   Line A        red                       on hook
```

---

next: [8. Open questions →](08-open-questions.md)
