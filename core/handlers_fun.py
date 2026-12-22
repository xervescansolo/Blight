import io, random
import aiohttp
import discord
from core.actions import category_handler, http_json, _member
from core.utils import send_card, safe_url

RP_TEXT = {
    "hug": "hugs", "kiss": "kisses", "pat": "pats", "slap": "slaps", "poke": "pokes",
    "wave": "waves at", "smile": "smiles at", "cry": "cries with", "laugh": "laughs with",
    "dance": "dances with", "wink": "winks at", "blush": "blushes at", "highfive": "high-fives",
    "handshake": "shakes hands with", "cuddle": "cuddles", "feed": "feeds", "tickle": "tickles",
    "bite": "bites", "bonk": "bonks", "yeet": "yeets", "sleep": "sleeps near",
    "thumbsup": "gives a thumbs up to", "stare": "stares at", "pout": "pouts at",
    "happy": "is happy with", "angry": "is angry at", "shrug": "shrugs at",
    "facepalm": "facepalms at", "clap": "claps for", "bow": "bows to",
}
NEKOS = {"hug": "hug", "kiss": "kiss", "pat": "pat", "slap": "slap", "poke": "poke", "wave": "wave",
         "smile": "smile", "cry": "cry", "laugh": "laugh", "dance": "dance", "wink": "wink",
         "blush": "blush", "highfive": "highfive", "handshake": "handshake", "cuddle": "cuddle",
         "feed": "feed", "tickle": "tickle", "bite": "bite", "bonk": "bonk", "yeet": "yeet",
         "sleep": "sleep", "thumbsup": "thumbsup", "stare": "stare", "pout": "pout",
         "happy": "happy", "angry": "angry", "shrug": "shrug", "facepalm": "facepalm",
         "clap": "clap", "bow": "bow"}

@category_handler("Roleplay")
async def roleplay_h(ctx, group, name, args):
    target = _member(ctx, args.get("user"))
    verb = RP_TEXT.get(name, name)
    if target.id == ctx.author.id:
        title = ctx.author.display_name + " " + verb + " themselves"
    else:
        title = ctx.author.display_name + " " + verb + " " + target.display_name
    gif = None
    category = NEKOS.get(name)
    if category:
        data = await http_json("https://nekos.best/api/v2/" + category)
        results = (data or {}).get("results") or []
        if results:
            gif = results[0].get("url")
    await send_card(ctx, "💬 " + title, "", thumbnail=gif)
    return True

async def _fetch_image(ctx, args):
    text = (args.get("text") or "").strip()
    if text.startswith("http"):
        if not safe_url(text):
            return None, "Give a public http(s) image URL."
        url = text
    else:
        target = _member(ctx, args.get("user"))
        url = target.display_avatar.replace(size=512, format="png").url
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.get(url, headers={"User-Agent": "BlightBot/1.0"}) as resp:
                if resp.status >= 400:
                    return None, "Could not download that image."
                data = await resp.content.read(8 * 1024 * 1024)
        from PIL import Image
        return Image.open(io.BytesIO(data)).convert("RGBA"), None
    except Exception as exc:
        return None, "Image error: " + str(exc)[:150]

