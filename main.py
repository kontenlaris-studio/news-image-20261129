"""News Image 29 Nov 2026 — one 1024x1024 poster of the day's world news.

Renders with a hand-built 5x7 bitmap font and a hand-rolled PNG encoder,
standard library only. Deterministic: same input bytes produce the same
output bytes on every run.
"""

import hashlib
import os
import struct
import zlib


W = 1024
H = 1024

# --- palette ---------------------------------------------------------------
INK = (14, 27, 46)        # deep navy page background
PAPER = (250, 247, 238)   # warm paper for story panels
PAPER_DIM = (232, 227, 214)
RED = (139, 30, 30)       # masthead band
GOLD = (214, 164, 65)     # accent rules and chips
LEAD_BG = (255, 255, 255)
DARK = (20, 20, 20)
GREY = (90, 90, 90)
BLUE = (31, 68, 120)
WHITE = (255, 255, 255)
CREAM = (250, 247, 238)


# --- 5x7 bitmap font -------------------------------------------------------
# Each glyph is seven rows of five pixels. Uppercase, digits and a small
# set of punctuation only; the poster copy is written to match.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}

BLANK = ("00000",) * 7


def text_width(text, scale):
    """Pixel width of text at the given scale, one blank column per glyph."""
    return len(text) * 6 * scale


