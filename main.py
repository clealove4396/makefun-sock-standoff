#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Draws a 1024x1024 wordless PNG: a round robot vacuum in a cowboy hat,
side-brush bristles hovering like a gunslinger's hand, locked in a
high-noon western duel on a living-room rug with one lone striped sock
that refuses to move. A dust-bunny tumbleweed rolls between them.
Pure Python standard library: a tiny supersampling software rasterizer
(ellipses, polygons, thick lines) encoded as PNG with zlib + struct.
No PIL, no network, no external assets, no text in the picture.
"""
import math, os, struct, zlib

SS = 2                      # supersampling factor for anti-aliasing
W = H = 1024 * SS
buf = bytearray(W * H * 3)

def S(v): return v * SS     # design coords are 1024-based

def span(y, x0, x1, color):
    if y < 0 or y >= H: return
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if x1 < x0: return
    i = (y * W + x0) * 3
    if len(color) == 3:
        row = bytes(color) * (x1 - x0 + 1)
        buf[i:i + len(row)] = row
    else:
        a = color[3]; inv = 255 - a
        for x in range(x0, x1 + 1):
            j = (y * W + x) * 3
            buf[j]   = (color[0] * a + buf[j]   * inv) // 255
            buf[j+1] = (color[1] * a + buf[j+1] * inv) // 255
            buf[j+2] = (color[2] * a + buf[j+2] * inv) // 255

def rect(x0, y0, x1, y1, color):
    # design coords are inclusive pixels; cover the full supersampled block
    for y in range(int(S(y0)), int(S(y1 + 1))):
        span(y, S(x0), S(x1 + 1) - 1, color)

def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    for y in range(max(0, int(cy - ry)), min(H - 1, int(cy + ry)) + 1):
        t = (y - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)

def ring(cx, cy, rx, ry, wdt, color):
    """Ellipse outline of given thickness (design units)."""
    steps = 220
    prev = None
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], wdt, color)
        prev = p

def poly(points, color):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)

def line(x0, y0, x1, y1, wdt, color):
    """Thick line with round caps."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * wdt / 2, dx / L * wdt / 2
    poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
    ellipse(x0, y0, wdt / 2, wdt / 2, color)
    ellipse(x1, y1, wdt / 2, wdt / 2, color)

def outline(points, wdt, color, close=True):
    pts = list(points) + ([points[0]] if close else [])
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], wdt, color)

def bez(p0, p1, p2, p3, wdt, color, steps=40):
    prev = p0
    for i in range(1, steps + 1):
        t = i / steps; u = 1 - t
        p = (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
             u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])
        line(prev[0], prev[1], p[0], p[1], wdt, color)
        prev = p

def bez_pts(p0, p1, p2, p3, steps=24):
    out = []
    for i in range(steps + 1):
        t = i / steps; u = 1 - t
        out.append((u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
                    u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]))
    return out

# ---------------------------------------------------------------- palette
INK    = (43, 32, 38)
WALL_T = (250, 214, 160); WALL_B = (238, 176, 116)
FLOOR  = (166, 106, 62);  FLOOR_D = (140, 86, 48)
RUG    = (178, 52, 48);   RUG_D = (146, 38, 40); RUG_C = (240, 196, 120)
TEAL   = (28, 110, 118);  TEAL_D = (18, 76, 86); TEAL_L = (86, 176, 180)
CREAM  = (252, 246, 230)
SOCK_R = (206, 48, 52);   SOCK_W = (250, 244, 232); SOCK_B = (52, 84, 140)
HAT    = (146, 96, 52);   HAT_D = (112, 70, 38)
DUST   = (232, 208, 170)
SHADOW = (90, 40, 30, 110)

def vgrad(y0, y1, top, bot):
    for yy in range(y0, y1 + 1):
        t = (yy - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, yy, 1023, yy, c)

