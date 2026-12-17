#!/usr/bin/env python3
"""Lopsided Loaf Trophy: a tiny flour-dusted kitchen robot proudly lifts a
hilariously lopsided sourdough boule overhead like a trophy.

Original illustration drawn entirely in code with Pillow at 2x supersample,
then downscaled to the required 1024x1024 PNG. Deterministic (fixed seed).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = 1024 * S
OUT = (43, 52, 54)         # warm dark outline
TEAL = (64, 164, 168)
TEAL_D = (38, 118, 128)
TEAL_L = (150, 216, 210)
CREAM = (255, 243, 222)
CRUST = (196, 116, 44)
CRUST_D = (146, 76, 28)
CRUST_L = (238, 176, 96)
RED = (214, 84, 70)
ORANGE = (244, 156, 64)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def smooth(pts, closed=True, steps=14):
    """Catmull-Rom spline through pts -> smooth polygon points."""
    p = list(pts)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
        rng = range(len(p))
    else:
        ext = [p[0]] + p + [p[-1]]
        rng = range(len(p) - 1)
    out = []
    for i in rng:
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)))
    if not closed:
        out.append(p[-1])
    return [(sc(x), sc(y)) for x, y in out]


def layer():
    return Image.new("RGBA", (W, W), (0, 0, 0, 0))


def paste_rot(base, lay, angle, center):
    rot = lay.rotate(angle, resample=Image.BICUBIC, center=(sc(center[0]), sc(center[1])))
    base.alpha_composite(rot)


def draw_background(img, d):
    # warm wall gradient (built small, stretched: fast and smooth)
    top, bot = (255, 226, 188), (250, 199, 150)
    grad = Image.new("RGB", (1, 256))
    for y in range(256):
        t = y / 255
        grad.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    img.paste(grad.resize((W, W)), (0, 0))
    d = ImageDraw.Draw(img)
    # subtle wall tiles
    tile = layer(); td = ImageDraw.Draw(tile)
    for x in range(0, 1025, 128):
        td.line([box(x, 0, x, 872)[0], 0, box(x, 0, x, 872)[0], sc(872)], fill=(255, 255, 255, 46), width=sc(3))
    for y in range(64, 873, 128):
        td.line([(0, sc(y)), (W, sc(y))], fill=(255, 255, 255, 40), width=sc(3))
    img.alpha_composite(tile)
    # window, upper left, with morning light
    d.rounded_rectangle(box(56, 84, 252, 392), radius=sc(26), fill=(178, 224, 232), outline=OUT, width=sc(7))
    d.rounded_rectangle(box(74, 102, 234, 374), radius=sc(18), fill=(214, 240, 244))
    d.ellipse(box(150, 122, 222, 194), fill=(255, 214, 110))            # sun
    d.ellipse(box(84, 300, 210, 372), fill=(150, 205, 150))            # hill
    d.ellipse(box(150, 322, 240, 380), fill=(126, 190, 138))
    d.line([sc(154), sc(96), sc(154), sc(380)], fill=OUT, width=sc(6))
    d.line([sc(64), sc(238), sc(244), sc(238)], fill=OUT, width=sc(6))
    rays = layer(); rd = ImageDraw.Draw(rays)
    rd.polygon([(sc(120), sc(392)), (sc(252), sc(392)), (sc(560), sc(880)), (sc(240), sc(880))],
               fill=(255, 232, 170, 52))
    img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(sc(6))))
    # shelf with jars, upper right
    d.rounded_rectangle(box(792, 300, 972, 322), radius=sc(8), fill=(166, 104, 62), outline=OUT, width=sc(5))
    for (x, h, c) in [(812, 84, (240, 200, 120)), (872, 64, (214, 120, 92)), (922, 96, (150, 196, 170))]:
        d.rounded_rectangle(box(x, 300 - h, x + 40, 300), radius=sc(10), fill=c, outline=OUT, width=sc(5))
        d.rounded_rectangle(box(x + 4, 292 - h, x + 36, 308 - h), radius=sc(6), fill=(120, 74, 44), outline=OUT, width=sc(4))
    # hanging pan, right wall
    d.line([sc(900), sc(392), sc(900), sc(446)], fill=OUT, width=sc(6))
    d.ellipse(box(846, 446, 954, 554), fill=(96, 110, 118), outline=OUT, width=sc(6))
    d.ellipse(box(866, 466, 934, 534), fill=(128, 142, 150))
    # wooden floor
    d.rectangle(box(0, 872, 1024, 1024), fill=(196, 138, 88))
    for i, y in enumerate(range(872, 1024, 38)):
        d.line([(0, sc(y)), (W, sc(y))], fill=(160, 104, 60), width=sc(4))
        for x in range((i * 173) % 340, 1024, 340):
            d.line([sc(x), sc(y), sc(x), sc(min(y + 38, 1024))], fill=(160, 104, 60), width=sc(4))
    d.line([(0, sc(872)), (W, sc(872))], fill=OUT, width=sc(6))
    # woven rug under the stool
    d.ellipse(box(252, 928, 772, 1010), fill=(214, 110, 92), outline=OUT, width=sc(5))
    d.ellipse(box(292, 942, 732, 998), outline=(255, 226, 188), width=sc(6))


def draw_props(img, d):
    # flour sack, lower left, spilling
    sack = smooth([(112, 972), (96, 880), (118, 806), (168, 782), (222, 800), (240, 884), (232, 972)])
    d.polygon(sack, fill=(240, 222, 192), outline=OUT, width=sc(6))
    d.polygon(smooth([(118, 824), (168, 800), (224, 820), (210, 856), (140, 858)]),
              fill=(255, 252, 244), outline=OUT, width=sc(5))          # flour mound in sack
    d.rounded_rectangle(box(138, 884, 206, 936), radius=sc(10), outline=RED, width=sc(6))
    d.ellipse(box(158, 896, 186, 924), fill=CRUST_L, outline=OUT, width=sc(4))  # wheat badge dot
    d.ellipse(box(196, 952, 356, 992), fill=(255, 252, 244))          # spill
    d.ellipse(box(240, 938, 330, 972), fill=(255, 252, 244))
    # rolling pin, lower right
    pin = layer(); pd = ImageDraw.Draw(pin)
    pd.rounded_rectangle(box(726, 934, 930, 976), radius=sc(20), fill=(232, 190, 138), outline=OUT, width=sc(6))
    pd.rounded_rectangle(box(688, 946, 732, 964), radius=sc(8), fill=(166, 104, 62), outline=OUT, width=sc(5))
    pd.rounded_rectangle(box(924, 946, 968, 964), radius=sc(8), fill=(166, 104, 62), outline=OUT, width=sc(5))
    pd.ellipse(box(760, 940, 880, 968), fill=(255, 252, 244, 200))
    paste_rot(img, pin, 7, (828, 955))
    # tipped mixing bowl, right of stool
    d.pieslice(box(742, 764, 884, 918), start=0, end=180, fill=RED, outline=OUT, width=sc(6))
    d.ellipse(box(742, 812, 884, 852), fill=(255, 240, 228), outline=OUT, width=sc(6))
    d.ellipse(box(766, 820, 860, 846), fill=(248, 226, 196))          # leftover dough
    d.ellipse(box(828, 884, 916, 912), fill=(255, 252, 244))          # flour splash


def draw_stool(d):
    d.ellipse(box(372, 962, 652, 992), fill=(120, 70, 40, 90))        # contact shadow
    for x in (408, 588):
        d.polygon([(sc(x), sc(916)), (sc(x + 28), sc(916)), (sc(x + 40), sc(984)), (sc(x - 12), sc(984))],
                  fill=(150, 94, 54), outline=OUT, width=sc(5))
    d.line([sc(420), sc(956), sc(604), sc(956)], fill=(150, 94, 54), width=sc(14))
    d.rounded_rectangle(box(356, 888, 668, 922), radius=sc(14), fill=(186, 122, 70), outline=OUT, width=sc(6))
    d.rounded_rectangle(box(356, 888, 668, 904), radius=sc(10), fill=(214, 152, 94))


def draw_arm(d, shoulder, elbow, hand):
    d.line([sc(shoulder[0]), sc(shoulder[1]), sc(elbow[0]), sc(elbow[1]),
            sc(hand[0]), sc(hand[1])], fill=TEAL_D, width=sc(46), joint="curve")
    d.line([sc(shoulder[0]), sc(shoulder[1]), sc(elbow[0]), sc(elbow[1]),
            sc(hand[0]), sc(hand[1])], fill=TEAL, width=sc(34), joint="curve")
    d.ellipse(box(shoulder[0] - 27, shoulder[1] - 27, shoulder[0] + 27, shoulder[1] + 27), fill=ORANGE, outline=OUT, width=sc(5))
    d.ellipse(box(shoulder[0] - 9, shoulder[1] - 9, shoulder[0] + 9, shoulder[1] + 9), fill=OUT)
    d.ellipse(box(elbow[0] - 20, elbow[1] - 20, elbow[0] + 20, elbow[1] + 20), fill=TEAL_D, outline=OUT, width=sc(5))


def draw_hand(d, cx, cy, flip):
    # mitten hand cupping the loaf from below, three finger bumps on top
    for dx in (-30, 0, 30):
        d.ellipse(box(cx + dx - 19, cy - 44, cx + dx + 19, cy - 6), fill=TEAL_L, outline=OUT, width=sc(5))
    d.ellipse(box(cx - 46, cy - 30, cx + 46, cy + 38), fill=TEAL_L, outline=OUT, width=sc(6))
    d.ellipse(box(cx + flip * 30 - 16, cy - 6, cx + flip * 30 + 16, cy + 26),
              fill=TEAL_L, outline=OUT, width=sc(5))                  # thumb


def draw_loaf(img):
    """The hilariously lopsided sourdough boule, on its own layer, tilted."""
    lay = layer(); d = ImageDraw.Draw(lay)
    # silhouette: huge swollen left dome, sagging pinched right side
    pts = [(268, 322), (232, 250), (258, 160), (344, 88), (466, 62), (574, 88),
           (664, 138), (736, 202), (786, 272), (764, 336), (700, 372), (612, 352),
           (520, 376), (414, 360), (322, 350)]
    body = smooth(pts)
    d.polygon(body, fill=CRUST, outline=OUT, width=sc(8))
    # shading clipped to the loaf
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(body, fill=255)
    shade = layer(); sd = ImageDraw.Draw(shade)
    sd.ellipse(box(230, 40, 620, 300), fill=(255, 214, 150, 95))      # top-left light
    sd.ellipse(box(600, 240, 850, 440), fill=(110, 54, 18, 72))       # lower-right shade
    sd.ellipse(box(300, 310, 760, 410), fill=(110, 54, 18, 52))
    lay.alpha_composite(Image.composite(shade, layer(), mask))
    d = ImageDraw.Draw(lay)
    d.polygon(body, outline=OUT, width=sc(8))
    # flour dusting on top
    dust = layer(); dd = ImageDraw.Draw(dust)
    rng = random.Random(11)
    for _ in range(60):
        x = rng.uniform(300, 720); y = rng.uniform(84, 210) - abs(x - 470) * 0.16
        r = rng.uniform(6, 19)
        dd.ellipse(box(x - r, y - r * 0.45, x + r, y + r * 0.45), fill=(255, 252, 244, 105))
    lay.alpha_composite(Image.composite(dust, layer(), mask))
    d = ImageDraw.Draw(lay)
    # scoring slashes: three tapered cream lens-cuts following the dome
    for (x0, y0, x1, y1) in [(348, 206, 462, 138), (478, 228, 594, 160), (600, 256, 702, 202)]:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        lens = smooth([(x0, y0), (mx - 14, my - 24), (x1, y1), (mx + 16, my + 14)])
        d.polygon([(x, y + sc(7)) for x, y in lens], fill=CRUST_D)    # cut shadow
        d.polygon(lens, fill=(252, 232, 198), outline=CRUST_D, width=sc(4))
        ear = smooth([(x0 + 16, y0 - 16), (mx, my - 40), (x1 - 14, y1 - 16)], closed=False)
        d.line(ear, fill=CRUST_L, width=sc(10))                       # raised ear flap
    # a crack splitting the sagging side, one brave crumb escaping below it
    crack = smooth([(688, 300), (722, 322), (706, 344), (738, 362)], closed=False)
    d.line(crack, fill=CRUST_D, width=sc(7))
    d.polygon(smooth([(790, 384), (822, 396), (814, 424), (788, 416)]),
              fill=CRUST, outline=OUT, width=sc(5))
    d.ellipse(box(802, 442, 822, 460), fill=CRUST, outline=OUT, width=sc(4))
    paste_rot(img, lay, -7, (512, 230))


def draw_robot(img, d):
    # legs + tiptoe feet on the stool
    for (x, tilt) in [(452, -6), (548, 6)]:
        d.rounded_rectangle(box(x, 826, x + 34, 884), radius=sc(14), fill=TEAL_D, outline=OUT, width=sc(5))
        foot = layer(); fd = ImageDraw.Draw(foot)
        fd.rounded_rectangle(box(x - 18, 880, x + 62, 910), radius=sc(14), fill=RED, outline=OUT, width=sc(6))
        fd.rounded_rectangle(box(x - 18, 880, x + 62, 894), radius=sc(8), fill=(255, 252, 244))  # floury toe
        paste_rot(img, foot, tilt, (x + 20, 888))
    d = ImageDraw.Draw(img)
    # body: squat rounded trapezoid
    body = smooth([(408, 676), (616, 676), (648, 770), (632, 852), (392, 852), (376, 770)])
    d.polygon(body, fill=TEAL, outline=OUT, width=sc(7))
    # apron
    apron = smooth([(446, 692), (578, 692), (604, 846), (420, 846)])
    d.polygon(apron, fill=CREAM, outline=OUT, width=sc(6))
    for x in (468, 512, 556):                                          # apron stripes
        d.line([sc(x), sc(706), sc(x + (x - 512) // 6), sc(838)], fill=(244, 196, 170), width=sc(10))
    d.rounded_rectangle(box(472, 772, 552, 828), radius=sc(12), outline=RED, width=sc(6))  # pocket
    d.ellipse(box(496, 786, 528, 816), fill=CRUST_L, outline=OUT, width=sc(4))            # pocket loaf badge
    d.line([sc(446), sc(692), sc(512), sc(660), sc(578), sc(692)], fill=RED, width=sc(12))  # neck strap
    # flour smears on apron + body
    for (x, y, r) in [(452, 742, 30), (578, 806, 24), (512, 716, 18), (404, 800, 20), (624, 726, 16)]:
        d.ellipse(box(x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(255, 252, 244, 210))
    # chest light peeking above apron strap
    d.ellipse(box(492, 648, 532, 688), fill=(255, 214, 110), outline=OUT, width=sc(5))
    d.ellipse(box(502, 656, 518, 672), fill=(255, 246, 214))

    # arms raised like a trophy lift (behind head, hands end under loaf)
    draw_arm(d, (404, 706), (266, 598), (318, 378))
    draw_arm(d, (620, 706), (758, 598), (706, 378))

    # neck + head
    d.rounded_rectangle(box(478, 640, 546, 692), radius=sc(12), fill=TEAL_D, outline=OUT, width=sc(5))
    for (x, c) in [(330, ORANGE), (694, ORANGE)]:                      # ear dials
        d.ellipse(box(x - 30, 540, x + 30, 600), fill=c, outline=OUT, width=sc(6))
        d.ellipse(box(x - 12, 558, x + 12, 582), fill=OUT)
    d.rounded_rectangle(box(346, 452, 678, 676), radius=sc(96), fill=TEAL_L, outline=OUT, width=sc(8))
    d.rounded_rectangle(box(346, 452, 678, 540), radius=sc(80), fill=(196, 238, 230))  # crown light
    d.rounded_rectangle(box(372, 486, 652, 652), radius=sc(72), fill=CREAM, outline=OUT, width=sc(6))  # face
    # flour patches on the crown + cheek (dusted head to toe)
    d.ellipse(box(366, 458, 478, 506), fill=(255, 252, 244, 225))
    d.ellipse(box(560, 462, 656, 512), fill=(255, 252, 244, 225))
    d.ellipse(box(592, 600, 648, 634), fill=(255, 252, 244, 200))
    # proud raised brows
    for (x0, x1) in [(408, 478), (546, 616)]:
        d.arc(box(x0, 500, x1, 556), start=200, end=340, fill=OUT, width=sc(10))
    # big eyes gazing up at the loaf
    for cx in (443, 581):
        d.ellipse(box(cx - 40, 522, cx + 40, 606), fill=(255, 255, 255), outline=OUT, width=sc(6))
        d.ellipse(box(cx - 21, 524, cx + 21, 578), fill=(52, 44, 40))
        d.ellipse(box(cx - 13, 530, cx + 5, 550), fill=(255, 255, 255))
        d.ellipse(box(cx + 6, 556, cx + 16, 568), fill=(255, 255, 255))
    # blush
    for cx in (404, 620):
        d.ellipse(box(cx - 30, 592, cx + 30, 624), fill=(250, 160, 148, 190))
    # wide open proud grin
    d.pieslice(box(462, 578, 562, 656), start=15, end=165, fill=(122, 52, 44), outline=OUT, width=sc(6))
    d.pieslice(box(484, 612, 540, 652), start=0, end=180, fill=(240, 128, 128))
    # tiny chef hat, tilted the opposite way to the loaf (right side)
    hat = layer(); hd = ImageDraw.Draw(hat)
    for (x, y, r) in [(596, 428, 46), (648, 414, 52), (694, 434, 42), (644, 452, 54)]:
        hd.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 246), outline=OUT, width=sc(6))
    hd.rounded_rectangle(box(584, 448, 712, 500), radius=sc(16), fill=(255, 252, 246), outline=OUT, width=sc(6))
    hd.ellipse(box(612, 404, 676, 442), fill=(255, 255, 255))
    paste_rot(img, hat, -14, (648, 452))


def draw_flour_air(img):
    lay = layer(); d = ImageDraw.Draw(lay)
    rng = random.Random(27)
    # puffs bursting around the hands and feet
    for (cx, cy) in [(318, 378), (706, 378), (452, 884), (572, 884), (512, 120)]:
        for _ in range(9):
            x = cx + rng.uniform(-74, 74); y = cy + rng.uniform(-44, 44)
            r = rng.uniform(12, 34)
            d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(255, 252, 244, 105))
    # drifting specks + sparkles of pride
    for _ in range(130):
        x = rng.uniform(120, 904); y = rng.uniform(60, 860)
        r = rng.uniform(2.5, 6.5)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 252, 244, rng.randint(90, 210)))
    for (x, y, r) in [(206, 470, 26), (820, 640, 22), (262, 168, 20), (788, 150, 24)]:
        d.polygon([(sc(x), sc(y - r)), (sc(x + r * 0.28), sc(y - r * 0.28)), (sc(x + r), sc(y)),
                   (sc(x + r * 0.28), sc(y + r * 0.28)), (sc(x), sc(y + r)),
                   (sc(x - r * 0.28), sc(y + r * 0.28)), (sc(x - r), sc(y)),
                   (sc(x - r * 0.28), sc(y - r * 0.28))], fill=(255, 214, 110, 235))
    img.alpha_composite(lay)


def render():
    img = Image.new("RGBA", (W, W), (255, 226, 188, 255))
    d = ImageDraw.Draw(img)
    draw_background(img, d)
    d = ImageDraw.Draw(img)
    draw_props(img, d)
    d = ImageDraw.Draw(img)
    draw_stool(d)
    draw_robot(img, d)
    d = ImageDraw.Draw(img)
    draw_loaf(img)                       # loaf above arms, hands cup it next
    d = ImageDraw.Draw(img)
    draw_hand(d, 318, 378, -1)
    draw_hand(d, 706, 378, 1)
    draw_flour_air(img)
    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    img = render()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"))
    try:                                 # mirror beside the repo for humans
        here = os.path.dirname(os.path.abspath(__file__))
        mirror = os.path.join(here, "output")
        os.makedirs(mirror, exist_ok=True)
        img.save(os.path.join(mirror, "entry.png"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
