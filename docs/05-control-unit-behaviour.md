# 5. How the control unit behaves

[← 4. Status words](04-status-words.md) · [README](../README.md) · next: [6. Sounds →](06-sounds.md)

**In short:** the rules a MERLIN 410 with Feature Package 2 follows when it decides
what to send, then each feature in a line or two.

Words like *line*, *station*, *Intercom* and *attendant* are explained in the
[glossary](glossary.md). The examples use the factory button layout: lamps `83`, `85`,
`87`, `89` are Lines A to D, and `81`, `82` are the two Intercom buttons.

## The model

The phone has no memory. It reports the hook switch, the T/P switch and the one key
that is down. The control unit answers with lamp words, the loudspeaker word and alert
words, and only when something changes. Otherwise it sends the lamp scan and fillers.

State a control unit has to hold:

| Per | What it remembers |
|---|---|
| Line | Idle, ringing, in use (by whom), held (by whom), or parked by a transfer (from, to, since when) |
| Station | Hook and switch position. Mode: normal, program or administration. Which line is selected. Speaker state. What each button is programmed as. Ring option per line. Ring choice 0 to 7. Feature settings such as Do Not Disturb and Privacy. Which lines it may use. Call restriction. Message waiting. Stored numbers |
| System | Transfer Return count, paging groups, system speed-dial numbers, option switches |

## The general rules

### Reaction times

- One control word per poll, in place of a filler.
- A key that changes a lamp is answered 25 to 75 ms after it first shows, usually 50 ms.
- Lifting the handset is answered 125 to 175 ms after the off-hook report.
- Hanging up is answered 200 to 225 ms after the on-hook report.
- A sequence of several words goes out on consecutive polls.

### Keys that get no answer

The control unit answers a key only when a lamp, the speaker or an alert has to change.
It sends nothing at all for:

- dial-pad digits, until a digit completes a code that changes a lamp;
- "prefix" keys such as Conference and Drop, whose effect comes with the next key;
- Transfer, Conference and Drop pressed while idle;
- Recall, and the Message key when no message is waiting;
- every key of a programming sequence;
- a refused or meaningless key.

There is no confirmation tone and no error beep. The two exceptions are the refusal ring
`D6` in administration mode and the confirmation `BE` after a System Reset.

### How a line lamp shows the line's state

A line lamp shows the state of that line *as seen from this phone*.

| State of the line, seen from this phone | Lamp value |
|---|---|
| Idle, not selected | `0` |
| Idle and selected | `2` |
| In use here | `3` |
| In use at another phone | `1` |
| Ringing here and selected | `6` |
| Ringing here but not selected | `4` |
| Held here, or parked here by Transfer | `8` |
| Held, or being transferred, by another phone | `5` |
| Held here and selected, handset down | `A` |
| In use here with another phone bridged on | `F` |
| In use here in a conference | `3` on both lines |

Changes pass through fixed steps, one poll each:

| Change | Lamp values sent, in order |
|---|---|
| Take a line | `2`, `3`. Or from `0`, `4`, `5` or `8`: through `1` to `3` |
| Release a line | `3`, `2` (stays selected) or `3`, `2`, `0` |
| Hold | `3`, `7`, `3`, `1`, `8` |
| Transfer | `3`, `7`, `5`, `8` |
| Conference adds a held line | `8`, `A`, `3` |
| Conference adds a free line | `2`, `3` |
| Drop a conference leg | `3`, `1`, `0` |
| A call starts ringing on a line that is not selected | that lamp `4`, the old selected lamp `0`, that lamp `6` |
| Another phone joins | `3`, `6`, `F` |
| Another phone leaves | `F`, `6`, `3` |

### The selected line

Every phone has at most one **selected line**: the one a lift of the handset will take.
Its lamp is red.

- At idle it is the first idle line in the station's selection order (factory: A, B, C, D).
- If another phone takes that line, the selection moves to the next idle line and comes
  back when the line is free.
