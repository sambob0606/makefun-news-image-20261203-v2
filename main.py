#!/usr/bin/env python3
"""The World in One Day: Thursday 3 December 2026.

Draws a 1024x1024 front-page style PNG summing up the world news of
3 December 2026 and writes it to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png). Standard library only, deterministic.
"""
import binascii
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (20, 33, 61)
NAVY = (16, 42, 84)
AMBER = (245, 176, 65)
WHITE = (255, 255, 255)
RED = (192, 57, 43)
TEAL = (14, 116, 120)
PLUM = (110, 62, 120)
GREEN = (46, 125, 50)
RUST = (180, 96, 32)
SLATE = (84, 96, 120)
GREY = (90, 90, 90)

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "+": ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


class Canvas:
    def __init__(self, width, height, color):
        self.w = width
        self.h = height
        self.px = bytearray(color * (width * height))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                start = max(x, 0)
                end = min(x + w, self.w)
                if end > start:
                    i = (yy * self.w + start) * 3
                    self.px[i:i + (end - start) * 3] = bytes(color) * (end - start)

    def border(self, x, y, w, h, color, t=3):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if r * r <= d <= (r + t) * (r + t):
                    self.set(xx, yy, color)

    def line(self, x1, y1, x2, y2, color, t=3):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            x = x1 + (x2 - x1) * s // steps
            y = y1 + (y2 - y1) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, color)

    def text(self, x, y, s, color, scale=2):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale, scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=2):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, color, scale=2):
        x = (self.w - self.text_w(s, scale)) // 2
        self.text(x, y, s, color, scale)

    def wrap(self, x, y, s, color, scale, max_w, line_h):
        words = s.upper().split()
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for i, line in enumerate(lines):
            self.text(x, y + i * line_h, line, color, scale)
        return y + len(lines) * line_h

    def png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", binascii.crc32(body) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def icon_mall(c, x, y, color):
    c.rect(x + 8, y + 28, 56, 44, color)
    c.rect(x + 16, y + 38, 12, 12, WHITE)
    c.rect(x + 36, y + 38, 12, 12, WHITE)
    c.rect(x + 28, y + 56, 16, 16, WHITE)
    c.line(x + 58, y + 4, x + 40, y + 26, RED, 5)
    c.circle(x + 38, y + 28, 8, AMBER)


def icon_ship(c, x, y, color):
    c.rect(x + 8, y + 48, 58, 12, color)
    c.rect(x + 18, y + 36, 26, 12, color)
    c.rect(x + 50, y + 28, 8, 20, color)
    c.circle(x + 54, y + 20, 8, RED)
    c.circle(x + 62, y + 14, 5, AMBER)
    for i in range(3):
        c.line(x + 6 + i * 22, y + 68, x + 20 + i * 22, y + 68, TEAL, 4)


def icon_chip(c, x, y, color):
    c.rect(x + 16, y + 16, 42, 42, color)
    c.rect(x + 28, y + 28, 18, 18, WHITE)
    for i in range(4):
        c.rect(x + 20 + i * 10, y + 6, 4, 10, color)
        c.rect(x + 20 + i * 10, y + 58, 4, 10, color)
        c.rect(x + 6, y + 20 + i * 10, 10, 4, color)
        c.rect(x + 58, y + 20 + i * 10, 10, 4, color)
    c.line(x + 12, y + 66, x + 34, y + 56, RED, 4)
    c.line(x + 34, y + 56, x + 62, y + 70, RED, 4)


def icon_shield(c, x, y, color):
    c.rect(x + 14, y + 8, 46, 34, color)
    c.circle(x + 37, y + 42, 23, color)
    c.circle(x + 37, y + 32, 6, WHITE)
    c.ring(x + 37, y + 32, 12, WHITE, 3)
    c.line(x + 37, y + 20, x + 37, y + 44, WHITE, 3)


