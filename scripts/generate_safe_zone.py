#!/usr/bin/env python3
"""Generate a clean 1080x1920 transparent TikTok Safe-Zone overlay PNG.

Usage:
    python3 scripts/generate_safe_zone.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
HEIGHT = 1920

# Safe-zone margins (scaled for 1080x1920 organic TikTok shorts)
TOP_MARGIN = 240       # Search bar / Following / For You tabs
BOTTOM_MARGIN = 400    # Handle, multi-line captions, audio ticker, scrubber
LEFT_MARGIN = 90       # Screen edge crop margin
RIGHT_EDGE = 90        # Upper right crop margin
RIGHT_UI_WIDTH = 180   # Avatar, Like, Comment, Save, Share stack
RIGHT_UI_TOP = 840     # Where right-side icon stack begins


def load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def draw_centered_text(draw: ImageDraw.ImageDraw, box, text: str, font, fill):
    x0, y0, x1, y1 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x0 + (x1 - x0 - tw) / 2
    ty = y0 + (y1 - y0 - th) / 2
    draw.text((tx, ty), text, font=font, fill=fill)


def main():
    out_path = Path(__file__).resolve().parent.parent / "templates" / "tiktok_safe_zone_1080x1920.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img, "RGBA")

    danger_fill = (225, 45, 65, 78)
    edge_fill = (255, 165, 50, 42)
    safe_stroke = (55, 255, 145, 200)
    sub_fill = (50, 210, 255, 36)
    sub_stroke = (70, 225, 255, 190)
    guide_line = (255, 255, 255, 55)
    label_white = (255, 255, 255, 220)

    # 1. Danger UI overlay regions
    # Top UI bar
    draw.rectangle([0, 0, WIDTH, TOP_MARGIN], fill=danger_fill)
    # Bottom organic caption & handle zone
    draw.rectangle([0, HEIGHT - BOTTOM_MARGIN, WIDTH, HEIGHT], fill=danger_fill)
    # Right engagement icon stack
    draw.rectangle(
        [WIDTH - RIGHT_UI_WIDTH, RIGHT_UI_TOP, WIDTH, HEIGHT - BOTTOM_MARGIN],
        fill=danger_fill,
    )
    # Left & upper-right edge rounding buffers
    draw.rectangle([0, TOP_MARGIN, LEFT_MARGIN, HEIGHT - BOTTOM_MARGIN], fill=edge_fill)
    draw.rectangle([WIDTH - RIGHT_EDGE, TOP_MARGIN, WIDTH, RIGHT_UI_TOP], fill=edge_fill)

    # 2. Subtle rule-of-thirds & center guides inside full frame
    for x in (WIDTH // 3, (2 * WIDTH) // 3):
        draw.line([(x, TOP_MARGIN), (x, HEIGHT - BOTTOM_MARGIN)], fill=guide_line, width=2)
    for y in (HEIGHT // 3, (2 * HEIGHT) // 3):
        draw.line([(LEFT_MARGIN, y), (WIDTH - RIGHT_UI_WIDTH, y)], fill=guide_line, width=2)

    # 3. Primary Safe Action Box (guaranteed clear of all TikTok UI)
    safe_box = [LEFT_MARGIN, TOP_MARGIN, WIDTH - RIGHT_UI_WIDTH, HEIGHT - BOTTOM_MARGIN]
    draw.rectangle(safe_box, outline=safe_stroke, width=4)

    # 4. Recommended Subtitle Sweet-Spot Box
    sub_box = [LEFT_MARGIN + 20, 1260, WIDTH - RIGHT_UI_WIDTH - 20, 1480]
    draw.rectangle(sub_box, fill=sub_fill, outline=sub_stroke, width=3)

    # 5. Mock engagement icon circles on right stack for instant visual reference
    icon_cx = WIDTH - 90
    for idx, cy in enumerate([940, 1070, 1190, 1310, 1430]):
        r = 34 if idx > 0 else 42
        draw.ellipse([icon_cx - r, cy - r, icon_cx + r, cy + r], outline=(255, 255, 255, 140), width=3)

    # 6. Clear Labels
    font_lg = load_font(30)
    font_md = load_font(24)
    font_sm = load_font(20)

    draw_centered_text(draw, [0, 0, WIDTH, TOP_MARGIN], "TOP UI OVERLAY (SEARCH / TABS) — AVOID", font_lg, label_white)
    draw_centered_text(
        draw,
        [0, HEIGHT - BOTTOM_MARGIN, WIDTH, HEIGHT],
        "BOTTOM UI OVERLAY (HANDLE / CAPTIONS / AUDIO) — AVOID",
        font_lg,
        label_white,
    )
    draw_centered_text(draw, [LEFT_MARGIN, TOP_MARGIN + 18, WIDTH - RIGHT_UI_WIDTH, TOP_MARGIN + 64], "SAFE ACTION ZONE (MAIZEN STUDIOS 9:16)", font_md, safe_stroke)
    draw_centered_text(draw, sub_box, "RECOMMENDED SUBTITLE ZONE", font_md, (170, 240, 255, 230))
    draw_centered_text(
        draw,
        [WIDTH - RIGHT_UI_WIDTH, RIGHT_UI_TOP + 10, WIDTH, RIGHT_UI_TOP + 54],
        "UI ICONS",
        font_sm,
        label_white,
    )

    img.save(out_path, "PNG")
    print(f"Saved safe-zone overlay to {out_path}")


if __name__ == "__main__":
    main()
