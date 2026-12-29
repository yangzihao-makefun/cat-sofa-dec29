# One image: a cat beside a sofa it definitely never touched.
# The joke is contrast, so the drawing splits the evidence
# from the face: the sofa carries claw marks, a cat-shaped
# dent, fur and a toppled cushion, while the cat sits upright
# with wide innocent eyes and a halo of good behaviour.
# Everything is drawn with plain shapes into a pixel buffer
# and written as a PNG with zlib, no image library needed,
# and the same bytes come out on every run.

import os
import struct
import zlib

W, H = 900, 700
pixels = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, color)


def line(x0, y0, x1, y1, color, thick=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        ellipse(x, y, thick, thick, color)


# Room: warm wall, floorboards, a rug under the scene.
rect(0, 0, W, 500, (238, 226, 205))
rect(0, 500, W, H, (176, 132, 92))
for x in range(0, W, 90):
    line(x, 500, x - 40, H, (150, 108, 72), 2)
ellipse(450, 625, 360, 55, (196, 84, 72))
ellipse(450, 625, 300, 42, (214, 110, 92))

# Sofa: back, arms, seat cushions in a deep teal.
rect(120, 250, 660, 470, (38, 110, 112))
rect(120, 250, 660, 330, (46, 128, 130))
rect(95, 330, 175, 520, (32, 96, 98))
rect(605, 330, 685, 520, (32, 96, 98))
rect(175, 410, 390, 505, (56, 142, 144))
rect(390, 410, 605, 505, (50, 134, 136))
rect(140, 520, 170, 560, (90, 62, 40))
rect(610, 520, 640, 560, (90, 62, 40))

# The evidence on the left cushion: a cat-shaped dent.
ellipse(285, 455, 85, 34, (34, 104, 106))
ellipse(225, 430, 30, 24, (34, 104, 106))
# Claw marks raked down the right cushion and the arm.
for k in range(4):
    line(455 + k * 26, 425, 435 + k * 26, 490, (224, 238, 232), 3)
    line(625 + k * 14, 345, 618 + k * 14, 420, (224, 238, 232), 3)
# Fur everywhere: short pale strokes on cushions and rug.
fur_spots = [(210, 470), (330, 485), (420, 455), (540, 480),
             (260, 600), (480, 615), (620, 590), (180, 430)]
for fx, fy in fur_spots:
    for k in range(5):
        line(fx + k * 7, fy, fx + k * 7 + 10, fy - 6, (245, 240, 225), 2)
# One cushion toppled onto the floor, stuffing escaping.
rect(660, 545, 790, 625, (214, 164, 62))
rect(660, 545, 790, 568, (226, 182, 84))
ellipse(725, 545, 34, 16, (250, 246, 235))
ellipse(700, 532, 20, 12, (250, 246, 235))

# The cat: orange, sitting very upright beside the sofa,
# paws together, tail curled neatly, face pure innocence.
ellipse(770, 500, 78, 105, (232, 145, 58))          # body
ellipse(770, 385, 66, 58, (240, 158, 70))           # head
for sx in (-1, 1):                                   # ears
    for t in range(46):
        width = 30 - t * 30 // 46
        rect(770 + sx * 38 - width // 2, 330 - t,
             770 + sx * 38 + width // 2, 331 - t, (232, 145, 58))
ellipse(770, 520, 44, 66, (250, 214, 160))           # chest
ellipse(738, 598, 30, 16, (240, 158, 70))           # paws
ellipse(802, 598, 30, 16, (240, 158, 70))
for t in range(70):                                  # tail curl
    angle_x = 845 - t
    angle_y = 585 - (t * t) // 90
    ellipse(angle_x, angle_y, 13, 13, (222, 132, 48))
# Wide innocent eyes looking up and away from the sofa.
for ex in (742, 798):
    ellipse(ex, 382, 15, 19, (255, 255, 255))
    ellipse(ex + 5, 375, 7, 10, (30, 30, 34))
    ellipse(ex + 7, 370, 3, 4, (255, 255, 255))
ellipse(770, 408, 8, 6, (214, 110, 120))             # nose
line(770, 414, 758, 424, (120, 70, 40), 2)           # small mouth
line(770, 414, 782, 424, (120, 70, 40), 2)
for sx in (-1, 1):                                   # whiskers
    for k in range(3):
        line(770 + sx * 30, 405 + k * 8, 770 + sx * 88,
             396 + k * 12, (250, 250, 250), 2)
# A faint halo: this cat has never done anything, ever.
for t in range(120):
    import math
    x = int(770 + 52 * math.cos(t / 120 * 2 * math.pi))
    y = int(300 + 13 * math.sin(t / 120 * 2 * math.pi))
    ellipse(x, y, 4, 4, (250, 214, 90))


def png_bytes():
    raw = b"".join(
        b"\x00" + bytes(pixels[y * W * 3:(y + 1) * W * 3])
        for y in range(H)
    )

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as fh:
    fh.write(png_bytes())
print("wrote /output/entry.png")

# Revision: moved the cat clear of the sofa arm so the
# innocent face and the clawed cushions read at thumbnail size.