def icon_flood(c, x, y, color):
    c.line(x + 6, y + 46, x + 30, y + 16, color, 5)
    c.line(x + 30, y + 16, x + 52, y + 46, color, 5)
    c.line(x + 38, y + 46, x + 56, y + 26, color, 5)
    c.line(x + 56, y + 26, x + 70, y + 46, color, 5)
    for i in range(3):
        c.line(x + 4 + i * 24, y + 58, x + 20 + i * 24, y + 58, TEAL, 5)
        c.line(x + 10 + i * 24, y + 68, x + 26 + i * 24, y + 68, TEAL, 5)


def icon_ballot(c, x, y, color):
    c.rect(x + 10, y + 38, 54, 34, color)
    c.rect(x + 22, y + 44, 30, 6, WHITE)
    c.rect(x + 24, y + 12, 26, 26, WHITE)
    c.border(x + 24, y + 12, 26, 26, color, 3)
    c.line(x + 29, y + 25, x + 35, y + 31, GREEN, 4)
    c.line(x + 35, y + 31, x + 46, y + 18, GREEN, 4)


PANELS = [
    ("UKRAINE - WAR", RED, "KYIV MALL HIT BY MISSILE",
     "A Russian ballistic missile strikes a shopping centre in Kyiv: 4 killed, 26 wounded (AP). Zelenskyy presses allies for more air defence.",
     icon_mall),
    ("MIDDLE EAST", RUST, "TANKER BURNS IN HORMUZ",
     "Iran's IRGC says a tanker hit a sea mine leaving the Strait of Hormuz and caught fire (Reuters). Houthi debris hits a Riyadh tower, 4 hurt.",
     icon_ship),
    ("TECH + MARKETS", PLUM, "HUANG FACES THE SENATE",
     "Nvidia chief Jensen Huang testifies in Washington; shares slip 1.3%. Bitcoin falls about 14% as encryption warnings spread.",
     icon_chip),
    ("EUROPE - SECURITY", TEAL, "DENMARK JOINS NUCLEAR SHIELD",
     "Frederiksen and Macron sign nuclear-deterrence cooperation in Paris, citing Russian sabotage and cyberattacks in Europe (Reuters).",
     icon_shield),
    ("CLIMATE - ASIA", GREEN, "NEPAL FLOOD TOLL CONFIRMED",
     "Nepal declares 3,915 people missing since August floods dead, opening the way to compensation. WMO: strongest El Nino since 1950s records.",
     icon_flood),
    ("AFRICA - POLITICS", SLATE, "ETHIOPIA TURNS PRESIDENTIAL",
     "Parliament approves a shift from a parliamentary to a presidential system. Abiy Ahmed plans to become president in April 2027 (Reuters).",
     icon_ballot),
]


def draw_panel(c, x, y, w, h, tag, color, head, body, icon):
    c.rect(x, y, w, h, WHITE)
    c.border(x, y, w, h, INK, 3)
    c.rect(x, y, w, 34, color)
    c.text(x + 14, y + 10, tag, WHITE, 2)
    icon(c, x + w - 88, y + 40, color)
    c.wrap(x + 14, y + 48, head, INK, 3, w - 112, 26)
    c.wrap(x + 14, y + 126, body, (40, 40, 40), 2, w - 28, 20)


def main():
    c = Canvas(W, H, PAPER)
    c.rect(0, 0, W, 168, NAVY)
    c.text_center(26, "THE WORLD IN ONE DAY", WHITE, 7)
    c.text_center(104, "THURSDAY 3 DECEMBER 2026", AMBER, 5)
    c.text_center(184, "SIX STORIES THAT SHAPED THE DAY", INK, 2)

    margin = 24
    gap = 16
    pw = (W - 2 * margin - gap) // 2
    ph = 232
    for i, (tag, color, head, body, icon) in enumerate(PANELS):
        col = i % 2
        row = i // 2
        x = margin + col * (pw + gap)
        y = 214 + row * (ph + 14)
        draw_panel(c, x, y, pw, ph, tag, color, head, body, icon)

    c.rect(0, 950, W, 74, NAVY)
    c.text_center(960, "ALSO: INDIA UPPER HOUSE BACKS 850-SEAT LOK SABHA", WHITE, 2)
    c.text_center(986, "HAITI FORCES RETAKE CARREFOUR SITES FROM GANGS", AMBER, 2)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(c.png())


if __name__ == "__main__":
    main()