# ---------------------------------------------------------------- room
vgrad(0, 560, WALL_T, WALL_B)
# sun disc high in a round window, high noon
ellipse(512, 150, 118, 118, (255, 236, 170))
ring(512, 150, 118, 118, 14, (150, 92, 52))
line(512, 34, 512, 266, 10, (150, 92, 52))
line(396, 150, 628, 150, 10, (150, 92, 52))
ellipse(512, 150, 52, 52, (255, 214, 92))
# light shaft onto the rug
poly([(445, 240), (590, 240), (720, 830), (340, 830)], (255, 240, 190, 38))
# sofa silhouette along the back wall
rect(40, 400, 360, 560, (104, 74, 96))
rect(664, 400, 984, 560, (104, 74, 96))
rect(40, 380, 360, 440, (122, 88, 112))
rect(664, 380, 984, 440, (122, 88, 112))
for x in (120, 230, 750, 870):
    line(x, 445, x, 545, 6, (88, 60, 82))
for x in (40, 316, 664, 940):      # sofa armrests
    rect(x, 420, x + 44, 560, (92, 64, 86))
    ellipse(x + 22, 424, 24, 16, (134, 98, 124))
# cactus in a pot, left — the desert moved indoors
poly([(58, 560), (150, 560), (138, 640), (70, 640)], (176, 88, 54))
rect(52, 545, 156, 568, (196, 104, 64))
line(104, 545, 104, 420, 44, (62, 140, 84))
line(104, 480, 62, 480, 30, (62, 140, 84)); line(62, 480, 62, 425, 30, (62, 140, 84))
line(104, 500, 148, 500, 30, (62, 140, 84)); line(148, 500, 148, 448, 30, (62, 140, 84))
for (x, y) in [(96, 450), (112, 500), (62, 440), (148, 465)]:
    ellipse(x, y, 4, 4, CREAM)
# floor
rect(0, 560, 1023, 1023, FLOOR)
for i, y in enumerate(range(600, 1024, 58)):
    line(0, y, 1023, y, 5, FLOOR_D)
for x in range(60, 1024, 170):
    line(x, 560, x - 90, 1023, 4, (150, 94, 54))
rect(0, 548, 1023, 566, (120, 76, 44))
# the rug: a duelling ground
poly([(150, 610), (874, 610), (985, 985), (39, 985)], RUG_D)
poly([(172, 628), (852, 628), (952, 962), (72, 962)], RUG)
poly([(225, 665), (799, 665), (880, 925), (144, 925)], RUG_C)
poly([(248, 682), (776, 682), (848, 908), (176, 908)], RUG)
for x in range(300, 760, 92):   # rug diamonds
    poly([(x, 716), (x + 26, 742), (x, 768), (x - 26, 742)], (240, 196, 120, 160))
# long dramatic shadows stretching toward each other
poly([(120, 845), (430, 845), (560, 905), (180, 915)], SHADOW)
poly([(700, 845), (905, 845), (880, 915), (620, 905)], SHADOW)

# ---------------------------------------------------------------- vacuum (left)
VX, VY = 295, 740           # centre of the disc
# dust puffs kicked up behind it
for (x, y, r) in [(105, 815, 34), (140, 780, 26), (88, 770, 20), (160, 825, 22)]:
    ellipse(x, y, r, r * 0.72, DUST)
    ring(x, y, r, r * 0.72, 4, (206, 176, 132))
