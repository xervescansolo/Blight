"""Generate Blight custom emojis: black void badge, white glowing glyph, cracked ring."""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(BASE, "assets", "emojis", "static")
ANIMATED = os.path.join(BASE, "assets", "emojis", "animated")

# name -> glyph (white on black). First entries cover core UI icons.
GLYPHS = [
 ("shield","🛡"),("sword","⚔"),("music","♪"),("music_note","♫"),("ticket","✉"),("crown","♛"),
 ("skull","☠"),("eye","◉"),("moon","☾"),("bolt","⚡"),("heart","♥"),("star","★"),
 ("check","✓"),("cross","✗"),("warn","⚠"),("lock","🔒"),("unlock","🔓"),("gift","✦"),
 ("fire","♨"),("chart","↗"),("party","✺"),("voice","🔊"),("idea","💡"),("note","✎"),
 ("tools","⚒"),("toolbox","🧰"),("image","▣"),("robot","🤖"),("search","⌕"),("clock","◷"),
 ("pin","📌"),("stats","▥"),("trophy","♜"),("gem","◆"),("ban","⊘"),("wave","✋"),
 ("megaphone","📢"),("gear","⚙"),("broom","🧹"),("hammer","⚒"),("user","👤"),("users","👥"),
 ("chat","💬"),("mail","✉"),("dice","⚄"),("coin","◉"),("globe","◎"),("link","🔗"),
 ("calendar","▦"),("hourglass","⌛"),("sparkle","✨"),("black_heart","♥"),("white_heart","♡"),
 ("skull_cross","☠"),("mask","🎭"),("owl","🦉"),("new_moon","●"),("web","🕸"),("coffin","⚰"),
 ("grave","✝"),("orb","🔮"),("dagger","🗡"),("bow","➶"),("evil_eye","◉"),("scroll","📜"),
 ("candle","🕯"),("fog","≋"),("snow","❄"),("sleep","☾"),("game","🎮"),("medal","🏅"),
 ("gold","●"),("silver","○"),("bell","🔔"),("bell_off","🔕"),("camera","📷"),("palette","🎨"),
 ("pencil","✏"),("books","📚"),("brain","🧠"),("thought","💭"),("ballot","🗳"),("door","🚪"),
 ("headphones","🎧"),("play","▶"),("pause","❚❚"),("next","⏭"),("prev","⏮"),("loop","↻"),
 ("shuffle","⇄"),("mute","🔇"),("volume","🔈"),("plus","+"),("minus","−"),("info","ℹ"),
 ("question","?"),("exclaim","!"),("thumbs_up","👍"),("thumbs_down","👎"),("pray","🙏"),
 ("sleepy","☾"),("think","💭"),
]
EXTRA_WORDS = ["void","abyss","shadow","phantom","wraith","specter","raven","thorn","ash","ember",
 "frost","storm","night","dusk","grave","crypt","tomb","omen","curse","hex","rune","sigil",
 "blade","fang","claw","horn","wing","halo","crown2","throne","scepter","shield2","armor",
 "arrow","spear","axe","mace","staff","wand","potion","elixir","crystal","onyx","pearl",
 "opal","ruby","topaz","quartz","flame","spark","wave2","tide","stone","iron","steel",
 "silver2","gold2","copper","bronze","obsidian","marble","ivory","ebony","velvet","silk",
 "wolf","fox","bear","lion","tiger","dragon","serpent","spider","bat","crow","hawk",
 "eagle","shark","whale","deer","horse","cat","dog","frog","snake","butterfly","bee",
 "rose","lily","lotus","oak","pine","leaf","bloom","petal","root","vine","mushroom",
 "sun","star2","comet","meteor","eclipse","aurora","nebula","galaxy","planet","orbit",
 "key","lock2","chain","anchor","compass","map","flag","banner2","torch","lantern",
 "book","quill","ink","scroll2","letter","seal","coin2","gem2","ring","amulet","charm",
 "sword2","dagger2","bow2","hammer2","anvil","forge","mine","gem3","cave","peak","cliff",
 "river","lake","ocean","island","desert","forest","swamp","valley","canyon","glacier"]
