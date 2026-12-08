#!/usr/bin/env python3
"""MERLIN ATL frames in about a hundred lines: build them, check them, read them.

    python3 merlin_atl.py                 run the self-test
    python3 merlin_atl.py c 008f          explain a control word (control unit -> set)
    python3 merlin_atl.py s 0163          explain a status word (set -> control unit)
    python3 merlin_atl.py bits 008f       the 24 bits as they go on the wire

Needs only the Python standard library. Everything here restates docs/02 to docs/04;
if the two ever disagree, the documents are right.

Copyright (c) 2026 Chris Wallace. MIT License, see LICENSE-MIT.
"""
import sys


def crc8(word):
    """Check byte for a 16-bit word: CRC-8, polynomial 0x9B, start 0xFF, result
    inverted, most significant bit first."""
    c = 0xFF
    for byte in (word >> 8, word & 0xFF):
        c ^= byte
        for _ in range(8):
            c = ((c << 1) ^ 0x9B) & 0xFF if c & 0x80 else (c << 1) & 0xFF
    return c ^ 0xFF


def frame_bits(word):
    """The 24 bits of a frame, first bit sent on the left."""
    return format((word << 8) | crc8(word), "024b")


def parse_frame(bits):
    """24 bits as a string -> the 16-bit word. Raises ValueError on a bad check."""
    if len(bits) != 24 or set(bits) - set("01"):
        raise ValueError("a frame is exactly 24 bits")
    word, check = int(bits[:16], 2), int(bits[16:], 2)
    if crc8(word) != check:
        raise ValueError("check byte is %02X, expected %02X" % (check, crc8(word)))
    return word


LAMP_LOOKS = {
    0x0: "off", 0x1: "green steady", 0x2: "red steady", 0x3: "red and green steady",
    0x4: "green slow flash", 0x5: "green wink", 0x6: "red steady, green slow flash",
    0x7: "passing step on Hold or Transfer (look not known)",
    0x8: "green rapid flash", 0xA: "red steady, green rapid flash",
    0xD: "red wink, green slow flash", 0xF: "red and green flashing in turn",
}
SPEAKER = {5: "loudspeaker off", 4: "speakerphone (pins 4-5)",
           1: "voice announcement (pins 7-8, with beep)", 3: "group page (pins 7-8, no beep)"}
ALERT_TYPES = {
    0x0F: "outside-call ring", 0x0B: "outside-call ring, quiet (call waiting)",
    0x17: "transfer ring", 0x13: "transfer ring, quiet",
    0x03: "program-mode reminder", 0x16: "short ring (hold reminder, line free)",
    0x12: "short ring, quiet", 0x0E: "intercom beep", 0x0A: "intercom beep, quiet",
    0x05: "signal beep, until the next 0x0000", 0x01: "signal beep, quiet",
    0x1E: "System Reset confirmation",
}
KEYS = {
    0x48: "1", 0x50: "2", 0x58: "3", 0x49: "4", 0x51: "5", 0x59: "6",
    0x4A: "7", 0x52: "8", 0x5A: "9", 0x4B: "*", 0x53: "0", 0x5B: "#",
    0x4C: "Speaker", 0x4D: "Message", 0x4E: "Recall",
    0x62: "Transfer", 0x63: "Hold", 0x6A: "Conference", 0x6B: "Drop",
    # buttons with lamps, above the dial pad: key code -> lamp address
    0x69: "button 81", 0x61: "button 82", 0x68: "button 83", 0x60: "button 84",
    0x78: "button 85", 0x70: "button 86", 0x79: "button 87", 0x71: "button 88",
    0x7A: "button 89", 0x72: "button 8A",
    # first 12-button column of a 34-button set, bottom to top
    0x64: "button 91", 0x5C: "button 92", 0x54: "button 93", 0x55: "button 94",
    0x5D: "button 95", 0x65: "button 96", 0x66: "button 97", 0x5E: "button 98",
    0x56: "button 99", 0x57: "button 9A", 0x5F: "button 9B", 0x67: "button 9C",
    # second 12-button column, bottom to top
    0x7C: "button A1", 0x74: "button A2", 0x6C: "button A3", 0x6D: "button A4",
    0x75: "button A5", 0x7D: "button A6", 0x7E: "button A7", 0x76: "button A8",
    0x6E: "button A9", 0x6F: "button AA", 0x77: "button AB", 0x7F: "button AC",
}


