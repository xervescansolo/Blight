"""Information commands: timezone, highlights, history, lookups."""
import io, os, platform, re, sys, time
from datetime import datetime, timezone, timedelta
from urllib.parse import quote, quote_plus
import aiohttp
import discord
from discord.ext import commands
from core.utils import send_card, send_text, safe_url, humanize, swap

CITIES = {
 "dhaka":"Asia/Dhaka","kolkata":"Asia/Kolkata","delhi":"Asia/Kolkata","mumbai":"Asia/Kolkata",
 "india":"Asia/Kolkata","bangladesh":"Asia/Dhaka","karachi":"Asia/Karachi","pakistan":"Asia/Karachi",
 "kathmandu":"Asia/Kathmandu","nepal":"Asia/Kathmandu","colombo":"Asia/Colombo","kabul":"Asia/Kabul",
 "dubai":"Asia/Dubai","riyadh":"Asia/Riyadh","qatar":"Asia/Qatar","doha":"Asia/Qatar",
 "singapore":"Asia/Singapore","kuala lumpur":"Asia/Kuala_Lumpur","malaysia":"Asia/Kuala_Lumpur",
 "jakarta":"Asia/Jakarta","indonesia":"Asia/Jakarta","bangkok":"Asia/Bangkok","thailand":"Asia/Bangkok",
 "manila":"Asia/Manila","philippines":"Asia/Manila","hong kong":"Asia/Hong_Kong","taipei":"Asia/Taipei",
 "shanghai":"Asia/Shanghai","beijing":"Asia/Shanghai","china":"Asia/Shanghai","tokyo":"Asia/Tokyo",
 "japan":"Asia/Tokyo","seoul":"Asia/Seoul","korea":"Asia/Seoul","yangon":"Asia/Yangon",
 "london":"Europe/London","uk":"Europe/London","england":"Europe/London","paris":"Europe/Paris",
 "france":"Europe/Paris","berlin":"Europe/Berlin","germany":"Europe/Berlin","madrid":"Europe/Madrid",
 "rome":"Europe/Rome","amsterdam":"Europe/Amsterdam","moscow":"Europe/Moscow","istanbul":"Europe/Istanbul",
 "new york":"America/New_York","nyc":"America/New_York","toronto":"America/Toronto","canada":"America/Toronto",
 "chicago":"America/Chicago","denver":"America/Denver","los angeles":"America/Los_Angeles",
 "california":"America/Los_Angeles","mexico city":"America/Mexico_City","sao paulo":"America/Sao_Paulo",
 "brazil":"America/Sao_Paulo","buenos aires":"America/Argentina/Buenos_Aires",
 "sydney":"Australia/Sydney","australia":"Australia/Sydney","perth":"Australia/Perth",
 "auckland":"Pacific/Auckland","new zealand":"Pacific/Auckland","cairo":"Africa/Cairo",
 "lagos":"Africa/Lagos","nigeria":"Africa/Lagos","johannesburg":"Africa/Johannesburg",
 "nairobi":"Africa/Nairobi","utc":"UTC","gmt":"UTC",
}
FALLBACK_BIBLE = ("For God so loved the world, that he gave his one and only Son, "
                  "that whoever believes in him should not perish, but have eternal life.", "John 3:16")
FALLBACK_QURAN = ("Indeed, with hardship comes ease.", "Quran 94:6")

def resolve_tz(text):
    t = re.sub(r"\s+", " ", str(text or "").strip().lower())
    if not t:
        return None
    if t in CITIES:
        return CITIES[t]
    m = re.fullmatch(r"(?:utc|gmt)\s*([+-])\s*(\d{1,2})(?::?(\d{2}))?", t)
    if m:
        sign = 1 if m.group(1) == "+" else -1
        mins = sign * (int(m.group(2)) * 60 + int(m.group(3) or 0))
        if -12 * 60 <= mins <= 14 * 60:
            return "UTC" + ("+" if mins >= 0 else "-") + str(abs(mins) // 60).zfill(2) + ":" + str(abs(mins) % 60).zfill(2)
        return None
    try:
        from zoneinfo import available_timezones
        for z in available_timezones():
            if z.lower() == t or z.lower().replace("_", " ") == t or z.split("/")[-1].lower().replace("_", " ") == t:
                return z
    except Exception:
        pass
    return None

def tz_now(zone):
    if zone.startswith("UTC") and len(zone) > 3:
        sign = 1 if zone[3] == "+" else -1
        h, m = zone[4:].split(":")
        return datetime.now(timezone(timedelta(minutes=sign * (int(h) * 60 + int(m)))))
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo(zone))