def draw_text(px, x, y, text, scale, color):
    """Draw uppercase text left-aligned at (x, y)."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            xx = cx + col * scale + dx
                            yy = y + row * scale + dy
                            if 0 <= xx < W and 0 <= yy < H:
                                px[yy][xx] = color
        cx += 6 * scale
    return cx


def draw_text_right(px, x_right, y, text, scale, color):
    draw_text(px, x_right - text_width(text, scale), y, text, scale, color)


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def rect(px, x0, y0, x1, y1, color):
    for yy in range(max(0, y0), min(H, y1)):
        row = px[yy]
        for xx in range(max(0, x0), min(W, x1)):
            row[xx] = color


def hline(px, x0, x1, y, color, thick=1):
    rect(px, x0, y, x1, y + thick, color)


# --- the day's stories -----------------------------------------------------
# All six verified against live reporting on 29 Nov 2026 (Reuters, CNN,
# New York Times, The Hindu, OPEC). No story is invented.

LEAD = {
    "tag": "LEAD STORY - SPAIN DECIDES",
    "headline": "SPAIN VOTES IN SNAP ELECTION AS RIGHT LEADS POLLS",
    "body": [
        "SPANIARDS VOTE TODAY IN A SNAP GENERAL ELECTION",
        "CALLED BY PM PEDRO SANCHEZ, WHO SEEKS A MAJORITY",
        "FOR HIS SOCIALISTS AFTER A TERM OF GRIDLOCK.",
    ],
    "chips": ["PP 31%", "VOX 18%", "PSOE 30%"],
    "source": "REUTERS - LIVE RESULTS",
}

STORIES = [
    {
        "tag": "ISRAEL",
        "headline": "NETANYAHU OFFERS RIVAL EISENKOT FIRST TURN AS PM",
        "body": [
            "NETANYAHU OFFERS TO LET RIVAL GADI EISENKOT SERVE",
            "FIRST AS PM IN A ROTATION UNITY DEAL. TALKS TODAY.",
        ],
        "source": "REUTERS / CNN",
    },
    {
        "tag": "SAUDI ARABIA",
        "headline": "SAUDI INTERCEPTS HOUTHI MISSILE AIMED AT RIYADH",
        "body": [
            "AIR DEFENCES STOP A CRUISE MISSILE AIMED AT",
            "RIYADH. HOUTHIS CLAIM HITS ON THE AIRPORT",
            "AND JAZAN REFINERY.",
        ],
        "source": "REUTERS",
    },
    {
        "tag": "RUSSIA - UKRAINE WAR",
        "headline": "BRAZILIANS LURED BY HIGH PAY, DUPED INTO FIGHTING FOR RUSSIA",
        "body": [
            "MEN PROMISED HIGH SALARIES WERE DUPED INTO",
            "FIGHTING FOR RUSSIA IN UKRAINE, A NYT",
            "REPORT FINDS.",
        ],
        "source": "THE NEW YORK TIMES",
    },
    {
        "tag": "DAVIS CUP",
        "headline": "ALCARAZ POWERS SPAIN INTO DAVIS CUP FINAL",
        "body": [
            "CARLOS ALCARAZ BEATS BRITAIN 2-0 TO SEND SPAIN",
            "INTO THE DAVIS CUP FINAL ON HOME SOIL.",
        ],
        "source": "THE HINDU",
    },
    {
        "tag": "ENERGY",
        "headline": "OPEC+ MEETS SUNDAY AS HORMUZ STAYS SHUT",
        "body": [
            "OPEC+ MINISTERS MEET TODAY WITH GULF SUPPLY IN",
            "FOCUS AS IRAN KEEPS THE STRAIT OF HORMUZ CLOSED.",
        ],
        "source": "OPEC / EUROPESAYS",
    },
]

NUMBERS = [
    ("31%", "PP LEADS SPAIN POLLS"),
    ("400K", "JAZAN REFINERY BPD"),
    ("2-0", "ALCARAZ, DAVIS CUP"),
    ("61", "SEATS TO RULE ISRAEL"),
]


def draw_lead(px, x, y, w, h):
    rect(px, x, y, x + w, y + h, LEAD_BG)
    rect(px, x, y, x + 8, y + h, RED)
    ix = x + 26
    draw_text(px, ix, y + 16, LEAD["tag"], 2, RED)
    draw_text_right(px, x + w - 26, y + 16, LEAD["source"], 2, GREY)
    lines = wrap(LEAD["headline"], 38)
    yy = y + 48
    for line in lines:
        draw_text(px, ix, yy, line, 4, DARK)
        yy += 36
    yy += 6
    for line in LEAD["body"]:
        draw_text(px, ix, yy, line, 2, DARK)
        yy += 19
    yy += 8
    cx = ix
    for chip in LEAD["chips"]:
        cw = text_width(chip, 2) + 24
        rect(px, cx, yy, cx + cw, yy + 30, INK)
        draw_text(px, cx + 12, yy + 8, chip, 2, GOLD)
        cx += cw + 12
    draw_text_right(px, x + w - 26, yy + 8, "POLLS: RIGHT COALITION FAVOURED", 2, GREY)


def draw_panel(px, x, y, w, h, story):
    rect(px, x, y, x + w, y + h, PAPER)
    rect(px, x, y, x + w, y + 6, GOLD)
    ix = x + 18
    draw_text(px, ix, y + 18, story["tag"], 2, BLUE)
    lines = wrap(story["headline"], 24)
    yy = y + 46
    for line in lines:
        draw_text(px, ix, yy, line, 3, DARK)
        yy += 27
    yy += 4
    # Body is re-wrapped to the panel's real inner width (36 chars at
    # scale 2) so no line can run past the panel edge.
    body_lines = wrap(" ".join(story["body"]), 36)[:3]
    for line in body_lines:
        draw_text(px, ix, yy, line, 2, (52, 52, 52))
        yy += 18
    # Source sits in the last 16 px of the panel, clear of the body text.
    draw_text(px, ix, y + h - 16, story["source"], 1, GREY)


def draw_numbers(px, x, y, w, h):
    rect(px, x, y, x + w, y + h, INK)
    rect(px, x, y, x + w, y + 6, GOLD)
    ix = x + 18
    draw_text(px, ix, y + 18, "BY THE NUMBERS", 2, GOLD)
    yy = y + 50
    for value, label in NUMBERS:
        draw_text(px, ix, yy, value, 3, WHITE)
        draw_text(px, ix + 120, yy + 4, label, 2, (200, 205, 215))
        yy += 34


def render():
    px = [[INK for _ in range(W)] for _ in range(H)]

    # Masthead band.
    rect(px, 24, 24, 1000, 96, RED)
    draw_text(px, 44, 40, "WORLD NEWS", 7, WHITE)
    draw_text_right(px, 980, 52, "29 NOV 2026", 3, (255, 220, 180))

    # Subhead line with date and sources.
    draw_text(px, 28, 108, "SUNDAY, 29 NOVEMBER 2026", 2, GOLD)
    draw_text_right(px, 996, 108, "SOURCES: REUTERS, CNN, NYT, THE HINDU", 2, (170, 175, 185))
    hline(px, 28, 996, 134, GOLD, 3)

    # Lead story, full width.
    draw_lead(px, 28, 146, 968, 228)

    # Grid: two columns, three rows. Last cell is the numbers panel.
    gx0, gx1 = 28, 524
    gw = 472
    gy = [386, 598, 810]
    gh = 200
    for i, story in enumerate(STORIES):
        row, col = divmod(i, 2)
        draw_panel(px, gx0 if col == 0 else gx1, gy[row], gw, gh, story)
    draw_numbers(px, gx1, gy[2], gw, gh)

    return px


# --- PNG encoder -----------------------------------------------------------
def png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def write_png(px, path):
    raw = bytearray()
    for row in px:
        raw.append(0)
        for r, g, b in row:
            raw += bytes((r, g, b))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += png_chunk(b"IHDR", ihdr)
    blob += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += png_chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(blob)
    return blob


def main():
    px = render()
    os.makedirs("/output", exist_ok=True)
    blob = write_png(px, "/output/entry.png")
    digest = hashlib.sha256(blob).hexdigest()
    print("wrote /output/entry.png")
    print("size: %d bytes" % len(blob))
    print("sha256: %s" % digest)


if __name__ == "__main__":
    main()