- Pressing a line button on hook moves it: old lamp `0`, new lamp `2`. Pressing Intercom
  on hook puts it on Intercom (`81=2`).
- A call ringing here takes it (lamp `6`). Of two ringing calls the newest has it.
- A phone with its own call on hold and the handset down gets the next idle line. So
  lifting the handset never retrieves a held call.
- With no idle line there is no selected line, and lifting the handset draws no reply.

### Loudspeaker

| `18` | `8E` | Meaning | Audio pair |
|---|---|---|---|
| `5` | `0` | Idle, or call on the handset | speech |
| `4` | `1` | Speaker on | speech |
| `1` | `1` | Voice announcement coming in: beep, then speech | paging |
| `3` | `1` | Group page coming in: speech, no beep | paging |

- The Speaker key toggles `5` and `4`. Pressed on hook, it takes the selected line.
- Lifting the handset during a speaker call: the control unit sends `18=5`, `8E=0`
  unasked.
- Hanging up the handset with the speaker on: `18=5` and, one poll later, `18=4`. The
  call stays on the speaker.
- An announcement or page can arrive during a handset call. The two audio pairs are
  independent.

### Rings and the 1.025 s tick

The control unit keeps a free-running tick of 41 polls (1.025 s).

- The first ring of a run waits for the next tick. So it comes anywhere from 25 ms
  before to 1.000 s after the lamp word.
- The ring repeats on **every fifth tick: 5.125 s**. It stops by not being sent
  again.
- The tick slips late by 1 to 3 polls now and then, never early. Real gaps run from
  5.05 to 5.2 s, mean 5.134 s.
- However many lines ring, a phone gets one stream of rings.
- A lone `0x0000` goes out on the first tick after the phone goes off hook, and where a
  once-only quiet ring would have repeated.

Whether the tick is one clock for the system or one per station is **unknown**.

### Station lamps

A button programmed to call another station doubles as that station's status lamp:

| Value | Meaning |
|---|---|
| `0` | That station is idle |
| `1` | It is off hook, on the speaker, or in administration |
| `8` | It is calling, announcing to, paging or signalling *you* |
| `2` | Message sent to it (attendant only) |
| `3` | Busy, and message sent (**seen once**) |

A phone is told nothing about a station it has no button for. Another station's Do Not
Disturb, Privacy and restrictions are never shown.

### Intercom lamps

Lamp `81` is the first Intercom button, `82` the second, used when the first is busy.

| State | Lamp |
|---|---|
| Idle | `0` |
| Intercom selected, on hook | `2` |
| Intercom in use here | `3` (taken off hook: `1`, then `3`) |
| Intercom call coming in, phone idle | `4`, selected-line lamp `0`, then `6` |
| Intercom call coming in, phone busy on a line | `4`, and it stays |
| Released | `3`, `2`, `0`, then the selected-line lamp `2` |

