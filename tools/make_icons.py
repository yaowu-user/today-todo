"""生成 PWA 图标（无第三方依赖，纯 Python 写 PNG）。

设计：朱红底 + 纸色对勾，扁平无渐变，符合站点「纸墨」视觉。
运行：python tools/make_icons.py
"""
import math
import os
import struct
import zlib

ACCENT = (0xC1, 0x4A, 0x2E)
PAPER = (0xF7, 0xF3, 0xEA)

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "icons")


def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    denom = vx * vx + vy * vy
    t = 0.0 if denom == 0 else (wx * vx + wy * vy) / denom
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    dx, dy = px - (ax + t * vx), py - (ay + t * vy)
    return math.hypot(dx, dy)


def write_png(path, w, h, buf):
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)))
        f.write(chunk(b"IDAT", comp))
        f.write(chunk(b"IEND", b""))


def make_icon(size, scale=1.0):
    """scale 控制对勾占比，maskable 用更小的 scale 留安全区。"""
    buf = bytearray(size * size * 4)
    sw = 0.085 * size * scale          # 笔画粗细
    cx, cy = size / 2.0, size / 2.0
    pts = [(-0.215, -0.005), (-0.055, 0.145), (0.225, -0.160)]
    pts = [(cx + x * size * scale, cy + y * size * scale) for x, y in pts]

    for y in range(size):
        py = y + 0.5
        for x in range(size):
            px = x + 0.5
            d = min(seg_dist(px, py, *pts[0], *pts[1]), seg_dist(px, py, *pts[1], *pts[2]))
            a = 0.5 + (sw / 2.0 - d)
            a = 0.0 if a < 0 else (1.0 if a > 1 else a)
            i = (y * size + x) * 4
            buf[i] = int(ACCENT[0] + (PAPER[0] - ACCENT[0]) * a)
            buf[i + 1] = int(ACCENT[1] + (PAPER[1] - ACCENT[1]) * a)
            buf[i + 2] = int(ACCENT[2] + (PAPER[2] - ACCENT[2]) * a)
            buf[i + 3] = 255
    return buf


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    jobs = [
        ("icon-192.png", 192, 1.0),
        ("icon-512.png", 512, 1.0),
        ("icon-maskable-512.png", 512, 0.74),
        ("apple-touch-icon.png", 180, 1.0),
    ]
    for name, size, scale in jobs:
        write_png(os.path.join(OUT_DIR, name), size, size, make_icon(size, scale))
        print("wrote", name)


if __name__ == "__main__":
    main()