def describe_control(word):
    """Plain words for a control word (control unit -> set)."""
    notes = []
    if word & 0x8000:
        notes.append("bit 15: last poll not answered")
    if word & 0x4000:
        notes.append("bit 14 (meaning not known)")
    notes.append("phase %d" % ((word >> 12) & 1))
    addr, value = (word >> 4) & 0xFF, word & 0xF
    code = word & 0xFF
    if addr < 0x10:
        if code == 0:
            what = "stop / no alert"
        elif code == 0xD6:
            what = "alert D6: administration refusal (short low ring)"
        elif code == 0xBE:
            what = "alert BE: System Reset confirmation"
        else:
            kind = ALERT_TYPES.get(code & 0x1F, "alert type %02X, never seen" % (code & 0x1F))
            what = "alert %02X: %s, ring choice %d" % (code, kind, code >> 5)
    elif addr == 0x10:
        what = "filler"
    elif addr == 0x18:
        what = "loudspeaker: " + SPEAKER.get(value, "value %X, never seen" % value)
    elif addr == 0x19:
        what = "address 19 (always 0, no known job)"
    elif addr in (0x80, 0x90, 0xA0):
        what = "clear lamp block %02X" % addr
    elif addr == 0x8E:
        what = "Speakerphone lamp " + ("on" if value else "off")
    elif addr == 0x8F:
        what = "Message lamp " + ("on" if value else "off")
    elif 0x81 <= addr <= 0x8A or 0x91 <= addr <= 0x9C or 0xA1 <= addr <= 0xAC:
        what = "lamp %02X = %X: %s" % (addr, value, LAMP_LOOKS.get(value, "never seen"))
    else:
        what = "address %02X, never seen" % addr
    return "%04X  %s  (%s)" % (word, what, ", ".join(notes))


def describe_status(word):
    """Plain words for a status word (set -> control unit)."""
    parts = ["handset off hook" if word & 0x0100 else "on hook"]
    if word & 0x0400:
        parts.append("T/P switch at P")
    if word & 0x0800:
        parts.append("T/P switch at T")
    low = word & 0xFF
    if low in (0x42, 0x43):
        parts.append("no key" + (" (display set)" if low == 0x43 else ""))
    else:
        parts.append("key down: " + KEYS.get(low, "code %02X, never seen" % low))
    if word & 0xC000:
        parts.append("top bits %X (link flags, meaning not settled)" % (word >> 14))
    return "%04X  %s" % (word, ", ".join(parts))


# Check bytes read off the wire, and the example frame of US 5,048,080 (0x0005).
VECTORS = {0x0100: 0x58, 0x1100: 0xA3, 0x0000: 0x4E, 0x1000: 0xB5, 0x0005: 0x14,
           0x0043: 0xB0, 0x0042: 0x2B, 0x008F: 0xAB, 0x8100: 0x77, 0x9100: 0x8C}


def selftest():
    for word, check in VECTORS.items():
        assert crc8(word) == check, "%04X" % word
        assert parse_frame(frame_bits(word)) == word
    assert frame_bits(0x008F) == "000000001000111110101011"
    assert frame_bits(0x0005) == "000000000000010100010100"
    print("self-test passed: %d check bytes" % len(VECTORS))


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        selftest()
    elif len(args) == 2 and args[0] == "c":
        print(describe_control(int(args[1], 16)))
    elif len(args) == 2 and args[0] == "s":
        print(describe_status(int(args[1], 16)))
    elif len(args) == 2 and args[0] == "bits":
        print(frame_bits(int(args[1], 16)))
    else:
        sys.exit(__doc__)
