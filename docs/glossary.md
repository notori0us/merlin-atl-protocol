# Glossary

[← 8. Open questions](08-open-questions.md) · [README](../README.md) · next: [Method and sources →](method-and-sources.md)

## Words this write-up uses

| Word | Meaning |
|---|---|
| **Alert** | A ring or beep from the phone's ringer, started by one control word |
| **Control word** | The 16 bits the control unit sends in each poll |
| **Filler** | The control word `10=0`, sent when there is nothing to say |
| **Frame** | 24 bits on the data pair: a 16-bit word and its CRC-8 |
| **Lamp scan** | The endless loop in which the control unit resends every lamp, 2.2 s per pass |
| **Phase bit** | Bit 12 of every control word. It flips every 0.5 s and times the slow lamp flash |
| **Poll** | One exchange: a control frame and the status frame that answers it. One every 25 ms |
| **Ring choice** | A number from 0 to 7 that picks one of eight ring patterns for a station. AT&T's name is "personalized ring" |
| **Selected line** | The line a phone will take when its handset is lifted. Shown by a red lamp |
| **Status word** | The 16 bits the phone sends back in each poll |
| **Tick** | The control unit's free-running 1.025 s beat that rings are timed on |
| **`83=6`** | Shorthand for "a control word with address 83 and value 6" |

## MERLIN words

| Word | Meaning |
|---|---|
| **Administration** | Setting up the whole system from the attendant's phone: lines per station, restrictions, paging groups |
| **ATL** | Analog Terminal Link. AT&T's name, in its System 25 and MERLIN II manuals, for the interface these phones use: the System 25 manual says its 7300H voice terminals "are the same as those used with MERLIN Communications Systems" and "connect to ports on the Analog Terminal Link (ATL) Line" circuit pack. The classic MERLIN manuals never use the term |
| **Attendant** | The phone on the first station jack (station 10). It can administer the system |
| **Auto Dial** | A one-touch button. An *Intercom* Auto Dial button calls another station and its lamp shows whether that station is busy. An *Outside* Auto Dial button dials a stored number |
| **BIS** | "Built-in speakerphone". The BIS-10 and BIS-34 are later phone models. The BIS-34D adds a display |
| **Bridging** | A second phone joining a call by pressing the same line button |
| **Button-free** | A setting that lets a station use outside lines it has no buttons for |
| **Control unit** | The box all the phones and outside lines plug into. The 410 takes 4 lines and 10 phones |
| **Do Not Disturb** | A feature button that stops the phone ringing |
| **Feature Package** | A plug-in cartridge with the system's program. This write-up describes Feature Package 2 |
| **HFAI** | "Hands-free answer on intercom": a button on the phone that lets you answer a voice announcement without lifting the handset |
| **Intercom** | A call between two stations of the same system. Each phone has two Intercom buttons |
| **Line** | An outside telephone line. The 410 has four: Lines A to D |
| **Line Request** | Pressing the button of a busy line to be told when it is free |
| **Manual Signaling** | Beeping another phone by holding its button down |
| **Program mode** | The state of a phone with its T/P switch at P, for setting up its own buttons and ring |
| **Set**, **voice terminal** | AT&T's words for a phone |
| **Station** | A phone's position in the system, numbered 10 to 19 on a 410 |
| **T/P switch** | A three-position switch on each phone: T (test, spring-loaded), centre (normal), P (program) |
| **Transfer Return** | An unanswered transfer coming back to ring at the phone that sent it |
| **Voice announcement** | An intercom call that comes straight out of the called phone's loudspeaker after a beep, instead of ringing |

---

next: [Method and sources →](method-and-sources.md)
