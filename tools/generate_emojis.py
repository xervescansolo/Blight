"""Generate Blight custom emojis: flat pastel icons, transparent bg, dark outline.

Original icons in a soft rounded style: large bold glyph, pastel fill
(white/cream/mint/pink/lavender/sky/peach), thick dark outline, subtle
highlight. Same names/counts: 250 static PNG + 150 animated GIF, 128x128.
"""
import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(BASE, "assets", "emojis", "static")
ANIM = os.path.join(BASE, "assets", "emojis", "animated")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OUTLINE = (43, 43, 51, 255)
PALETTE = [
    (255, 255, 255), (255, 243, 214), (184, 234, 217), (255, 199, 217),
    (255, 255, 255), (217, 207, 255), (189, 227, 255), (255, 211, 176),
    (255, 233, 154), (255, 255, 255), (199, 240, 203), (255, 214, 224),
]
FILL_OVERRIDE = {
    "black_heart": (58, 58, 68), "white_heart": (255, 255, 255),
    "gold": (255, 224, 130), "gold2": (255, 214, 110),
    "silver": (232, 236, 242), "silver2": (220, 226, 235),
    "bronze": (240, 190, 150), "copper": (245, 180, 150),
    "ruby": (255, 170, 185), "heart": (255, 183, 197),
    "ivory": (255, 252, 240), "pearl": (250, 248, 255),
    "obsidian": (70, 66, 84), "onyx": (62, 62, 74), "ebony": (66, 60, 66),
    "snow": (255, 255, 255), "frost": (214, 240, 255),
    "fire": (255, 196, 150), "flame": (255, 205, 160), "ember": (255, 190, 150),
    "leaf": (190, 235, 190), "forest": (180, 230, 195), "ocean": (180, 225, 255),
}