# body: squat round disc, seen at an angle
ellipse(VX, VY + 46, 196, 92, TEAL_D)                 # skirt
ellipse(VX, VY + 30, 196, 92, TEAL)                   # side wall
ellipse(VX, VY, 196, 96, TEAL_L)                      # top deck rim
ellipse(VX, VY - 4, 172, 82, CREAM)                   # top deck
ellipse(VX - 40, VY - 14, 96, 44, (255, 252, 242))    # sheen
ring(VX, VY, 196, 96, 7, INK)
# front bumper + sensor eyes glaring right, at the sock
bez((VX + 120, VY + 66), (VX + 196, VY + 40), (VX + 196, VY - 6), (VX + 128, VY - 34), 16, INK)
ellipse(VX + 138, VY + 2, 17, 21, (255, 255, 255))
ellipse(VX + 146, VY + 4, 8, 11, INK)
ellipse(VX + 102, VY - 16, 14, 17, (255, 255, 255))
ellipse(VX + 109, VY - 14, 7, 9, INK)
line(VX + 88, VY - 42, VX + 122, VY - 30, 9, INK)     # angry brows
line(VX + 128, VY - 34, VX + 160, VY - 22, 9, INK)
# deck details: power button, dustbin seam, cliff sensors
ellipse(VX + 30, VY - 38, 20, 12, TEAL)
ring(VX + 30, VY - 38, 20, 12, 4, INK)
ellipse(VX + 30, VY - 38, 6, 4, (255, 120, 90))
bez((VX - 150, VY + 28), (VX - 60, VY + 58), (VX + 60, VY + 58), (VX + 140, VY + 22), 5, (210, 200, 180))
for sx in (-120, -40, 60):
    ellipse(VX + sx, VY + 62, 12, 7, TEAL_D)
# lidar turret
ellipse(VX - 62, VY - 52, 52, 30, TEAL_D)
ellipse(VX - 62, VY - 66, 52, 28, TEAL)
ellipse(VX - 62, VY - 70, 30, 15, (255, 120, 90))
ring(VX - 62, VY - 66, 52, 28, 5, INK)
# cowboy hat tipped low over the turret
ellipse(VX - 58, VY - 80, 122, 30, HAT_D)
ellipse(VX - 58, VY - 86, 122, 30, HAT)
poly([(VX - 122, VY - 86), (VX - 100, VY - 162), (VX - 58, VY - 142),
      (VX - 16, VY - 162), (VX + 6, VY - 86)], HAT)
rect(VX - 116, VY - 102, VX, VY - 86, (90, 52, 34))
outline([(VX - 122, VY - 86), (VX - 100, VY - 162), (VX - 58, VY - 142),
         (VX - 16, VY - 162), (VX + 6, VY - 86)], 5, INK, close=False)
ring(VX - 58, VY - 86, 122, 30, 5, INK)
# the side brush: three bristle arms hovering like a gunslinger's hand
BX, BY = VX + 185, VY + 58
for ang in (-38, 0, 38):
    a = math.radians(ang)
    ex, ey = BX + 74 * math.cos(a), BY + 40 * math.sin(a)
    line(BX, BY, ex, ey, 13, (240, 170, 60))
    for k in range(-2, 3):                              # bristle fingers
        fa = a + k * 0.16
        line(ex, ey, ex + 30 * math.cos(fa), ey + 20 * math.sin(fa), 6, (240, 170, 60))
ellipse(BX, BY, 17, 17, INK)
ellipse(BX, BY, 10, 10, (240, 170, 60))
# motion arcs: it is itching to spin
for r in (52, 78):
    pts = [(BX + r * math.cos(math.radians(t)), BY + r * 0.62 * math.sin(math.radians(t)))
           for t in range(-70, 75, 8)]
    outline(pts, 6, (255, 255, 255, 170), close=False)

# ---------------------------------------------------------------- the sock (right)
# One lone sock standing its ground: cuff up, toe planted pointing left.
sock = []
sock += bez_pts((742, 512), (736, 610), (740, 700), (752, 768))          # back of leg
sock += bez_pts((752, 768), (700, 800), (648, 812), (622, 838))          # heel into foot
sock += bez_pts((622, 838), (612, 862), (640, 882), (692, 884))          # toe cap
sock += bez_pts((692, 884), (770, 886), (838, 880), (852, 852))          # sole
sock += bez_pts((852, 852), (858, 790), (846, 700), (838, 512))          # front of leg
poly(sock, SOCK_W)
outline(sock, 8, INK)
# stripes clipped by eye to the leg
for i, (y, c) in enumerate([(556, SOCK_B), (588, SOCK_R)]):
    poly([(744 + i, y), (842 - i, y), (844 - i, y + 22), (746 + i, y + 22)], c)
# cuff
poly([(738, 492), (842, 492), (844, 548), (740, 548)], SOCK_R)
outline([(738, 492), (842, 492), (844, 548), (740, 548)], 7, INK)
for x in range(756, 836, 16):
    line(x, 500, x, 540, 5, (170, 36, 40))
