"""Cutest Cat Photo Contest — an original cat illustration, drawn in code.

A tiny orange kitten sits on a sunny windowsill, gazing up at a butterfly,
one paw lifted, a ball of yarn beside her. Drawn procedurally with Pillow
at 2x supersampling and downscaled for smooth edges.

Writes the image to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
Output: 1024x1024 PNG, well under the 1 MiB gate.
"""

import os

from PIL import Image, ImageDraw, ImageFilter

S = 2            # supersampling factor
W = H = 512 * S  # working canvas, downscaled to 1024x1024

# --- palette: warm, soft, cosy -------------------------------------------
CREAM = (255, 244, 224)
PEACH = (255, 224, 186)
WALL_TOP = (255, 231, 199)
WALL_BOT = (255, 203, 158)
SKY_TOP = (178, 222, 245)
SKY_BOT = (214, 240, 250)
FRAME = (255, 252, 246)
SILL = (196, 141, 84)
SILL_DARK = (168, 116, 64)
FUR = (245, 166, 84)       # ginger orange
FUR_DARK = (226, 138, 54)
FUR_LIGHT = (252, 196, 128)
BELLY = (255, 236, 205)
PINK = (244, 143, 160)
PINK_DARK = (228, 105, 128)
EYE = (94, 58, 32)
YARN = (214, 69, 84)
LEAF = (124, 178, 102)
BUTTERFLY = (255, 178, 44)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        draw.line([(x0, y), (x1, y)], fill=lerp(top, bottom, (y - y0) / max(1, y1 - y0)))


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- warm wall -------------------------------------------------------
    vgrad(d, (0, 0, W, H), WALL_TOP, WALL_BOT)

    # soft sun glow, top right
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    ellipse(gd, int(W * 0.82), int(H * 0.16), 300, 300, fill=(255, 236, 170, 90))
    ellipse(gd, int(W * 0.82), int(H * 0.16), 200, 200, fill=(255, 240, 190, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- window ----------------------------------------------------------
    wx0, wy0, wx1, wy1 = int(W * 0.10), int(H * 0.07), int(W * 0.90), int(H * 0.71)
    d.rounded_rectangle([wx0 - 26, wy0 - 26, wx1 + 26, wy1 + 26], radius=40, fill=FRAME)
    vgrad(d, (wx0, wy0, wx1, wy1), SKY_TOP, SKY_BOT)
    # sun (top-left, out of the butterfly's way)
    ellipse(d, int(W * 0.20), int(H * 0.15), 62, 62, fill=(255, 214, 110))
    ellipse(d, int(W * 0.20), int(H * 0.15), 48, 48, fill=(255, 226, 140))
    # clouds
    for cx, cy, s in [(0.42, 0.20, 1.0), (0.60, 0.13, 0.7), (0.34, 0.32, 0.8)]:
        x, y = int(W * cx), int(H * cy)
        for dx, dy, r in [(-52, 8, 34), (0, -6, 42), (52, 8, 34), (0, 14, 38)]:
            ellipse(d, x + int(dx * s), y + int(dy * s), int(r * s), int(r * s * 0.8),
                    fill=(255, 255, 255, 235))
    # distant hills + trees
    d.pieslice([wx0, int(H * 0.50), int(W * 0.55), int(H * 0.78)], 180, 360, fill=(168, 205, 140))
    d.pieslice([int(W * 0.45), int(H * 0.53), wx1, int(H * 0.80)], 180, 360, fill=(140, 190, 122))
    for tx, ty, ts in [(0.18, 0.56, 1.0), (0.68, 0.59, 0.9), (0.30, 0.60, 0.75)]:
        x, y = int(W * tx), int(H * ty)
        d.polygon([(x, y - 70 * ts), (x - 42 * ts, y + 10 * ts), (x + 42 * ts, y + 10 * ts)],
                  fill=(96, 160, 96))
        d.rectangle([x - 6 * ts, y + 8 * ts, x + 6 * ts, y + 30 * ts], fill=(120, 84, 52))
    # window cross bars
    bw = 26
    d.rectangle([wx0, int((wy0 + wy1) / 2) - bw // 2, wx1, int((wy0 + wy1) / 2) + bw // 2], fill=FRAME)
    d.rectangle([int((wx0 + wx1) / 2) - bw // 2, wy0, int((wx0 + wx1) / 2) + bw // 2, wy1], fill=FRAME)

    # ---- windowsill ------------------------------------------------------
    sy0, sy1 = wy1 + 26, wy1 + 96
    d.rectangle([int(W * 0.04), sy0, int(W * 0.96), sy1], fill=SILL)
    d.rectangle([int(W * 0.04), sy1 - 14, int(W * 0.96), sy1], fill=SILL_DARK)
    # soft shadow under sill
    d.rectangle([int(W * 0.04), sy1, int(W * 0.96), sy1 + 18], fill=(235, 180, 130))

    # ---- ball of yarn, left on the sill ----------------------------------
    yx, yy, yr = int(W * 0.20), sy0 - 52, 58
    ellipse(d, yx, yy, yr, yr, fill=YARN)
    # wrapped strands crossing the ball in several directions
    for a0, a1 in [(200, 320), (20, 140), (110, 230), (290, 40)]:
        d.arc([yx - yr + 4, yy - yr + 4, yx + yr - 4, yy + yr - 4], a0, a1,
              fill=(178, 44, 58), width=7)
    for a0, a1 in [(150, 260), (330, 80)]:
        d.arc([yx - yr + 14, yy - yr + 14, yx + yr - 14, yy + yr - 14], a0, a1,
              fill=(238, 120, 132), width=6)
    # glossy highlight so it reads as a ball of yarn, not a flat disc
    ellipse(d, yx - 26, yy - 30, 20, 13, fill=(244, 150, 158, 220))
    # loose yarn strand curling towards the kitten
    pts = [(yx + 40, yy + 40), (yx + 120, yy + 78), (yx + 220, yy + 60), (yx + 300, yy + 86)]
    d.line(pts, fill=YARN, width=9, joint="curve")

    # ---- potted plant, right on the sill ---------------------------------
    px, py = int(W * 0.885), sy0
    d.polygon([(px - 46, py - 62), (px + 46, py - 62), (px + 34, py), (px - 34, py)],
              fill=(198, 110, 70))
    d.rectangle([px - 52, py - 78, px + 52, py - 58], fill=(216, 128, 84))
    for ang, ln in [(-30, 105), (-10, 130), (10, 130), (28, 105)]:
        import math
        a = math.radians(ang - 90)
        ex, ey = px + int(math.cos(a) * ln), py - 70 + int(math.sin(a) * ln)
        # leaf: a plump ellipse tilted along the stem
        leaf = Image.new("RGBA", (44, 100), (0, 0, 0, 0))
        ld = ImageDraw.Draw(leaf)
        ld.ellipse([6, 4, 38, 96], fill=(140, 192, 118))
        leaf = leaf.rotate(ang, resample=Image.BICUBIC, center=(22, 92))
        img.paste(leaf, (ex - 22, ey - 92), leaf)
        d = ImageDraw.Draw(img, "RGBA")

    # ---- the kitten ------------------------------------------------------
    cx = int(W * 0.52)   # body centre
    by = int(H * 0.78)   # body base (sitting on sill)

    # tail curled along the body's right side, tip peeking out at the base
    d.arc([cx + 60, by - 240, cx + 360, by + 40], 330, 95, fill=FUR, width=58)
    ellipse(d, cx + 300, by - 8, 32, 32, fill=FUR_LIGHT)  # tail tip

    # body: plump sitting blob
    ellipse(d, cx, by - 130, 185, 165, fill=FUR)
    # cream belly patch
    ellipse(d, cx - 8, by - 105, 108, 118, fill=BELLY)

    # back paws / haunches
    ellipse(d, cx - 150, by - 18, 62, 40, fill=FUR)
    ellipse(d, cx + 150, by - 18, 62, 40, fill=FUR)

    # front legs + paws
    d.rounded_rectangle([cx - 108, by - 150, cx - 34, by + 6], radius=34, fill=FUR)
    d.rounded_rectangle([cx + 34, by - 150, cx + 108, by + 6], radius=34, fill=FUR)
    ellipse(d, cx - 71, by - 2, 42, 26, fill=BELLY)
    ellipse(d, cx + 71, by - 2, 42, 26, fill=BELLY)

    # (raised paw is drawn after the head, so it shows in front)

    # ---- head ------------------------------------------------------------
    hx, hy = cx - 6, by - 330
    hr = 158
    # ears
    d.polygon([(hx - 128, hy - 78), (hx - 168, hy - 218), (hx - 28, hy - 128)], fill=FUR)
    d.polygon([(hx + 128, hy - 78), (hx + 168, hy - 218), (hx + 28, hy - 128)], fill=FUR)
    d.polygon([(hx - 118, hy - 96), (hx - 146, hy - 184), (hx - 52, hy - 122)], fill=PINK)
    d.polygon([(hx + 118, hy - 96), (hx + 146, hy - 184), (hx + 52, hy - 122)], fill=PINK)
    # ear stripes
    d.line([(hx - 118, hy - 96), (hx - 146, hy - 184)], fill=FUR_DARK, width=6)
    # head
    ellipse(d, hx, hy, hr, hr * 0.94, fill=FUR)
    # forehead stripes
    for dx in (-58, 0, 58):
        d.rounded_rectangle([hx + dx - 13, hy - 150, hx + dx + 13, hy - 92], radius=12,
                            fill=FUR_DARK)
    # cheek fluff
    ellipse(d, hx - 132, hy + 66, 46, 34, fill=FUR_LIGHT)
    ellipse(d, hx + 132, hy + 66, 46, 34, fill=FUR_LIGHT)

    # ---- face: big round eyes, tiny pink nose ----------------------------
    # eyes, gazing up at the butterfly
    for ex in (hx - 62, hx + 62):
        ellipse(d, ex, hy - 8, 46, 52, fill=(255, 255, 255))
        ellipse(d, ex, hy - 14, 30, 36, fill=EYE)
        ellipse(d, ex - 9, hy - 26, 11, 13, fill=(255, 255, 255))
        ellipse(d, ex + 10, hy + 2, 5, 6, fill=(255, 255, 255))
    # nose
    d.polygon([(hx - 24, hy + 52), (hx + 24, hy + 52), (hx, hy + 78)], fill=PINK_DARK)
    ellipse(d, hx, hy + 56, 20, 10, fill=PINK)
    # mouth: tiny "w" smile
    d.arc([hx - 34, hy + 72, hx, hy + 108], 10, 170, fill=(150, 80, 50), width=7)
    d.arc([hx, hy + 72, hx + 34, hy + 108], 10, 170, fill=(150, 80, 50), width=7)
    # blush
    ellipse(d, hx - 108, hy + 58, 26, 16, fill=(250, 160, 150, 170))
    ellipse(d, hx + 108, hy + 58, 26, 16, fill=(250, 160, 150, 170))
    # whiskers
    for side in (-1, 1):
        for wy, tilt in [(hy + 44, -14), (hy + 62, 0), (hy + 80, 14)]:
            x0 = hx + side * 92
            d.line([(x0, wy), (x0 + side * 128, wy + tilt)], fill=(255, 255, 255, 220), width=5)

    # raised paw reaching for the butterfly, in front of the head
    d.rounded_rectangle([cx + 118, by - 356, cx + 190, by - 196], radius=34, fill=FUR)
    ellipse(d, cx + 154, by - 352, 26, 16, fill=BELLY)  # small paw pad at the tip

    # ---- butterfly, fluttering above the raised paw ----------------------
    bx, byy = int(W * 0.80), int(H * 0.24)
    bs = 1.35  # wing scale
    d.ellipse([bx - 46 * bs, byy - 34 * bs, bx - 4, byy + 30 * bs], fill=BUTTERFLY)
    d.ellipse([bx + 4, byy - 34 * bs, bx + 46 * bs, byy + 30 * bs], fill=BUTTERFLY)
    d.ellipse([bx - 30 * bs, byy + 22 * bs, bx - 4, byy + 52 * bs], fill=(255, 196, 90))
    d.ellipse([bx + 4, byy + 22 * bs, bx + 30 * bs, byy + 52 * bs], fill=(255, 196, 90))
    d.ellipse([bx - 30 * bs, byy - 20 * bs, bx - 12, byy + 2], fill=(255, 255, 255, 200))
    d.ellipse([bx + 12, byy - 20 * bs, bx + 30 * bs, byy + 2], fill=(255, 255, 255, 200))
    d.rounded_rectangle([bx - 5, byy - 26, bx + 5, byy + 40], radius=5, fill=(90, 60, 40))
    d.arc([bx - 4, byy - 52, bx + 22, byy - 22], 300, 60, fill=(90, 60, 40), width=4)
    d.arc([bx - 22, byy - 52, bx + 4, byy - 22], 120, 240, fill=(90, 60, 40), width=4)
    # sparkle trail
    for sx, syy, sr in [(0.70, 0.38, 7), (0.66, 0.44, 5), (0.72, 0.47, 4)]:
        ellipse(d, int(W * sx), int(H * syy), sr, sr, fill=(255, 220, 130, 200))

    # ---- soft warm finish ------------------------------------------------
    img = img.resize((1024, 1024), Image.LANCZOS)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img.save(path, "PNG", optimize=True)
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    main()