The caller's lamp stays `3` whatever happens to the call. Progress is told only by
[tones](06-sounds.md#the-control-units-tones).

### Hook switch

- Off hook for a single poll (25 ms) is acted on.
- On hook is acted on only if it lasts: 50 ms is ignored, 200 ms ends the call.

So a 100 ms lift on a ringing call answers it and ends it.

### Timers

| Timer | Value |
|---|---|
| Ring repeat | 5.125 s (five ticks) |
| Delayed Ring | First ring 9.6 s after the call arrives (**seen once**) |
| Hold reminder | First one 57.9 to 62.6 s after Hold, then every 62.8 s (2513 polls). One series per phone, however many lines it holds. Not on the ring tick |
| Transfer Return | Count 1: 0.65 s. Count 3: 12.7 to 18.4 s. Count 5: 21.95 s. Timed from the last digit dialled. About one ring period per count, but its own timer |
| Failed Call Pickup | Intercom dropped after 4.2 s (**seen once**) |
| Intercom ringing tone to the caller | 1.05 s on per 4.21 s. Not in step with the called phone's rings |
| Stored-number dialling | First digit 3.3 s after an on-hook seizure. 65 ms tone, 43 ms gap. A programmed pause is 1.65 s |
| Phone stops answering | 10 to 12 flagged polls, then the port is treated as empty |

All the hold-reminder times ever captured lie on a 5.234 s grid that runs on from one
hold to the next. The simplest model (**inferred**): a free-running 5.234 s beat, with
the reminder on the twelfth beat after Hold and every twelfth after that.

Why Transfer Return times spread so widely at one count is **unknown**.

### Program mode and administration

The T/P switch at P puts a phone in **program mode**, where its user sets up buttons and
ring options.

- **Entry** (status bit 10): about 150 ms later `80=0`, `90=0`, `A0=0`. Then `81=1` if
  voice announcements are allowed, else `81=0`. Each line lamp shows its ring option:
  `6` Ring, `D` Delayed Ring, `4` No Ring. Alert `83` follows on the next tick and then
  every 5.125 s.
- **Exit:** the three clear words again, then the normal lamps. The reminder stops.
- Every entry is silent. Whether it was accepted shows only when the feature is used.
- The switch passing through T is ignored at all times.

**Administration mode** is entered from program mode at the attendant's phone: with
option switch 1 on the control unit at Admin, press the Administer button as the first
key. It sets up the whole system: which station has which lines,
restrictions, paging groups.

## Feature by feature

Each row says only what the feature adds to the rules above. "As the rules" means the
rules cover it completely. Unless marked, a row was captured more than once.

### Outside lines

| Feature | What the control unit does |
|---|---|
| Lift, hang up, select a line | As the rules |
| Dialling | Nothing on the data pair. The control unit turns each key into a touch-tone for as long as the key is held, or into loop pulses. Dial tone is the line's own |
| Incoming call | Lamp as the rules, ring `8F` on the tick. If the caller gives up: lamp `0`, selection goes home |
| Line set to Delayed Ring | Lamp `6` for one poll, then `4`. Rings after the delay (**seen once**) |
| Line set to No Ring, or Do Not Disturb | The same start, and no ring ever (**seen once**) |
| Call waiting | The new line's lamp `4`, alert `8B` once, nothing more while off hook |
| Pressing another line button during a call | The current line is released, not held. The new one is taken |
| Line Request | On hook, press the button of a line busy elsewhere: it becomes selected. When it frees: alert `96` once, lamp `2` (**seen once**) |
| Line jack with nothing plugged in | No difference. The line is not tested |
| Every line busy | No selected line. Lift and hang-up draw nothing (**seen once**) |
| Recall | Nothing to the phone. The line gets a timed break (**inferred**) |

### Hold, transfer, conference

| Feature | What the control unit does |
|---|---|
| Hold and retrieve | As the rules. Retrieving at the holder: `8`, `1`, `3`. At another phone: `5`, `1`, `3` there, `1` at the holder |
| Hold reminder | Alert `96`, or `92` if off hook. No lamp change |
| Far end hangs up on a held call | Lamp `8` to `0`, no alert (**seen once**) |
| Transfer, at the sender | Transfer parks the call (`3`, `7`, `5`, `8`). Then the station number. Lamp stays `8` while the target rings, `1` when it answers |
| Transfer, at the target | Lamp `1` to `5` when Transfer is pressed. On the last digit: `4`, old selected lamp `0`, `6`, and alert `97`. Lifting answers |
| Transfer Return | If nobody answers, the sender gets the same ringing picture and alert `97`. The target keeps ringing too. With the count at 0 there is no return, only alert `96` once after about 61 s |
| Announced transfer | The target gets a voice announcement plus the line: `4`, then `6`, and alert `93` once. When the sender hangs up the announcement closes and `97` rings |
| Transfer to a phone with Do Not Disturb | Not delivered until Do Not Disturb goes off, else it returns as usual |
| Conference | Conference, then a line button. Hanging up releases both lines |
| Drop | Drop, then a line button |
| Another phone joins your call | Lamp `F` while it is on. With Privacy on, nothing changes here and the other phone hears silence until Privacy is switched off (**seen once**) |
| Call Pickup | The ringing line's lamp goes `4`, `1`, `3` |

### Intercom, paging, messages

| Feature | What the control unit does |
|---|---|
| Placing an intercom call | Intercom lamps as the rules. Digits are silent, with no touch-tones |
| Voice announcement arrives | `18=1`, `81=4`, `8E=1`, the caller's station lamp `8`. No alert word: the beep is audio. Lifting answers: `18=5`, `81=3`, `8E=0` |
| Intercom call to a phone with announcements off | Intercom lamps and alert `0E` on the tick. No `18`, no `8E`. The caller hears ringing tone |
| Second intercom call | Arrives on `82`. Announced if the speaker is free, else alert `0A` once (**seen once**) |
| Group page | As a voice announcement but with `18=3`. Lifting the handset turns it into an intercom call |
| Manual Signaling | Holding another station's button, with Intercom not active: the target gets alert `05` (`01` if off hook) and sees the presser's station lamp at `8`. `0x0000` when the key is let go. The presser gets nothing |
| Calls that don't go through | Nothing on the data pair. The caller hears busy tone or error tone (tones **seen once**) |
| Messages | The attendant presses Send Message and a station's button: that lamp `2` at the attendant, `8F=1` at the station. The station's Message key clears both |

### Stored numbers

| Feature | What the control unit does |
|---|---|
| Redial and speed-dial codes, off hook | Silent. The control unit dials |
| One-touch outside number, on hook | 175 to 275 ms after the key the control unit switches the speaker on (`18=4`, `8E=1`) and takes the selected line. Then it dials |

### Program mode: the keys that get an answer

| Key | What the control unit does |
|---|---|
| Line button | That line's ring option steps `6` → `D` → `4` → `6` |
| Speaker | The ring choice steps 4, 5, 6, 7, 0, 1, 2, 3. One extra reminder word is sent at once in the new ring: `83`, `A3`, `C3`, `E3`, `03`, `23`, `43`, `63` |
| Intercom | Voice announcements toggle: `81=0` or `81=1` |
| Anything else | Silent |

Outside program mode, feature buttons such as Privacy and Do Not Disturb toggle their
own lamp between `1` and `0` within 50 ms.

### Administration mode

| Action | What the control unit does |
|---|---|
| Entry | `81=3`, `A1=2`, line lamps `4` then `0`, `81=2`. The reminder stops. Other stations see the attendant as busy |
| Select a station | Its button lamp `1`, its lines' lamps `1`, and `81` shows its restriction: `3` none, `2` no outside calls, `6` no toll calls |
| Give or take a line | A line button toggles that line for the station: `1` or `0`. Refused while the station is using the line: alert `D6` |
| Paging group | The members' lamps show `1`. A station button adds or removes. A fourth member is refused silently |
| System Reset | Alert `BE`, all lamps resent (**seen once**) |
| Exit | `A1=0`, normal lamps restored |

### Call restrictions

Nothing on the data pair differs for a restricted station. The line is taken, dial tone
is heard, keys are reported, no refusal is sent. The control unit does not send
the touch-tones to the line.

## Not typical of a healthy MERLIN

Two things about this particular bench:

- This 410 loses all its programming at power-off, most likely because the memory
  battery in its feature cartridge is worn out (**inferred**). No manual read so far says
  what a healthy unit retains.
- Its outside lines come from a modern analog gateway. Dial tone, reorder tone, hold
  music and the disconnect signal are the gateway's, not the MERLIN's.

---

next: [6. Sounds →](06-sounds.md)