# name -> glyph (DejaVu Sans Bold coverage)
G = {
    "abyss": "◉", "amulet": "✦", "anchor": "⚓", "anvil": "⚒", "armor": "♜",
    "arrow": "➜", "ash": "✧", "aurora": "☄", "axe": "⚒", "ballot": "☑",
    "ban": "⊘", "banner2": "⚑", "bat": "♠", "bear": "♣", "bee": "✿",
    "bell": "♪", "bell_off": "✖", "black_heart": "♥", "blade": "†",
    "bloom": "❀", "bolt": "⚡", "book": "☰", "books": "▦", "bow": "➳",
    "bow2": "➶", "brain": "☁", "bronze": "●", "broom": "⚚", "butterfly": "♡",
    "calendar": "▦", "camera": "◎", "candle": "♨", "canyon": "▲", "cat": "♞",
    "cave": "◐", "chain": "∞", "charm": "✦", "chart": "▥", "chat": "☰",
    "check": "✔", "claw": "Ψ", "cliff": "▲", "clock": "◷", "coffin": "✝",
    "coin": "◉", "coin2": "◎", "comet": "☄", "compass": "✜", "copper": "●",
    "cross": "✖", "crow": "♠", "crown": "♛", "crown2": "♔", "crypt": "✝",
    "crystal": "◆", "curse": "☠", "dagger": "†", "dagger2": "‡", "deer": "♞",
    "desert": "☀", "dice": "⚄", "dog": "♟", "door": "▯", "dragon": "♜",
    "dusk": "☾", "eagle": "✈", "ebony": "●", "eclipse": "◐", "elixir": "⚗",
    "ember": "♨", "evil_eye": "◉", "exclaim": "!", "eye": "◎", "fang": "▽",
    "fire": "♨", "flag": "⚑", "flame": "♨", "fog": "☁", "forest": "♣",
    "forge": "⚒", "fox": "♞", "frog": "●", "frost": "❄", "galaxy": "✦",
    "game": "⚄", "gear": "⚙", "gem": "◆", "gem2": "◇", "gem3": "⬣",
    "gift": "✚", "globe": "◎", "gold": "●", "gold2": "◉", "grave": "✝",
    "halo": "○", "hammer": "⚒", "hammer2": "⚒", "hawk": "✈",
    "headphones": "♫", "heart": "♥", "hex": "⬢", "horn": "♞", "horse": "♞",
    "hourglass": "◷", "idea": "☀", "image": "▣", "info": "i", "ink": "●",
    "iron": "■", "island": "▲", "ivory": "○", "key": "⚷", "lake": "≈",
    "lantern": "☼", "leaf": "❧", "letter": "✉", "lily": "❀", "link": "∞",
    "lion": "♔", "lock": "⚷", "lock2": "⚷", "loop": "↻", "lotus": "❀",
    "mace": "♜", "mail": "✉", "map": "✜", "marble": "●", "mask": "◐",
    "medal": "✪", "megaphone": "♫", "meteor": "☄", "mine": "⚒", "minus": "−",
    "moon": "☾", "mushroom": "♣", "music": "♫", "music_note": "♪", "mute": "✖",
    "nebula": "✦", "new_moon": "●", "next": "▶", "night": "☾", "note": "♪",
    "oak": "♣", "obsidian": "◆", "ocean": "≈", "omen": "◉", "onyx": "●",
    "opal": "○", "orb": "●", "orbit": "◎", "owl": "◉", "palette": "◐",
    "party": "✦", "pause": "❚❚", "peak": "▲", "pearl": "○", "pencil": "✎",
    "petal": "❀", "phantom": "☠", "pin": "⚲", "pine": "♣", "planet": "◎",
    "play": "▶", "plus": "+", "potion": "⚗", "pray": "✚", "prev": "◀",
    "quartz": "◆", "question": "?", "quill": "✎", "raven": "♠", "ring": "○",
    "river": "≈", "robot": "▣", "root": "Ψ", "rose": "❀", "ruby": "◆",
    "rune": "✜", "scepter": "♜", "scroll": "☰", "scroll2": "▤", "seal": "✪",
    "search": "◎", "serpent": "∿", "shadow": "◐", "shark": "▲", "shield": "♜",
    "shield2": "♖", "shuffle": "⇄", "sigil": "✦", "silk": "∿", "silver": "●",
    "silver2": "○", "skull": "☠", "skull_cross": "☠", "sleep": "☾",
    "sleepy": "☾", "snake": "∿", "snow": "❄", "spark": "✦", "sparkle": "✧",
    "spear": "†", "specter": "☠", "spider": "✳", "staff": "♜", "star": "★",
    "star2": "☆", "stats": "▥", "steel": "■", "stone": "●", "storm": "⚡",
    "sun": "☀", "swamp": "≈", "sword": "†", "sword2": "⚔", "think": "☁",
    "thorn": "Ψ", "thought": "☁", "throne": "♛", "thumbs_down": "▼",
    "thumbs_up": "▲", "ticket": "▭", "tide": "≈", "tiger": "♞", "tomb": "✝",
    "toolbox": "▣", "tools": "⚒", "topaz": "◆", "torch": "♨", "trophy": "♛",
    "unlock": "⚷", "user": "●", "users": "●●", "valley": "▼", "velvet": "♥",
    "vine": "❧", "voice": "♫", "void": "◉", "volume": "♫", "wand": "✦",
    "warn": "⚠", "wave": "≈", "wave2": "∿", "web": "✳", "whale": "≈",
    "white_heart": "♥", "wing": "✈", "wolf": "♞", "wraith": "☠",
    "glacier": "❄",
}
VOID_GLYPHS = ["◉", "✦", "☾", "★", "♥", "◆", "✧", "☄", "♛", "❀", "⚡", "◎"]


def fill_for(name):
    if name in FILL_OVERRIDE:
        return FILL_OVERRIDE[name]
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
    return PALETTE[h % len(PALETTE)]


_cache={}
def render(glyph, fill, size=256):
    key=(glyph,fill,size)
    if key in _cache:
        return _cache[key].copy()
    """Pastel glyph, thick dark outline, highlight, transparent bg."""
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    # fit glyph large
    lo, hi = 10, size
    font = ImageFont.truetype(FONT, 100)
    for _ in range(18):
        mid = (lo + hi) // 2
        font = ImageFont.truetype(FONT, mid)
        box = d.textbbox((0, 0), glyph, font=font)
        if box[2] - box[0] <= size * 0.78 and box[3] - box[1] <= size * 0.78:
            lo = mid
        else:
            hi = mid
    font = ImageFont.truetype(FONT, lo)
    box = d.textbbox((0, 0), glyph, font=font)
    x = (size - (box[2] - box[0])) / 2 - box[0]
    y = (size - (box[3] - box[1])) / 2 - box[1]
    d.text((x, y), glyph, font=font, fill=255)
    # outline = dilated mask
    outline_mask = mask.filter(ImageFilter.MaxFilter(19))
    outline_mask = outline_mask.filter(ImageFilter.GaussianBlur(2))
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (size, size), OUTLINE), (0, 0), outline_mask)
    img.paste(Image.new("RGBA", (size, size), fill + (255,)), (0, 0), mask)
    # soft bottom shade + top-left highlight, clipped to glyph
    shade = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([-size * 0.2, size * 0.55, size * 1.2, size * 1.35],
               fill=(90, 70, 110, 46))
    sd.ellipse([size * 0.16, size * 0.08, size * 0.52, size * 0.34],
               fill=(255, 255, 255, 105))
    shade = shade.filter(ImageFilter.GaussianBlur(9))
    shade.putalpha(Image.composite(shade.getchannel("A"),
                                   Image.new("L", (size, size), 0), mask))
    img.alpha_composite(shade)
    _cache[key]=img
    return img.copy()