SYMBOLS = list("★☆✦✧✪✫✬✭✮✯✰✱✲✳✴✵✶✷✸✹✺✻✼✽✾✿❀❁❂❃❄❅❆❇❈❉❊❋●○◎◉◐◑◒◓◔◕◖◗◘◙◚◛◜◝◞◟◠◡◢◣◤◥◦◧◨◩◪◫◬◭◮◯")
LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")

def build_names():
    items = list(GLYPHS)
    seen = {n for n, _g in items}
    i = 0
    for word in EXTRA_WORDS:
        if word not in seen:
            items.append((word, SYMBOLS[i % len(SYMBOLS)])); seen.add(word); i += 1
    for ch in LETTERS:
        name = "letter_" + ch.lower() if ch.isalpha() else "num_" + ch
        if name not in seen:
            items.append((name, ch)); seen.add(name)
    n = 1
    while len(items) < 400:
        name = "void_" + str(n)
        if name not in seen:
            items.append((name, SYMBOLS[(n * 7) % len(SYMBOLS)])); seen.add(name)
        n += 1
    return items[:400]

def _font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf"):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()

def _symbol_font(size, glyph=""):
    paths = ("/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf",
             "/usr/share/fonts/truetype/noto/NotoSansSymbols-Regular.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if glyph and max(ord(c) for c in glyph) < 0x3000:
        paths = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",) + paths
    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return _font(size)

def render(glyph, glow=1.0, blink=1.0, crack=0.6):
    size = 128
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # black badge, white ring
    d.rounded_rectangle([4, 4, 124, 124], radius=30, fill=(5, 5, 8, 255), outline=(255, 255, 255, 255), width=3)
    d.ellipse([18, 18, 110, 110], outline=(90, 90, 100, 255), width=2)
    # cracks
    alpha = int(120 + 120 * crack)
    d.line([26, 10, 44, 36, 34, 56], fill=(255, 255, 255, alpha), width=2)
    d.line([102, 118, 84, 92, 94, 72], fill=(255, 255, 255, alpha), width=2)
    d.line([104, 22, 88, 40], fill=(255, 255, 255, alpha), width=2)
    # glyph with white glow
    font = _symbol_font(52 if len(glyph) == 1 else 40, glyph)
    glow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    try:
        gd.text((64, 64), glyph, font=font, fill=(255, 255, 255, int(200 * glow)), anchor="mm")
    except Exception:
        gd.text((64, 64), "?", font=font, fill=(255, 255, 255, 255), anchor="mm")
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(6))
    img = Image.alpha_composite(img, glow_layer)
    d = ImageDraw.Draw(img)
    # eye blink: squash glyph vertically via overlay bars when blink < 1
    try:
        d.text((64, 64), glyph, font=font, fill=(255, 255, 255, 255), anchor="mm")
    except Exception:
        d.text((64, 64), "?", font=font, fill=(255, 255, 255, 255), anchor="mm")
    if blink < 0.9:
        bar = int(30 * (1 - blink))
        d.rectangle([20, 64 - bar - 34, 108, 64 - bar], fill=(5, 5, 8, 255))
        d.rectangle([20, 64 + bar, 108, 64 + bar + 34], fill=(5, 5, 8, 255))
    return img

def main():
    os.makedirs(STATIC, exist_ok=True)
    os.makedirs(ANIMATED, exist_ok=True)
    items = build_names()
    static, animated = items[:250], items[250:400]
    for name, glyph in static:
        render(glyph).save(os.path.join(STATIC, name + ".png"), optimize=True)
    for name, glyph in animated:
        frames = []
        for step in range(8):
            phase = step / 8 * 2 * math.pi
            glow = 0.65 + 0.35 * math.sin(phase)
            blink = 0.25 if step == 6 else 1.0
            crack = 0.4 + 0.6 * abs(math.sin(phase))
            frames.append(render(glyph, glow=glow, blink=blink, crack=crack).convert("P", palette=Image.ADAPTIVE, colors=64))
        frames[0].save(os.path.join(ANIMATED, name + ".gif"), save_all=True, append_images=frames[1:],
                       duration=120, loop=0, optimize=True)
    print("static", len(static), "animated", len(animated))

if __name__ == "__main__":
    main()
