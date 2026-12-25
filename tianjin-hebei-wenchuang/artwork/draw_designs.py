#!/usr/bin/env python3
"""Draw Tianjin Hebei cultural-creative flat artwork."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
FONT_KAI = "/tmp/fonts/MaShanZheng-Regular.ttf"
FONT_WEN = "/tmp/fonts/LXGWWenKai-Regular.ttf"
FONT_SONG = "/tmp/fonts/NotoSerifSC-Bold.otf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def paper(size: tuple[int, int], base: tuple[int, int, int], grain: int = 10) -> Image.Image:
    img = Image.new("RGB", size, base)
    noise = Image.effect_noise(size, grain).convert("L")
    overlay = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(img, overlay, 0.06)


def draw_centered(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str, fnt, fill) -> None:
    draw.text(xy, text, font=fnt, fill=fill, anchor="mm")


def tianjin_eye(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    *,
    ink: tuple[int, int, int],
    cabin: tuple[int, int, int],
    river: tuple[int, int, int],
    line: int,
    cabins: int = 24,
    night: bool = False,
) -> None:
    # Wheel rims
    draw.ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius],
        outline=ink,
        width=line,
    )
    inner = radius * 0.90
    draw.ellipse(
        [cx - inner, cy - inner, cx + inner, cy + inner],
        outline=ink,
        width=max(2, line // 2),
    )

    # Spokes
    hub_r = radius * 0.07
    for i in range(16):
        ang = math.radians(i * 360 / 16 - 90)
        x2 = cx + math.cos(ang) * inner
        y2 = cy + math.sin(ang) * inner
        draw.line([(cx, cy), (x2, y2)], fill=ink, width=max(2, line // 3))

    # Hub
    draw.ellipse(
        [cx - hub_r, cy - hub_r, cx + hub_r, cy + hub_r],
        fill=ink if not night else cabin,
        outline=ink,
        width=2,
    )

    # Cabins around the rim
    cabin_r = radius * 0.045
    for i in range(cabins):
        ang = math.radians(i * 360 / cabins - 90)
        px = cx + math.cos(ang) * radius
        py = cy + math.sin(ang) * radius
        draw.ellipse(
            [px - cabin_r, py - cabin_r * 1.15, px + cabin_r, py + cabin_r * 1.15],
            fill=cabin,
            outline=ink,
            width=max(1, line // 4),
        )

    # Inverted-Y support, matching Tianjin Eye: a short stem from the hub,
    # then two legs that flare out and land on the bridge deck.
    bridge_y = cy + radius * 0.78
    left_foot = (cx - radius * 0.70, bridge_y)
    right_foot = (cx + radius * 0.70, bridge_y)
    apex = (cx, cy + radius * 0.28)
    leg_w = max(line + 4, int(radius * 0.048))
    draw.line([apex, left_foot], fill=ink, width=leg_w)
    draw.line([apex, right_foot], fill=ink, width=leg_w)
    draw.line([(cx, cy + hub_r * 0.2), apex], fill=ink, width=leg_w)
    # Soften the joints so the Y reads as one continuous frame.
    joint = leg_w * 0.55
    for pt in (apex, left_foot, right_foot, (cx, cy)):
        draw.ellipse([pt[0] - joint, pt[1] - joint, pt[0] + joint, pt[1] + joint], fill=ink)

    # Yongle Bridge deck
    deck_h = radius * 0.07
    left = cx - radius * 1.18
    right = cx + radius * 1.18
    draw.rounded_rectangle(
        [left, bridge_y - deck_h / 2, right, bridge_y + deck_h / 2],
        radius=deck_h / 2,
        fill=ink,
    )
    # Bridge piers
    pier_w = radius * 0.06
    for px in (cx - radius * 0.95, cx + radius * 0.95):
        draw.rectangle(
            [px - pier_w / 2, bridge_y, px + pier_w / 2, bridge_y + radius * 0.22],
            fill=ink,
        )

    # Hai River
    river_y = bridge_y + radius * 0.28
    draw.arc(
        [left - 20, river_y - 18, right + 20, river_y + 28],
        start=200,
        end=340,
        fill=river,
        width=max(3, line // 2),
    )
    draw.arc(
        [left + 40, river_y + 8, right - 40, river_y + 46],
        start=200,
        end=340,
        fill=river,
        width=max(2, line // 3),
    )


def make_poster_day() -> Image.Image:
    w, h = 1800, 2400
    img = paper((w, h), (244, 236, 220), 12)
    draw = ImageDraw.Draw(img)

    ink = (36, 42, 52)
    cabin = (176, 48, 42)
    river = (46, 92, 122)
    gold = (168, 124, 62)

    # Frame
    m = 70
    draw.rectangle([m, m, w - m, h - m], outline=ink, width=4)
    draw.rectangle([m + 16, m + 16, w - m - 16, h - m - 16], outline=gold, width=2)

    draw_centered(draw, (w / 2, 170), "天津河北", font(FONT_WEN, 54), ink)
    draw.line([(w / 2 - 180, 220), (w / 2 + 180, 220)], fill=gold, width=2)

    tianjin_eye(draw, w / 2, 980, 520, ink=ink, cabin=cabin, river=river, line=10, cabins=24)

    draw_centered(draw, (w / 2, 1760), "无负今日", font(FONT_KAI, 220), ink)
    draw.line([(w / 2 - 260, 1900), (w / 2 + 260, 1900)], fill=gold, width=2)
    draw_centered(draw, (w / 2, 1980), "天津之眼  ·  饮冰室题词", font(FONT_WEN, 42), river)
    draw_centered(draw, (w / 2, 2140), "河北区文创  ·  挂画", font(FONT_WEN, 36), gold)
    return img


def make_poster_night() -> Image.Image:
    w, h = 1800, 2400
    img = paper((w, h), (12, 22, 40), 8)
    draw = ImageDraw.Draw(img)

    cream = (236, 226, 204)
    gold = (214, 168, 78)
    cabin = (214, 72, 78)
    river = (92, 150, 186)

    m = 70
    draw.rectangle([m, m, w - m, h - m], outline=gold, width=3)
    draw.rectangle([m + 16, m + 16, w - m - 16, h - m - 16], outline=cream, width=1)

    draw_centered(draw, (w / 2, 170), "天津河北", font(FONT_WEN, 54), gold)
    draw.line([(w / 2 - 180, 220), (w / 2 + 180, 220)], fill=gold, width=2)

    tianjin_eye(
        draw,
        w / 2,
        980,
        520,
        ink=cream,
        cabin=cabin,
        river=river,
        line=10,
        cabins=24,
        night=True,
    )

    draw_centered(draw, (w / 2, 1760), "无负今日", font(FONT_KAI, 220), gold)
    draw.line([(w / 2 - 260, 1900), (w / 2 + 260, 1900)], fill=gold, width=2)
    draw_centered(draw, (w / 2, 1980), "天津之眼  ·  饮冰室题词", font(FONT_WEN, 42), cream)
    draw_centered(draw, (w / 2, 2140), "河北区文创  ·  夜色挂画", font(FONT_WEN, 36), gold)
    return img


def make_pendant_front() -> Image.Image:
    s = 1600
    img = Image.new("RGB", (s, s), (232, 228, 220))
    draw = ImageDraw.Draw(img)
    cx = cy = s / 2 + 20
    ink = (48, 52, 58)
    cabin = (176, 48, 42)
    brass = (176, 138, 72)

    # Hang loop
    draw.ellipse([cx - 46, 70, cx + 46, 162], outline=brass, width=18)
    draw.rectangle([cx - 16, 148, cx + 16, 210], fill=brass)

    # Outer disc
    R = 620
    draw.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(246, 242, 234), outline=brass, width=18)
    draw.ellipse([cx - R + 28, cy - R + 28, cx + R - 28, cy + R - 28], outline=ink, width=4)

    tianjin_eye(draw, cx, cy - 70, 360, ink=ink, cabin=cabin, river=(46, 92, 122), line=8, cabins=16)

    # Motto sits on the lower rim so the bridge and wheel stay readable.
    draw_centered(draw, (cx, cy + 430), "无负今日", font(FONT_KAI, 88), ink)
    return img


def make_pendant_back() -> Image.Image:
    s = 1600
    img = Image.new("RGB", (s, s), (232, 228, 220))
    draw = ImageDraw.Draw(img)
    cx = cy = s / 2 + 20
    brass = (176, 138, 72)
    ink = (36, 42, 52)

    draw.ellipse([cx - 46, 70, cx + 46, 162], outline=brass, width=18)
    draw.rectangle([cx - 16, 148, cx + 16, 210], fill=brass)

    R = 620
    draw.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(36, 42, 52), outline=brass, width=18)
    draw.ellipse([cx - R + 36, cy - R + 36, cx + R - 36, cy + R - 36], outline=brass, width=3)

    draw_centered(draw, (cx, cy - 80), "无负今日", font(FONT_KAI, 150), (236, 226, 204))
    draw.line([(cx - 220, cy + 40), (cx + 220, cy + 40)], fill=brass, width=3)
    draw_centered(draw, (cx, cy + 120), "天津河北", font(FONT_WEN, 56), brass)
    draw_centered(draw, (cx, cy + 210), "天津之眼", font(FONT_WEN, 44), (196, 186, 164))
    return img


def make_series_board(day: Image.Image, night: Image.Image, front: Image.Image, back: Image.Image) -> Image.Image:
    w, h = 2400, 1600
    img = paper((w, h), (238, 232, 220), 10)
    draw = ImageDraw.Draw(img)
    ink = (36, 42, 52)
    gold = (168, 124, 62)

    draw_centered(draw, (w / 2, 80), "无负今日  ·  天津河北文创", font(FONT_KAI, 72), ink)
    draw_centered(draw, (w / 2, 150), "天津之眼与饮冰室题词的两件日常器物", font(FONT_WEN, 32), gold)

    day_s = day.resize((520, 693), Image.Resampling.LANCZOS)
    night_s = night.resize((520, 693), Image.Resampling.LANCZOS)
    front_s = front.resize((560, 560), Image.Resampling.LANCZOS)
    back_s = back.resize((560, 560), Image.Resampling.LANCZOS)

    img.paste(day_s, (80, 220))
    img.paste(night_s, (640, 220))
    img.paste(front_s, (1280, 250))
    img.paste(back_s, (1780, 250))

    draw_centered(draw, (340, 950), "挂画 · 日间", font(FONT_WEN, 32), ink)
    draw_centered(draw, (900, 950), "挂画 · 夜色", font(FONT_WEN, 32), ink)
    draw_centered(draw, (1560, 850), "挂件 · 正面", font(FONT_WEN, 32), ink)
    draw_centered(draw, (2060, 850), "挂件 · 背面", font(FONT_WEN, 32), ink)

    notes = [
        "挂画：竖构图，上为桥轮合一的天津之眼，下为「无负今日」。",
        "挂件：圆形轮盘，正面见桥与轮，背面落四字题词，顶部留挂孔。",
        "配色取海河靛蓝、舱体朱红、灯火暖金与宣纸米白。",
    ]
    y = 1180
    for line in notes:
        draw_centered(draw, (w / 2, y), line, font(FONT_WEN, 30), ink)
        y += 56
    return img


def main() -> None:
    day = make_poster_day()
    night = make_poster_night()
    front = make_pendant_front()
    back = make_pendant_back()
    board = make_series_board(day, night, front, back)

    day.save(ROOT / "poster-day.png", quality=95)
    night.save(ROOT / "poster-night.png", quality=95)
    front.save(ROOT / "pendant-front.png", quality=95)
    back.save(ROOT / "pendant-back.png", quality=95)
    board.save(ROOT / "series-board.png", quality=95)
    print("wrote artwork")


if __name__ == "__main__":
    main()