@category_handler("Image & Meme Tools")
async def image_h(ctx, group, name, args):
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
    if name == "stealemoji":
        text = (args.get("text") or "").strip()
        import re
        match = re.search(r"<(a?):(\w+):(\d+)>", text)
        if not match or not ctx.guild:
            await send_card(ctx, "🖼️ Steal emoji", "Give a custom emoji like <:name:123456789>")
            return True
        animated, ename, eid = match.groups()
        url = "https://cdn.discordapp.com/emojis/" + eid + (".gif" if animated else ".png")
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    data = await resp.read()
            emoji = await ctx.guild.create_custom_emoji(name=ename[:32], image=data)
            await send_card(ctx, "✅ Emoji added", str(emoji) + " " + emoji.name)
        except Exception as exc:
            await send_card(ctx, "⚠️ Emoji", str(exc)[:200])
        return True
    if name == "emojify":
        text = (args.get("text") or "").lower()
        out = []
        for ch in text[:60]:
            if ch.isalpha():
                out.append(":regional_indicator_" + ch + ":")
            elif ch.isdigit():
                out.append([":zero:", ":one:", ":two:", ":three:", ":four:", ":five:", ":six:", ":seven:", ":eight:", ":nine:"][int(ch)])
            elif ch == " ":
                out.append("  ")
        from core.utils import send_text
        await send_text(ctx, " ".join(out) or "Give some text.")
        return True

    img, err = await _fetch_image(ctx, args)
    if img is None:
        await send_card(ctx, "🖼️ Image", err)
        return True
    img.thumbnail((800, 800))
    caption = ""
    if name == "blur":
        img = img.filter(ImageFilter.GaussianBlur(6))
    elif name == "pixelate":
        small = img.resize((max(1, img.width // 16), max(1, img.height // 16)), Image.NEAREST)
        img = small.resize(img.size, Image.NEAREST)
    elif name == "invert":
        img = ImageOps.invert(img.convert("RGB")).convert("RGBA")
    elif name == "grayscale":
        img = ImageOps.grayscale(img).convert("RGBA")
    elif name == "sepia":
        gray = ImageOps.grayscale(img)
        img = ImageOps.colorize(gray, black="#2b1d0e", white="#f5e6c8").convert("RGBA")
    elif name == "sharpen":
        img = img.filter(ImageFilter.SHARPEN)
    elif name == "edges":
        img = img.convert("L").filter(ImageFilter.FIND_EDGES).convert("RGBA")
    elif name == "emboss":
        img = img.convert("L").filter(ImageFilter.EMBOSS).convert("RGBA")
    elif name == "posterize":
        img = ImageOps.posterize(img.convert("RGB"), 3).convert("RGBA")
    elif name == "solarize":
        img = ImageOps.solarize(img.convert("RGB"), 110).convert("RGBA")
    elif name == "flip":
        img = ImageOps.flip(img)
    elif name == "mirror":
        img = ImageOps.mirror(img)
    elif name == "rotate":
        img = img.rotate(90, expand=True)
    elif name == "circle":
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, img.width, img.height], fill=255)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        img = out
    elif name == "rounded":
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.width, img.height], radius=60, fill=255)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        img = out
    elif name == "border":
        img = ImageOps.expand(img.convert("RGB"), border=24, fill=(10, 10, 12)).convert("RGBA")
    elif name in ("caption", "meme"):
        caption = (args.get("text") or "BLIGHT").upper()[:60]
        canvas = Image.new("RGBA", (img.width, img.height + 90), (10, 10, 12, 255))
        canvas.paste(img, (0, 90))
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
        except Exception:
            font = ImageFont.load_default()
        draw.text((img.width // 2, 45), caption, font=font, fill=(255, 255, 255), anchor="mm")
        img = canvas
    elif name == "wanted":
        canvas = Image.new("RGBA", (img.width + 80, img.height + 180), (232, 220, 190, 255))
        canvas.paste(img, (40, 110))
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
            small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
        except Exception:
            font = small = ImageFont.load_default()
        draw.text((canvas.width // 2, 55), "WANTED", font=font, fill=(40, 30, 20), anchor="mm")
        draw.text((canvas.width // 2, canvas.height - 40), "DEAD OR ALIVE", font=small, fill=(40, 30, 20), anchor="mm")
        img = canvas
    elif name == "jail":
        draw = ImageDraw.Draw(img)
        step = max(30, img.width // 8)
        for x in range(0, img.width, step):
            draw.rectangle([x, 0, x + 10, img.height], fill=(30, 30, 36, 255))
        draw.rectangle([0, img.height // 3, img.width, img.height // 3 + 12], fill=(30, 30, 36, 255))
        draw.rectangle([0, 2 * img.height // 3, img.width, 2 * img.height // 3 + 12], fill=(30, 30, 36, 255))
    elif name == "triggered":
        img = ImageEnhance.Color(img).enhance(2.2)
        img = ImageEnhance.Contrast(img).enhance(1.5)
        canvas = Image.new("RGBA", (img.width, img.height + 70), (160, 0, 0, 255))
        canvas.paste(img, (0, 0))
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        except Exception:
            font = ImageFont.load_default()
        draw.text((img.width // 2, img.height + 35), "TRIGGERED", font=font, fill=(255, 255, 255), anchor="mm")
        img = canvas
    elif name == "deepfry":
        img = ImageEnhance.Color(img).enhance(2.8)
        img = ImageEnhance.Contrast(img).enhance(1.9)
        img = ImageEnhance.Sharpness(img).enhance(3.0)
        img = img.filter(ImageFilter.GaussianBlur(0.6))
    elif name == "glitch":
        r, g, b, a = img.split()
        offset = max(4, img.width // 40)
        r = r.transform(img.size, Image.AFFINE, (1, 0, -offset, 0, 1, 0))
        b = b.transform(img.size, Image.AFFINE, (1, 0, offset, 0, 1, 0))
        img = Image.merge("RGBA", (r, g, b, a))
    elif name == "rainbow":
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        colors = [(255, 0, 0), (255, 140, 0), (255, 220, 0), (0, 200, 0), (0, 120, 255), (140, 0, 255)]
        band = img.height // len(colors)
        for i, color in enumerate(colors):
            draw.rectangle([0, i * band, img.width, (i + 1) * band], fill=color + (70,))
        img = Image.alpha_composite(img, overlay)
    elif name == "sketch":
        gray = ImageOps.grayscale(img)
        img = ImageOps.invert(gray.filter(ImageFilter.FIND_EDGES)).convert("RGBA")
    elif name == "oilpaint":
        img = img.filter(ImageFilter.ModeFilter(9))
    elif name == "neon":
        edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
        img = ImageOps.colorize(edges, black="#050508", white="#ffffff").convert("RGBA")
    elif name == "vintage":
        img = ImageEnhance.Color(img).enhance(0.55)
        img = ImageEnhance.Brightness(img).enhance(1.05)
        img = ImageEnhance.Contrast(img).enhance(0.9)
    elif name == "duotone":
        gray = ImageOps.grayscale(img)
        img = ImageOps.colorize(gray, black="#0a0a12", white="#f2f2f5").convert("RGBA")
    elif name == "vignette":
        mask = Image.new("L", img.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse([-img.width // 4, -img.height // 4, img.width + img.width // 4, img.height + img.height // 4], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(80))
        black = Image.new("RGBA", img.size, (0, 0, 0, 255))
        img = Image.composite(img, black, mask)
    elif name == "resize":
        img = img.resize((256, 256))
    elif name == "compress":
        img = img.resize((max(1, img.width // 2), max(1, img.height // 2)))
        img = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
    elif name == "emoji":
        img = img.resize((128, 128))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    await send_card(ctx, "🖼️ " + name.title(), "", file=discord.File(buf, filename=name + ".png"))
    return True