def static_icon(name):
    return render(G.get(name, "✦"), fill_for(name)).resize(
        (128, 128), Image.LANCZOS)


def anim_frames(name):
    if name.startswith("letter_"):
        glyph = name.split("_", 1)[1].upper()
    elif name.startswith("num_"):
        glyph = name.split("_", 1)[1]
    elif name.startswith("void_"):
        n = int(name.split("_", 1)[1])
        glyph = VOID_GLYPHS[n % len(VOID_GLYPHS)]
    else:
        glyph = G.get(name, "✦")
    base = render(glyph, fill_for(name), size=256)
    frames = []
    for i in range(8):
        t = i / 8 * 2 * math.pi
        scale = 0.92 + 0.06 * (0.5 + 0.5 * math.sin(t))
        dy = int(-7 * abs(math.sin(t)))
        ang = 4 * math.sin(t)
        s = int(128 * scale)
        fr = base.resize((s, s), Image.LANCZOS).rotate(
            ang, resample=Image.BICUBIC, expand=False)
        canvas = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        canvas.alpha_composite(fr, ((128 - s) // 2, (128 - s) // 2 + dy))
        frames.append(canvas)
    return frames


def save_gif(frames, path):
    pal_frames = []
    for fr in frames:
        alpha = fr.getchannel("A")
        p = fr.convert("RGB").convert("P", palette=Image.ADAPTIVE, colors=255)
        mask = alpha.point(lambda a: 255 if a < 128 else 0)
        p.paste(255, mask)
        pal_frames.append(p)
    pal_frames[0].save(path, save_all=True, append_images=pal_frames[1:],
                       duration=110, loop=0, transparency=255, disposal=2)


def main():
    statics = sorted(f[:-4] for f in os.listdir(STATIC) if f.endswith(".png"))
    anims = sorted(f[:-4] for f in os.listdir(ANIM) if f.endswith(".gif"))
    assert len(statics) == 250, len(statics)
    assert len(anims) == 150, len(anims)
    for name in statics:
        static_icon(name).save(os.path.join(STATIC, name + ".png"), optimize=True)
    for name in anims:
        save_gif(anim_frames(name), os.path.join(ANIM, name + ".gif"))
    # preview sheet: 24 samples on dark bg
    samples = ["crown", "heart", "shield", "music", "ticket", "star", "moon",
               "bolt", "check", "cross", "warn", "lock", "gift", "fire",
               "skull", "eye", "gem", "cat", "leaf", "snow", "play", "bell",
               "key", "white_heart"]
    sheet = Image.new("RGB", (8 * 140 + 20, 3 * 160 + 70), (24, 24, 32))
    d = ImageDraw.Draw(sheet)
    title = ImageFont.truetype(FONT, 26)
    small = ImageFont.truetype(FONT, 15)
    d.text((20, 16), "Blight emoji style - flat pastel, dark outline",
           font=title, fill=(255, 255, 255))
    for i, name in enumerate(samples):
        x = 20 + (i % 8) * 140
        y = 60 + (i // 8) * 160
        icon = static_icon(name)
        sheet.paste(icon, (x, y), icon.getchannel("A"))
        d.text((x + 64, y + 138), name, font=small, fill=(200, 200, 210),
               anchor="mm")
    prev = os.path.join(BASE, "preview")
    os.makedirs(prev, exist_ok=True)
    sheet.save(os.path.join(prev, "emoji-paw-style.png"))
    print("static", len(statics), "animated", len(anims), "preview saved")


if __name__ == "__main__":
    main()