# heel + toe patches, hugging the sock's own curves
poly(bez_pts((752, 768), (716, 792), (692, 806), (676, 822)) +
     bez_pts((676, 822), (716, 830), (748, 824), (762, 806)) +
     bez_pts((762, 806), (760, 790), (756, 778), (752, 768)), SOCK_R)
poly(bez_pts((648, 812), (622, 838), (612, 862), (640, 882)) +
     bez_pts((640, 882), (664, 886), (690, 886), (706, 884)) +
     bez_pts((706, 884), (688, 852), (668, 828), (648, 812)), SOCK_B)
outline(sock, 8, INK)
# a stitched patch: this sock has survived things
poly([(792, 752), (834, 744), (838, 788), (796, 796)], (240, 196, 120))
outline([(792, 752), (834, 744), (838, 788), (796, 796)], 4, INK)
for t in range(0, 5):
    line(796 + t * 10, 750 - t * 2, 800 + t * 10, 762 - t * 2, 3, INK)
# stubborn face on the white leg, glaring left
ellipse(772, 664, 16, 20, (255, 255, 255)); ellipse(763, 666, 8, 11, INK)
ellipse(808, 660, 14, 18, (255, 255, 255)); ellipse(800, 662, 7, 10, INK)
ring(772, 664, 16, 20, 4, INK); ring(808, 660, 14, 18, 4, INK)
line(754, 632, 788, 646, 10, INK)                      # brows angled down-in
line(824, 628, 794, 644, 10, INK)
bez((764, 716), (784, 706), (802, 706), (820, 718), 8, INK)   # grim flat mouth
# tiny arms akimbo — hands on hips, not moving
bez((742, 660), (694, 690), (688, 736), (730, 756), 15, SOCK_W)
bez((742, 660), (694, 690), (688, 736), (730, 756), 5, INK)
bez((840, 660), (886, 692), (890, 738), (850, 756), 15, SOCK_W)
bez((840, 660), (886, 692), (890, 738), (850, 756), 5, INK)
# sweat drop of pure nerve
poly([(862, 540), (878, 578), (846, 578)], (120, 200, 240))
ellipse(862, 576, 16, 14, (120, 200, 240))
# dust at its planted toe
for (x, y, r) in [(612, 876, 20), (880, 866, 24), (906, 838, 16)]:
    ellipse(x, y, r, r * 0.7, DUST)

# ---------------------------------------------------------------- tumbleweed dust bunny
TX, TY = 528, 884
ellipse(TX, TY + 34, 74, 16, SHADOW)
for ang in range(0, 360, 24):
    a = math.radians(ang)
    r1 = 30 + (ang % 72)
    line(TX, TY, TX + r1 * math.cos(a), TY + r1 * 0.8 * math.sin(a), 7, (196, 168, 128))
ring(TX, TY, 46, 36, 7, (176, 146, 106))
ring(TX, TY, 29, 22, 6, (206, 180, 140))
ellipse(TX - 12, TY - 6, 6, 8, INK); ellipse(TX + 14, TY - 6, 6, 8, INK)
# wind streaks
for (x, y, ln) in [(420, 800, 70), (452, 916, 90), (540, 782, 56)]:
    line(x, y, x + ln, y, 6, (255, 255, 255, 150))

# ---------------------------------------------------------------- encode
def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            j = (y * 1024 + x) * 3
            n = SS * SS
            out[j], out[j + 1], out[j + 2] = r // n, g // n, b // n
    return bytes(out)

def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * 3072:(y + 1) * 3072] for y in range(1024))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

def main():
    rgb = downsample()
    for d in ("/output", "output"):
        try:
            os.makedirs(d, exist_ok=True)
            n = write_png(os.path.join(d, "entry.png"), rgb)
            print(f"wrote {d}/entry.png ({n} bytes, 1024x1024)")
            return
        except OSError:
            continue
    raise SystemExit("no writable output directory")

if __name__ == "__main__":
    main()
