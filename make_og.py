"""Render assets/og-image.png (1200x630) for Milat-dev. Requires Pillow."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
AVATAR = ROOT / "assets" / "avatar.png"
OUT = ROOT / "assets" / "og-image.png"

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"
FONT_MONO_REG = r"C:\Windows\Fonts\consola.ttf"

BG = "#1c1c1c"
TILE = "#22232b"
BORDER = "#303247"
BORDER_HI = "#474b6b"
TEXT = "#f5f6fa"
SOFT = "#c9cee3"
MUTED = "#aab2ce"
ACCENT = "#5f64f4"
ACCENT_TEXT = "#a9adff"

LEFT = 72
COL_RIGHT = 790
AVATAR_CENTER_X = 982


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def text_w(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(text, font=f))


def main() -> None:
    width, height = 1200, 630
    img = Image.new("RGB", (width, height), BG)

    # Soft indigo glow behind the avatar tile.
    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((838, 124, 1126, 412), radius=46, fill=(95, 100, 244, 110))
    img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(46))).convert("RGB")
    draw = ImageDraw.Draw(img)

    f_label = font(FONT_MONO, 21)
    draw.text((LEFT, 76), "PYTHON DEVELOPER", font=f_label, fill=ACCENT_TEXT)

    f_word = font(FONT_BOLD, 104)
    word_main, word_accent = "Milat", "-dev"
    word_w = text_w(draw, word_main + word_accent, f_word)
    assert word_w <= COL_RIGHT - LEFT, f"wordmark too wide: {word_w}"
    draw.text((LEFT - 4, 116), word_main, font=f_word, fill=TEXT)
    draw.text((LEFT - 4 + text_w(draw, word_main, f_word), 116), word_accent, font=f_word, fill=ACCENT)

    f_tag = font(FONT_BOLD, 32)
    tagline = "Parsers, bots, data and automation"
    tag_w = text_w(draw, tagline, f_tag)
    assert tag_w <= COL_RIGHT - LEFT, f"tagline too wide: {tag_w}"
    draw.text((LEFT, 278), tagline, font=f_tag, fill=TEXT)

    f_sub = font(FONT_BOLD, 22)
    sub = "I collect data, validate it and ship the result"
    sub_w = text_w(draw, sub, f_sub)
    assert sub_w <= COL_RIGHT - LEFT, f"subtitle too wide: {sub_w}"
    draw.text((LEFT, 332), sub, font=f_sub, fill=MUTED)

    # Stack pills.
    pills = ["Python", "PostgreSQL", "pandas", "aiogram 3", "pytest · CI · MIT"]
    f_pill = font(FONT_MONO, 18)
    x, y, ph, gap = LEFT, 468, 42, 10
    for pill in pills:
        pw = text_w(draw, pill, f_pill) + 28
        assert x + pw <= COL_RIGHT, f"pill overflows left column: {pill}"
        draw.rounded_rectangle((x, y, x + pw, y + ph), radius=10, fill=TILE, outline=BORDER, width=1)
        bbox = draw.textbbox((0, 0), pill, font=f_pill)
        ty = y + (ph - (bbox[3] - bbox[1])) // 2 - bbox[1]
        draw.text((x + 14, ty), pill, font=f_pill, fill=SOFT)
        x += pw + gap

    # Avatar tile on the right.
    size = 264
    tile_x, tile_y = AVATAR_CENTER_X - size // 2, 136
    draw.rounded_rectangle((tile_x - 12, tile_y - 12, tile_x + size + 12, tile_y + size + 12), radius=36, fill=TILE, outline=BORDER_HI, width=2)
    avatar = Image.open(AVATAR).convert("RGBA").resize((size, size), Image.LANCZOS)
    img.paste(avatar, (tile_x, tile_y), avatar)
    draw = ImageDraw.Draw(img)

    f_handle = font(FONT_MONO_REG, 20)
    handle = "github.com/Binary-Adventure"
    draw.text((AVATAR_CENTER_X - text_w(draw, handle, f_handle) // 2, 444), handle, font=f_handle, fill=MUTED)
    f_contacts = font(FONT_MONO_REG, 17)
    contacts = "t.me/milat_contact · kwork.ru/user/_milat"
    draw.text((AVATAR_CENTER_X - text_w(draw, contacts, f_contacts) // 2, 476), contacts, font=f_contacts, fill="#8f96b5")

    img.save(OUT, optimize=True)
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB), wordmark {word_w}px")


if __name__ == "__main__":
    main()
