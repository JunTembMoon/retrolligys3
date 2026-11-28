"""Build the GTA III Korean text and regenerate its Hangul atlas if requested."""

import argparse
from pathlib import Path
import re
import struct
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
TEXT_DIR = ROOT / "gamefiles" / "TEXT"
TRANSLATIONS = Path(__file__).with_name("korean.tsv")
ATLAS_PATH = ROOT / "gamefiles" / "models" / "fonts_korean.png"
ATLAS_SIZE = 4096
CELL_SIZE = 38
HANGUL = range(0xAC00, 0xD7A4)
KEY = struct.Struct("<I8s")
TOKEN = re.compile(r"~[^~]*~")


def read_gxt(path):
    raw = path.read_bytes()
    key_length = struct.unpack_from("<I", raw, 4)[0]
    assert raw[:4] == b"TKEY" and raw[8 + key_length:12 + key_length] == b"TDAT"
    data = raw[16 + key_length:].decode("utf-16-le")
    return {
        key.rstrip(b"\0").decode("ascii"): data[offset // 2:data.index("\0", offset // 2)]
        for offset, key in KEY.iter_unpack(raw[8:8 + key_length])
    }


def read_translations(original):
    translated = {}
    for line_number, line in enumerate(TRANSLATIONS.read_text(encoding="utf-8").splitlines(), 1):
        if not line or line.startswith("#"):
            continue
        keys, value = line.split("\t", 1)
        value = unicodedata.normalize("NFC", value)
        if any(not (32 <= ord(character) <= 126 or ord(character) in HANGUL)
               for character in value):
            raise ValueError(f"{keys}: use ASCII punctuation and precomposed Hangul")
        for key in keys.split(","):
            if key in translated or key not in original:
                raise ValueError(f"Line {line_number}: duplicate or unknown key {key}")
            if TOKEN.findall(value) != TOKEN.findall(original[key]):
                raise ValueError(f"{key}: expected control codes {TOKEN.findall(original[key])}")
            translated[key] = value
    return translated


def build_gxt():
    original = read_gxt(TEXT_DIR / "american.gxt")
    for key, value in read_gxt(TEXT_DIR / "english.gxt").items():
        original.setdefault(key, value)
    original["FEL_KOR"] = ""
    translated = read_translations(original)
    missing = sorted(original.keys() - translated.keys())
    if missing:
        raise ValueError(f"Missing Korean entries: {', '.join(missing)}")
    keys = bytearray()
    data = bytearray()
    offsets = {}
    for key, value in sorted(translated.items()):
        if value not in offsets:
            offsets[value] = len(data)
            data += (value + "\0").encode("utf-16-le")
        keys += KEY.pack(offsets[value], key.encode("ascii"))
    result = b"TKEY" + struct.pack("<I", len(keys)) + keys + b"TDAT" + struct.pack("<I", len(data)) + data
    if len(result) >= 0x40000:
        raise ValueError("Korean GXT exceeds the game's text buffer")
    output = TEXT_DIR / "korean.gxt"
    output.write_bytes(result)
    if read_gxt(output) != translated:
        raise ValueError("Korean GXT did not round-trip")
    unchanged = sum(value == original[key] for key, value in translated.items())
    print(f"{len(translated)} entries checked, including {unchanged} retained values")


def build_atlas(font_path):
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(str(font_path), CELL_SIZE - 2)
    alpha = Image.new("L", (ATLAS_SIZE, ATLAS_SIZE))
    columns = ATLAS_SIZE // CELL_SIZE
    for index, codepoint in enumerate(HANGUL):
        column = index % columns
        row = index // columns
        glyph = chr(codepoint)
        left, top, right, bottom = font.getbbox(glyph)
        ink = Image.new("L", (right - left, bottom - top))
        ImageDraw.Draw(ink).text((-left, -top), glyph, font=font, fill=255)
        bounds = ink.getbbox()
        if not bounds:
            raise ValueError(f"Missing glyph U+{codepoint:04X}")
        ink = ink.crop(bounds)
        ink.thumbnail((CELL_SIZE - 4, CELL_SIZE - 4), Image.Resampling.LANCZOS)
        x = column * CELL_SIZE + (CELL_SIZE - ink.width) // 2
        y = row * CELL_SIZE + (CELL_SIZE - ink.height) // 2
        alpha.paste(ink, (x, y))
    image = Image.new("RGBA", alpha.size, "white")
    image.putalpha(alpha)
    image.save(ATLAS_PATH, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, help="NanumGothic-Bold.ttf for rebuilding the atlas")
    args = parser.parse_args()
    build_gxt()
    if args.font:
        build_atlas(args.font)
