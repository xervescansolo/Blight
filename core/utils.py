import ipaddress, re, socket
from urllib.parse import urlparse
import discord
from discord import ui

try:
    from emoji import EMOJIS
except Exception:
    EMOJIS = {}

# unicode -> custom emoji name (filled names must exist in assets)
UNICODE_MAP = {
    "🛡️": "shield", "🛡": "shield", "⚔️": "sword", "⚔": "sword", "🎵": "music", "🎶": "music_note",
    "🎫": "ticket", "👑": "crown", "💀": "skull", "👁️": "eye", "👁": "eye", "🌙": "moon",
    "⚡": "bolt", "❤️": "heart", "❤": "heart", "⭐": "star", "✅": "check", "❌": "cross",
    "⚠️": "warn", "⚠": "warn", "🔒": "lock", "🔓": "unlock", "🎁": "gift", "🔥": "fire",
    "📈": "chart", "🎉": "party", "🔊": "voice", "💡": "idea", "📝": "note", "🛠️": "tools",
    "🛠": "tools", "🧰": "toolbox", "🖼️": "image", "🖼": "image", "🤖": "robot", "🔍": "search",
    "⏰": "clock", "📌": "pin", "📊": "stats", "🏆": "trophy", "💎": "gem", "🚫": "ban",
    "👋": "wave", "📢": "megaphone", "⚙️": "gear", "⚙": "gear", "🧹": "broom", "🔨": "hammer",
    "👤": "user", "👥": "users", "💬": "chat", "📨": "mail", "🎲": "dice", "🪙": "coin",
    "🌐": "globe", "🔗": "link", "📅": "calendar", "⏳": "hourglass", "✨": "sparkle",
    "🖤": "black_heart", "🤍": "white_heart", "☠️": "skull_cross", "☠": "skull_cross",
    "🎭": "mask", "🦉": "owl", "🌑": "new_moon", "🕸️": "web", "🕸": "web", "⚰️": "coffin",
    "🪦": "grave", "🔮": "orb", "🗡️": "dagger", "🗡": "dagger", "🏹": "bow", "🧿": "evil_eye",
    "📜": "scroll", "🕯️": "candle", "🕯": "candle", "🌫️": "fog", "🌫": "fog", "❄️": "snow",
    "❄": "snow", "💤": "sleep", "🎮": "game", "🏅": "medal", "🥇": "gold", "🥈": "silver",
    "🔔": "bell", "🔕": "bell_off", "📷": "camera", "🎨": "palette", "✏️": "pencil", "✏": "pencil",
    "📚": "books", "🧠": "brain", "💭": "thought", "🗳️": "ballot", "🗳": "ballot",
    "🚪": "door", "🎧": "headphones", "▶️": "play", "▶": "play", "⏸️": "pause", "⏸": "pause",
    "⏭️": "next", "⏮️": "prev", "🔁": "loop", "🔀": "shuffle", "🔇": "mute", "🔈": "volume",
    "➕": "plus", "➖": "minus", "ℹ️": "info", "ℹ": "info", "❓": "question", "❗": "exclaim",
    "👍": "thumbs_up", "👎": "thumbs_down", "🙏": "pray", "😴": "sleepy", "🤔": "think",
    "📁": "toolbox", "🎂": "party", "🤫": "mask", "♥": "heart", "📡": "megaphone", "💍": "ring",
    "🔢": "stats", "🔤": "letter", "👨": "user", "👩": "user", "👧": "user",
    "🧵": "web", "⛏️": "hammer", "⛏": "hammer", "😂": "party", "🏓": "game",
    "🐙": "serpent", "🗑️": "broom", "🗑": "broom", "🌸": "bloom", "📖": "book",
    "🐾": "claw", "🌤️": "sun", "🌤": "sun", "🐌": "leaf", "👢": "armor",
    "🎣": "wave", "🎡": "party", "📦": "toolbox", "🐍": "snake", "♟️": "crown",
    "♟": "crown", "🐳": "whale", "💔": "black_heart", "⏹️": "pause", "⏹": "pause",
    "⏩": "next", "🧮": "stats", "🔟": "stats", "🆔": "info", "📰": "note",
    "📥": "mail", "📤": "mail", "🖥️": "robot", "🖥": "robot", "🍒": "rose",
    "🍋": "sun", "🎰": "dice", "🃏": "dice", "💘": "heart", "😎": "star",
    "💻": "robot", "🌈": "aurora", "🧩": "game", "🕐": "clock", "🟩": "check",
    "🌑": "new_moon", "🍯": "coin", "🐝": "bee", "🦋": "butterfly", "🐱": "cat",
    "🐶": "dog", "🦊": "fox", "🐼": "bear", "🐦": "crow", "🐰": "deer",
    "🦆": "crow", "🐻": "bear", "🐷": "bear", "🐑": "deer", "🐿️": "deer",
    "🐿": "deer", "🌻": "bloom", "🌹": "rose", "🍀": "leaf", "🎤": "megaphone",
    "🎸": "music", "🥁": "music_note", "🎹": "music_note", "📺": "image",
    "🎬": "image", "📱": "robot", "⌚": "clock", "💡": "idea", "🧲": "bolt",
    "🪄": "wand", "🎩": "mask", "👻": "specter", "🎃": "fire", "🦇": "bat",
    "🕷️": "spider", "🕷": "spider", "🦂": "fang", "🐺": "wolf", "🦁": "lion",
    "🐯": "tiger", "🦅": "eagle", "🦉": "owl", "🐸": "frog", "🐢": "leaf",
    "1️⃣": "num_1", "2️⃣": "num_2", "3️⃣": "num_3", "4️⃣": "num_4", "5️⃣": "num_5",
    "6️⃣": "num_6", "7️⃣": "num_7", "8️⃣": "num_8", "9️⃣": "num_9", "0️⃣": "num_0",
}