async def fetch_json(url):
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
                if r.status >= 400:
                    return None
                return await r.json(content_type=None)
    except Exception:
        return None

async def fetch_bytes(url, limit=8 * 1024 * 1024):
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as s:
            async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
                if r.status >= 400:
                    return None
                data = await r.content.read(limit + 1)
                return data if len(data) <= limit else None
    except Exception:
        return None

def chunks(lines, per=25):
    return ["\n".join(lines[i:i + per])[:1400] for i in range(0, len(lines), per)] or ["None"]

class InformationCog(commands.Cog, name="Information"):
    def __init__(self, bot):
        self.bot = bot
        self._seen_at = {}
        self._hl_cache = {}
        self._hl_cooldown = {}

    @property
    def db(self):
        return self.bot.db

    # ---------- tracking listeners ----------
    def _record_name(self, uid, name, display):
        rows = self.db.items("user", uid, "namehistory", 1)
        if rows and rows[0][1].get("name") == name and rows[0][1].get("display") == display:
            return
        self.db.add_item("user", uid, "namehistory", {"name": name, "display": display, "ts": time.time()})

    def _record_avatar(self, user):
        if self.db.user(user.id, "avatar_optout", False):
            return
        url = str(user.display_avatar.url)
        rows = self.db.items("user", user.id, "avatarhistory", 1)
        if rows and rows[0][1].get("url") == url:
            return
        self.db.add_item("user", user.id, "avatarhistory", {"url": url, "ts": time.time()})

    def _touch_seen(self, user_id, guild_id=0, channel_id=0):
        now = time.time()
        if now - self._seen_at.get(user_id, 0) < 60:
            return
        self._seen_at[user_id] = now
        self.db.set_user(user_id, "seen", {"ts": now, "guild": guild_id, "channel": channel_id})

    @commands.Cog.listener()
    async def on_user_update(self, before, after):
        if before.name != after.name or before.display_name != after.display_name:
            self._record_name(after.id, after.name, after.display_name)
        if str(before.display_avatar.url) != str(after.display_avatar.url):
            self._record_avatar(after)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if before.nick != after.nick or before.display_name != after.display_name:
            self._record_name(after.id, after.name, after.display_name)
        if before.premium_since and not after.premium_since:
            self.db.add_item("guild", after.guild.id, "boosterlost",
                             {"uid": after.id, "name": str(after), "ts": time.time()})

    @commands.Cog.listener()
    async def on_member_join(self, member):
        self.db.add_item("guild", member.guild.id, "join",
                         {"uid": member.id, "name": str(member), "ts": time.time()})
        self._record_name(member.id, member.name, member.display_name)
        self._record_avatar(member)
        self._touch_seen(member.id, member.guild.id)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        self.db.add_item("guild", member.guild.id, "leave",
                         {"uid": member.id, "name": str(member), "ts": time.time()})

    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        self._touch_seen(member.id, member.guild.id, after.channel.id if after.channel else 0)

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return
        self._touch_seen(message.author.id,
                         message.guild.id if message.guild else 0, message.channel.id)
        if not message.guild or not message.content:
            return
        gid = message.guild.id
        if gid not in self._hl_cache:
            data = {}
            with self.db.lock:
                rows = self.db.conn.execute(
                    "SELECT key,value FROM kv WHERE scope='guild' AND sid=? AND key LIKE 'highlight.%'",
                    (str(gid),)).fetchall()
            import json as _json
            for k, v in rows:
                try:
                    data[int(k.split(".", 1)[1])] = _json.loads(v)
                except Exception:
                    pass
            self._hl_cache[gid] = data
        content = message.content.lower()
        now = time.time()
        for uid, cfg in list(self._hl_cache[gid].items()):
            if uid == message.author.id or not cfg.get("words"):
                continue
            if message.channel.id in cfg.get("ignore", []) or message.author.id in cfg.get("ignore", []):
                continue
            hit = [w for w in cfg["words"] if w and w in content]
            if not hit or now - self._hl_cooldown.get((gid, uid), 0) < 60:
                continue
            member = message.guild.get_member(uid)
            if not member or not message.channel.permissions_for(member).read_messages:
                continue
            self._hl_cooldown[(gid, uid)] = now
            try:
                await member.send(swap("🔔 Highlight **" + hit[0] + "** in " + message.guild.name +
                                  " <#" + str(message.channel.id) + ">: " + message.jump_url +
                                  "\n> " + message.content[:300]))
            except Exception:
                pass

    def _hl(self, gid, uid):
        return self.db.cfg(gid, "highlight." + str(uid), {"words": [], "ignore": []}) or {"words": [], "ignore": []}

    def _hl_save(self, gid, uid, cfg):
        self.db.set_cfg(gid, "highlight." + str(uid), cfg)
        self._hl_cache.pop(gid, None)

    # ---------- timezone ----------
    @commands.hybrid_group(name="timezone", description="Timezone system")
    async def tz_group(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.tz_view(ctx)

    @tz_group.command(name="view", description="View a member timezone and local time")
    async def tz_view(self, ctx, user: discord.User = None):
        user = user or ctx.author
        zone = self.db.user(user.id, "tz.zone") or self.db.user(user.id, "timezone")
        zone = resolve_tz(zone) if zone else None
        if not zone:
            await send_card(ctx, "🌐 Timezone", str(user) + " has no timezone set. Use `,timezone set <city>`.")
            return
        await send_card(ctx, "🌐 Timezone", "**" + str(user) + "** — " + zone +
                        "\nLocal time: **" + tz_now(zone).strftime("%Y-%m-%d %H:%M:%S %Z") + "**")

    @tz_group.command(name="set", description="Set your timezone by city or UTC offset")
    async def tz_set(self, ctx, *, text: str = ""):
        zone = resolve_tz(text)
        if not zone:
            await send_card(ctx, "🌐 Timezone", "Unknown place. Try a city like `Dhaka`, `London`, `New York` or `UTC+6`.", ephemeral=True)
            return
        self.db.set_user(ctx.author.id, "tz.zone", zone)
        await send_card(ctx, "🌐 Timezone set", zone + " — your local time is **" +
                        tz_now(zone).strftime("%H:%M %Z") + "**.")

    @tz_group.command(name="list", description="List server members timezones")
    async def tz_list(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🌐 Timezones", "Use this in a server.")
            return
        lines = []
        for m in ctx.guild.members:
            if m.bot:
                continue
            zone = resolve_tz(self.db.user(m.id, "tz.zone") or "")
            if zone:
                lines.append(m.mention + " — " + zone + " (" + tz_now(zone).strftime("%H:%M") + ")")
        fields = [("Members (" + str(len(lines)) + ")", c) for c in chunks(sorted(lines))]
        await send_card(ctx, "🌐 Timezones", "" if lines else "Nobody set a timezone yet.", fields[:5])

    @tz_group.command(name="check", description="Check if a city or zone is available")
    async def tz_check(self, ctx, *, text: str = ""):
        zone = resolve_tz(text)
        if zone:
            await send_card(ctx, "🌐 Timezone check", "`" + text + "` → **" + zone + "**, now " +
                            tz_now(zone).strftime("%Y-%m-%d %H:%M %Z") + ".")
        else:
            sample = ", ".join(sorted(set(CITIES.values()))[:12])
            await send_card(ctx, "🌐 Timezone check", "Not found. Examples: " + sample + ", or `UTC+6`.")

    # ---------- highlight ----------
    @commands.hybrid_group(name="highlight", description="Keyword highlight alerts")
    async def hl_group(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.hl_list(ctx)

    @hl_group.command(name="add", description="Add a highlight keyword")
    async def hl_add(self, ctx, *, text: str = ""):
        word = text.strip().lower()[:50]
        if not ctx.guild or len(word) < 2:
            await send_card(ctx, "🔔 Highlight", "Use in a server: `,highlight add <word>`", ephemeral=True)
            return
        cfg = self._hl(ctx.guild.id, ctx.author.id)
        if word not in cfg["words"]:
            if len(cfg["words"]) >= 25:
                await send_card(ctx, "🔔 Highlight", "Limit is 25 keywords.", ephemeral=True)
                return
            cfg["words"].append(word)
            self._hl_save(ctx.guild.id, ctx.author.id, cfg)
        await send_card(ctx, "🔔 Highlight added", "`" + word + "` — you will get a DM when it is said here.")

    @hl_group.command(name="remove", description="Remove a highlight keyword")
    async def hl_remove(self, ctx, *, text: str = ""):
        cfg = self._hl(ctx.guild.id, ctx.author.id) if ctx.guild else {"words": []}
        word = text.strip().lower()
        if word in cfg["words"]:
            cfg["words"].remove(word)
            self._hl_save(ctx.guild.id, ctx.author.id, cfg)
        await send_card(ctx, "🔔 Highlight", "Removed `" + word + "`.")

    @hl_group.command(name="list", description="List your highlight keywords")
    async def hl_list(self, ctx):
        cfg = self._hl(ctx.guild.id, ctx.author.id) if ctx.guild else {"words": [], "ignore": []}
        await send_card(ctx, "🔔 Highlights",
                        ", ".join("`" + w + "`" for w in cfg["words"]) or "No keywords yet.",
                        [("Ignored", ", ".join(str(x) for x in cfg.get("ignore", [])) or "None")])

    @hl_group.command(name="reset", description="Reset all highlight settings")
    async def hl_reset(self, ctx):
        if ctx.guild:
            self._hl_save(ctx.guild.id, ctx.author.id, {"words": [], "ignore": []})
        await send_card(ctx, "🔔 Highlight", "All highlight settings reset.")

    @hl_group.command(name="ignore", description="Ignore a channel or user for highlights")
    async def hl_ignore(self, ctx, channel: discord.TextChannel = None, user: discord.User = None):
        target = channel or user
        if not ctx.guild or not target:
            await send_card(ctx, "🔔 Highlight", "Give a channel or user to ignore.", ephemeral=True)
            return
        cfg = self._hl(ctx.guild.id, ctx.author.id)
        if target.id not in cfg["ignore"]:
            cfg["ignore"].append(target.id)
            self._hl_save(ctx.guild.id, ctx.author.id, cfg)
        await send_card(ctx, "🔔 Highlight", "Ignoring " + str(target) + ".")

    @hl_group.command(name="ignorelist", description="List ignored channels and users")
    async def hl_ignorelist(self, ctx):
        cfg = self._hl(ctx.guild.id, ctx.author.id) if ctx.guild else {"ignore": []}
        lines = []
        for x in cfg.get("ignore", []):
            ch = ctx.guild.get_channel(x) if ctx.guild else None
            lines.append(ch.mention if ch else "<@" + str(x) + ">")
        await send_card(ctx, "🔔 Highlight ignores", "\n".join(lines) or "None.")

    @hl_group.command(name="unignore", description="Stop ignoring a channel or user")
    async def hl_unignore(self, ctx, channel: discord.TextChannel = None, user: discord.User = None):
        target = channel or user
        if ctx.guild and target:
            cfg = self._hl(ctx.guild.id, ctx.author.id)
            if target.id in cfg["ignore"]:
                cfg["ignore"].remove(target.id)
                self._hl_save(ctx.guild.id, ctx.author.id, cfg)
        await send_card(ctx, "🔔 Highlight", "Unignored " + (str(target) if target else "nothing") + ".")

    # ---------- history / seen ----------
    @commands.hybrid_command(name="namehistory", description="View recorded name history")
    async def namehistory(self, ctx, user: discord.User = None):
        user = user or ctx.author
        self._record_name(user.id, user.name, user.display_name)
        rows = self.db.items("user", user.id, "namehistory", 25)
        lines = ["`" + r[1].get("name", "?") + "` (" + r[1].get("display", "") + ") — <t:" +
                 str(int(r[1].get("ts", r[2]))) + ":d>" for r in rows]
        await send_card(ctx, "📝 Name history", "**" + str(user) + "**",
                        [("Names", c) for c in chunks(lines)][:3],
                        footer="Recorded since Blight first saw a change")

    @commands.hybrid_command(name="clearnames", description="Delete your recorded name history")
    async def clearnames(self, ctx):
        with self.db.lock:
            self.db.conn.execute("DELETE FROM items WHERE scope='user' AND sid=? AND kind='namehistory'",
                                 (str(ctx.author.id),))
            self.db.conn.commit()
        await send_card(ctx, "📝 Name history", "Your recorded name history was deleted.")

    @commands.hybrid_command(name="avatarhistory", description="View recorded avatar history")
    async def avatarhistory(self, ctx, user: discord.User = None):
        user = user or ctx.author
        self._record_avatar(user)
        rows = self.db.items("user", user.id, "avatarhistory", 10)
        lines = ["<t:" + str(int(r[1].get("ts", r[2]))) + ":d> — " + r[1].get("url", "") for r in rows]
        await send_card(ctx, "🖼️ Avatar history", "**" + str(user) + "**",
                        [("Avatars", c) for c in chunks(lines, 5)][:3],
                        thumbnail=str(user.display_avatar.url))

    @commands.hybrid_command(name="clearavatars", description="Delete your recorded avatar history")
    async def clearavatars(self, ctx):
        with self.db.lock:
            self.db.conn.execute("DELETE FROM items WHERE scope='user' AND sid=? AND kind='avatarhistory'",
                                 (str(ctx.author.id),))
            self.db.conn.commit()
        await send_card(ctx, "🖼️ Avatar history", "Your recorded avatar history was deleted.")

    @commands.hybrid_command(name="avatarhistoryoptout", description="Opt out of avatar history tracking")
    async def avataroptout(self, ctx):
        cur = bool(self.db.user(ctx.author.id, "avatar_optout", False))
        self.db.set_user(ctx.author.id, "avatar_optout", not cur)
        if not cur:
            with self.db.lock:
                self.db.conn.execute("DELETE FROM items WHERE scope='user' AND sid=? AND kind='avatarhistory'",
                                     (str(ctx.author.id),))
                self.db.conn.commit()
        await send_card(ctx, "🖼️ Avatar history",
                        "Opted **out** — history deleted, tracking stopped." if not cur
                        else "Opted back **in** — avatar changes will be recorded again.")

    @commands.hybrid_command(name="seen", description="When a user was last seen")
    async def seen(self, ctx, user: discord.User = None):
        user = user or ctx.author
        data = self.db.user(user.id, "seen")
        member = ctx.guild.get_member(user.id) if ctx.guild else None
        status = str(member.status) if member else "unknown"
        if not data:
            await send_card(ctx, "👁️ Seen", str(user) + " — no activity recorded yet. Status: " + status)
            return
        ts = int(data.get("ts", 0))
        await send_card(ctx, "👁️ Seen", "**" + str(user) + "** last active <t:" + str(ts) +
                        ":R> (<t:" + str(ts) + ":f>). Status: " + status)

    # ---------- server lists ----------
    @commands.hybrid_command(name="voicecount", description="Count members in voice channels")
    async def voicecount(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🔊 Voice count", "Use this in a server.")
            return
        total = sum(len(vc.members) for vc in ctx.guild.voice_channels)
        lines = [vc.name + " — " + str(len(vc.members)) for vc in ctx.guild.voice_channels if vc.members]
        await send_card(ctx, "🔊 Voice count", "**" + str(total) + "** members in voice.",
                        [("Channels", c) for c in chunks(lines)][:3])

    @commands.hybrid_command(name="recentjoins", description="Members who joined in the last 24 hours")
    async def recentjoins(self, ctx):
        await self._recent(ctx, "join", "📥 Recent joins")

    @commands.hybrid_command(name="recentleaves", description="Members who left in the last 24 hours")
    async def recentleaves(self, ctx):
        await self._recent(ctx, "leave", "📤 Recent leaves")

    async def _recent(self, ctx, kind, title):
        if not ctx.guild:
            await send_card(ctx, title, "Use this in a server.")
            return
        cutoff = time.time() - 86400
        rows = [r for r in self.db.items("guild", ctx.guild.id, kind, 100) if r[2] >= cutoff]
        lines = [r[1].get("name", "?") + " — <t:" + str(int(r[2])) + ":R>" for r in rows]
        await send_card(ctx, title, "**" + str(len(lines)) + "** in the last 24 hours.",
                        [("Members", c) for c in chunks(lines)][:4])

    @commands.hybrid_command(name="boosterslost", description="Members who stopped boosting")
    async def boosterslost(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "💎 Boosters lost", "Use this in a server.")
            return
        rows = self.db.items("guild", ctx.guild.id, "boosterlost", 50)
        lines = [r[1].get("name", "?") + " — <t:" + str(int(r[2])) + ":d>" for r in rows]
        await send_card(ctx, "💎 Boosters lost", "**" + str(len(lines)) + "** recorded.",
                        [("Members", c) for c in chunks(lines)][:4])

    @commands.hybrid_command(name="joinposition", description="A member join position in this server")
    async def joinposition(self, ctx, user: discord.User = None):
        if not ctx.guild:
            await send_card(ctx, "📊 Join position", "Use this in a server.")
            return
        user = user or ctx.author
        members = sorted([m for m in ctx.guild.members if m.joined_at], key=lambda m: m.joined_at)
        for i, m in enumerate(members, 1):
            if m.id == user.id:
                await send_card(ctx, "📊 Join position", "**" + str(user) + "** is member **#" + str(i) +
                                "** of " + str(len(members)) + ", joined <t:" +
                                str(int(m.joined_at.timestamp())) + ":d>.")
                return
        await send_card(ctx, "📊 Join position", str(user) + " is not in this server.")

    @commands.hybrid_command(name="oldest", description="Oldest accounts in this server")
    async def oldest(self, ctx):
        await self._age(ctx, False)

    @commands.hybrid_command(name="youngest", description="Youngest accounts in this server")
    async def youngest(self, ctx):
        await self._age(ctx, True)

    async def _age(self, ctx, reverse):
        if not ctx.guild:
            await send_card(ctx, "📅 Accounts", "Use this in a server.")
            return
        members = sorted([m for m in ctx.guild.members if not m.bot],
                         key=lambda m: m.created_at, reverse=reverse)[:15]
        lines = [str(i) + ". " + m.mention + " — created <t:" + str(int(m.created_at.timestamp())) + ":d>"
                 for i, m in enumerate(members, 1)]
        await send_card(ctx, "📅 " + ("Youngest" if reverse else "Oldest") + " accounts",
                        "\n".join(lines) or "No members.")

    @commands.hybrid_command(name="channels", description="List server channels")
    async def channels(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "📝 Channels", "Use this in a server.")
            return
        g = ctx.guild
        fields = [("Text (" + str(len(g.text_channels)) + ")",
                   ", ".join(c.mention for c in g.text_channels)[:1400] or "None"),
                  ("Voice (" + str(len(g.voice_channels)) + ")",
                   ", ".join(c.name for c in g.voice_channels)[:1400] or "None"),
                  ("Categories (" + str(len(g.categories)) + ")",
                   ", ".join(c.name for c in g.categories)[:1400] or "None")]
        await send_card(ctx, "📝 Channels", g.name + " has **" + str(len(g.channels)) + "** channels.", fields)

    @commands.hybrid_command(name="stickers", description="List server stickers")
    async def stickers(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🎨 Stickers", "Use this in a server.")
            return
        lines = [s.name + " — " + (s.description or "no description") for s in ctx.guild.stickers]
        await send_card(ctx, "🎨 Stickers", "**" + str(len(lines)) + "** stickers.",
                        [("Stickers", c) for c in chunks(lines)][:4])

    # ---------- lookups ----------
    @commands.hybrid_command(name="urban", description="Urban Dictionary lookup")
    async def urban(self, ctx, *, text: str = ""):
        if not text.strip():
            await send_card(ctx, "📚 Urban", "Give a word: `,urban <word>`", ephemeral=True)
            return
        data = await fetch_json("https://api.urbandictionary.com/v0/define?term=" + quote_plus(text.strip()))
        rows = (data or {}).get("list") or []
        if not rows:
            await send_card(ctx, "📚 Urban", "No definition found for `" + text.strip() + "`.")
            return
        top = rows[0]
        clean = lambda s: re.sub(r"[\[\]]", "", str(s or ""))[:900]
        await send_card(ctx, "📚 " + top.get("word", text.strip()), clean(top.get("definition")),
                        [("Example", clean(top.get("example")) or "—"),
                         ("Votes", "👍 " + str(top.get("thumbs_up", 0)) + " · 👎 " + str(top.get("thumbs_down", 0)))])

    @commands.hybrid_command(name="definition", description="Dictionary definition of a word")
    async def definition(self, ctx, *, text: str = ""):
        word = text.strip().split()[0] if text.strip() else ""
        if not word:
            await send_card(ctx, "📖 Definition", "Give a word: `,definition <word>`", ephemeral=True)
            return
        data = await fetch_json("https://api.dictionaryapi.dev/api/v2/entries/en/" + quote(word))
        if not isinstance(data, list) or not data:
            await send_card(ctx, "📖 Definition", "No definition found for `" + word + "`.")
            return
        fields = []
        for meaning in data[0].get("meanings", [])[:3]:
            defs = meaning.get("definitions", [])
            if defs:
                fields.append((meaning.get("partOfSpeech", "meaning"),
                               defs[0].get("definition", "")[:900] +
                               (("\n_" + defs[0]["example"][:300] + "_") if defs[0].get("example") else "")))
        phon = data[0].get("phonetic", "")
        await send_card(ctx, "📖 " + data[0].get("word", word), phon, fields)

    @commands.hybrid_command(name="bible", description="Bible verse lookup or random verse")
    async def bible(self, ctx, *, text: str = ""):
        ref = text.strip()
        url = "https://bible-api.com/" + (quote(ref) if ref else "random")
        data = await fetch_json(url)
        if data and data.get("text"):
            await send_card(ctx, "📜 " + data.get("reference", ref or "Verse"),
                            str(data["text"]).strip()[:1500])
        else:
            await send_card(ctx, "📜 " + FALLBACK_BIBLE[1], FALLBACK_BIBLE[0],
                            footer="Live lookup unavailable, showing a saved verse")

    @commands.hybrid_command(name="quran", description="Quran verse lookup or random verse")
    async def quran(self, ctx, *, text: str = ""):
        ref = text.strip()
        m = re.fullmatch(r"(\d{1,3})[:\s](\d{1,3})", ref)
        url = ("https://api.alquran.cloud/v1/ayah/" + m.group(1) + ":" + m.group(2) + "/en.asad"
               if m else "https://api.alquran.cloud/v1/ayah/random/en.asad")
        data = await fetch_json(url)
        d = (data or {}).get("data") or {}
        if d.get("text"):
            surah = (d.get("surah") or {}).get("englishName", "")
            await send_card(ctx, "📜 Quran " + str((d.get("surah") or {}).get("number", "")) + ":" +
                            str(d.get("numberInSurah", "")), str(d["text"])[:1500],
                            [("Surah", surah)] if surah else None)
        else:
            await send_card(ctx, "📜 " + FALLBACK_QURAN[1], FALLBACK_QURAN[0],
                            footer="Live lookup unavailable, showing a saved verse")

    # ---------- image tools ----------
    async def _image_bytes(self, ctx, text):
        if ctx.message and ctx.message.attachments:
            att = ctx.message.attachments[0]
            if att.size <= 8 * 1024 * 1024:
                return await att.read()
            return None
        url = safe_url(text) if text.strip() else str(ctx.author.display_avatar.url)
        return await fetch_bytes(url) if url else None

    @commands.hybrid_command(name="hex", description="Dominant colours of an image or avatar")
    async def hex(self, ctx, *, text: str = ""):
        data = await self._image_bytes(ctx, text)
        if not data:
            await send_card(ctx, "🎨 Hex", "Attach an image or give a public image URL.", ephemeral=True)
            return
        try:
            from PIL import Image
            img = Image.open(io.BytesIO(data)).convert("RGB")
            img.thumbnail((120, 120))
            colors = img.quantize(colors=6).convert("RGB").getcolors(120 * 120) or []
            colors = sorted(colors, reverse=True)[:6]
            total = sum(c[0] for c in colors) or 1
            lines = ["`#" + "".join(format(v, "02X") for v in rgb) + "` — " +
                     str(round(count * 100 / total)) + "%" for count, rgb in colors]
            await send_card(ctx, "🎨 Dominant colours", "\n".join(lines))
        except Exception:
            await send_card(ctx, "🎨 Hex", "That file is not a readable image.", ephemeral=True)

    @commands.hybrid_command(name="compress", description="Compress an attached image")
    async def compress(self, ctx, quality: int = 60):
        data = await self._image_bytes(ctx, "")
        if not data or not (ctx.message and ctx.message.attachments):
            await send_card(ctx, "🖼️ Compress", "Attach an image with the command.", ephemeral=True)
            return
        try:
            from PIL import Image
            img = Image.open(io.BytesIO(data)).convert("RGB")
            if max(img.size) > 1920:
                img.thumbnail((1920, 1920))
            out = io.BytesIO()
            img.save(out, "JPEG", quality=max(10, min(95, quality)), optimize=True)
            out.seek(0)
            await send_card(ctx, "🖼️ Compressed",
                            str(len(data) // 1024) + " KB → " + str(out.getbuffer().nbytes // 1024) + " KB",
                            file=discord.File(out, "compressed.jpg"))
        except Exception:
            await send_card(ctx, "🖼️ Compress", "That file is not a readable image.", ephemeral=True)

    # ---------- bot / system ----------
    @commands.hybrid_command(name="botinfo", description="Information about Blight")
    async def botinfo(self, ctx):
        bot = self.bot
        started = getattr(bot, "started_at", None)
        up = humanize(time.time() - started) if started else "unknown"
        await send_card(ctx, "🤖 Blight", "All-in-one server bot.",
                        [("Servers", str(len(bot.guilds))),
                         ("Users", str(sum(g.member_count or 0 for g in bot.guilds))),
                         ("Commands", str(len(list(bot.walk_commands())))),
                         ("Latency", str(round(bot.latency * 1000)) + " ms"),
                         ("Uptime", up), ("Python", platform.python_version())],
                        thumbnail=str(bot.user.display_avatar.url) if bot.user else None)

    @commands.hybrid_command(name="sysinfo", description="Bot host system information")
    async def sysinfo(self, ctx):
        fields = [("Platform", platform.system() + " " + platform.release()),
                  ("Python", sys.version.split()[0]),
                  ("CPU cores", str(os.cpu_count() or "?"))]
        try:
            import psutil
            vm = psutil.virtual_memory()
            disk = psutil.disk_usage("/")
            fields += [("CPU usage", str(psutil.cpu_percent(interval=0.2)) + "%"),
                       ("RAM", str(vm.used // 1048576) + " / " + str(vm.total // 1048576) + " MB"),
                       ("Disk", str(disk.used // 1073741824) + " / " + str(disk.total // 1073741824) + " GB")]
        except Exception:
            try:
                import resource
                fields.append(("Process RAM", str(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024) + " MB"))
            except Exception:
                pass
            try:
                st = os.statvfs("/")
                fields.append(("Disk free", str(st.f_bavail * st.f_frsize // 1073741824) + " GB"))
            except Exception:
                pass
        await send_card(ctx, "🖥️ System info", "", fields)

    @commands.hybrid_command(name="premium", description="Premium information")
    async def premium(self, ctx):
        await send_card(ctx, "💎 Premium",
                        "Blight has **no premium tiers** — every command and system is free for every server. "
                        "Nothing is locked behind a payment.")

async def setup(bot):
    await bot.add_cog(InformationCog(bot))