def swap(text):
    if not text or not EMOJIS:
        return text
    out = str(text)
    for uni, name in UNICODE_MAP.items():
        markup = EMOJIS.get(name)
        if markup and uni in out:
            out = out.replace(uni, markup)
    return out

def emoji(name, fallback=""):
    return EMOJIS.get(name, fallback)

def customise_embed(embed):
    if embed.title:
        embed.title = swap(embed.title)
    if embed.description:
        embed.description = swap(embed.description)
    if embed.footer and embed.footer.text:
        embed.set_footer(text=swap(embed.footer.text), icon_url=embed.footer.icon_url)
    if embed.author and embed.author.name:
        embed.set_author(name=swap(embed.author.name), icon_url=embed.author.icon_url, url=embed.author.url)
    for i, f in enumerate(embed.fields):
        embed.set_field_at(i, name=swap(f.name), value=swap(f.value), inline=f.inline)
    return embed

def custom_emoji(unicode_or_name):
    """PartialEmoji for a unicode emoji or custom name, if uploaded; else None."""
    if not unicode_or_name:
        return None
    if isinstance(unicode_or_name, discord.PartialEmoji):
        if unicode_or_name.id:
            return unicode_or_name
        unicode_or_name = unicode_or_name.name
    text = str(unicode_or_name)
    name = UNICODE_MAP.get(text) or UNICODE_MAP.get(text.rstrip("\ufe0f")) or text
    markup = EMOJIS.get(name)
    if markup:
        try:
            parsed = discord.PartialEmoji.from_str(markup)
            if parsed.id:
                return parsed
        except Exception:
            pass
    return None

def select_emoji(icon):
    """Custom emoji object for a select option; unicode fallback pre-upload."""
    return custom_emoji(icon) or icon

def reaction_emoji(unicode_or_name):
    """Markup/unicode usable with add_reaction (custom once uploaded)."""
    parsed = custom_emoji(unicode_or_name)
    return str(parsed) if parsed else unicode_or_name

def _walk_items(item):
    yield item
    for child in getattr(item, "children", []) or []:
        yield from _walk_items(child)
    accessory = getattr(item, "accessory", None)
    if accessory is not None:
        yield from _walk_items(accessory)

def customise_view(view):
    seen = set()
    for item in _walk_items(view):
        if id(item) in seen:
            continue
        seen.add(id(item))
        if isinstance(item, ui.Button):
            # unicode emoji already in the slot -> custom emoji object
            if item.emoji is not None:
                parsed = custom_emoji(item.emoji)
                if parsed is not None:
                    item.emoji = parsed
            if item.label:
                label = item.label
                if item.emoji is None:
                    for uni in sorted(UNICODE_MAP, key=len, reverse=True):
                        if label.startswith(uni):
                            parsed = custom_emoji(uni)
                            if parsed is not None:
                                item.emoji = parsed
                                label = label[len(uni):].strip()
                            break
                item.label = (re.sub(r"<a?:\w+:\d+>", "", swap(label)).strip()
                              or label)[:80]
        elif isinstance(item, ui.Select):
            for opt in item.options:
                if opt.emoji is not None:
                    parsed = custom_emoji(opt.emoji)
                    if parsed is not None:
                        opt.emoji = parsed
                opt.label = re.sub(r"<a?:\w+:\d+>", "", swap(opt.label)).strip()[:100] or opt.label
                if opt.description:
                    opt.description = re.sub(
                        r"<a?:\w+:\d+>", "", swap(opt.description)).strip()[:100]
        elif isinstance(item, ui.TextDisplay):
            item.content = swap(item.content)
    return view

ACCENT = 0xFFFFFF

class Card(ui.LayoutView):
    """Components V2 container card."""
    def __init__(self, title="", description="", fields=None, footer="", thumbnail=None, extra_items=None, timeout=300):
        super().__init__(timeout=timeout)
        lines = []
        if title:
            lines.append("## " + swap(title))
        if description:
            lines.append(swap(description))
        container = ui.Container(accent_colour=ACCENT)
        if thumbnail and lines:
            container.add_item(ui.Section(ui.TextDisplay("\n".join(lines)), accessory=ui.Thumbnail(thumbnail)))
        elif lines:
            container.add_item(ui.TextDisplay("\n".join(lines)))
        for name, value in (fields or []):
            container.add_item(ui.Separator())
            container.add_item(ui.TextDisplay("**" + swap(str(name)) + "**\n" + swap(str(value))[:1500]))
        if footer:
            container.add_item(ui.Separator())
            container.add_item(ui.TextDisplay("-# " + swap(footer)))
        self.add_item(container)
        for item in (extra_items or []):
            self.add_item(item)
        customise_view(self)

async def send_card(ctx, title="", description="", fields=None, footer="Blight - nyxora_xd", thumbnail=None, ephemeral=False, view_extra=None, file=None):
    card = Card(title, description, fields, footer, thumbnail, view_extra)
    kwargs = {"view": card}
    if file is not None:
        kwargs["file"] = file
    if getattr(ctx, "interaction", None) is not None and not ctx.interaction.response.is_done():
        await ctx.interaction.response.send_message(ephemeral=ephemeral, **kwargs)
        return None
    if getattr(ctx, "interaction", None) is not None:
        return await ctx.interaction.followup.send(ephemeral=ephemeral, **kwargs)
    return await ctx.send(**kwargs)

async def send_text(ctx, text, ephemeral=False):
    text = swap(str(text))[:1900]
    mentions = discord.AllowedMentions(users=True, roles=False, everyone=False)
    if getattr(ctx, "interaction", None) is not None and not ctx.interaction.response.is_done():
        await ctx.interaction.response.send_message(text, ephemeral=ephemeral, allowed_mentions=mentions)
        return None
    if getattr(ctx, "interaction", None) is not None:
        return await ctx.interaction.followup.send(text, ephemeral=ephemeral, allowed_mentions=mentions)
    return await ctx.send(text, allowed_mentions=mentions)

def parse_duration(text):
    if text is None:
        return None
    text = str(text).strip().lower()
    if text.isdigit():
        return int(text)
    total = 0
    found = False
    for amount, unit in re.findall(r"(\d+)\s*([smhdw])", text):
        found = True
        total += int(amount) * {"s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800}[unit]
    return total if found else None

def humanize(seconds):
    seconds = int(seconds or 0)
    if seconds < 60:
        return str(seconds) + "s"
    parts = []
    for name, size in (("d", 86400), ("h", 3600), ("m", 60), ("s", 1)):
        if seconds >= size:
            parts.append(str(seconds // size) + name)
            seconds %= size
    return " ".join(parts[:3]) or "0s"

def safe_url(url):
    """SSRF guard: http(s) public hosts only."""
    try:
        parsed = urlparse(str(url).strip())
    except Exception:
        return None
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return None
    host = parsed.hostname.lower()
    if host in ("localhost",) or host.endswith(".local") or host.endswith(".internal"):
        return None
    try:
        infos = socket.getaddrinfo(host, None)
    except Exception:
        return None
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return None
    return parsed.geturl()

def clean_template(text, member, guild):
    out = str(text or "")
    out = out.replace("{user}", member.mention if member else "")
    out = out.replace("{username}", getattr(member, "name", ""))
    out = out.replace("{server}", guild.name if guild else "")
    out = out.replace("{membercount}", str(guild.member_count or 0) if guild else "0")
    out = out.replace("@everyone", "@\u200beveryone").replace("@here", "@\u200bhere")
    return out

def is_extra_owner(bot, guild, user_id):
    if guild is None:
        return False
    if guild.owner_id == user_id:
        return True
    extras = bot.db.cfg(guild.id, "extraowner.list", []) or []
    return user_id in extras
