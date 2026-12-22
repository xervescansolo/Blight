import asyncio, base64, colorsys, hashlib, io, json, math, os, random, re, secrets, string, time, uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus, urlparse
import aiohttp
import discord
import config
from core import utils
from core.utils import send_card, send_text, parse_duration, humanize, safe_url, is_extra_owner

DROP = set()

def _gid(ctx):
    return ctx.guild.id if ctx.guild else 0

def _member(ctx, user):
    if user is None:
        return ctx.author
    if isinstance(user, discord.Member):
        return user
    if ctx.guild:
        return ctx.guild.get_member(user.id) or user
    return user

async def _deny(ctx, msg):
    await send_card(ctx, "🚫 No permission", msg, ephemeral=True)

def check_perm(ctx, perm):
    if not perm:
        return True
    if ctx.author.id in config.OWNER_IDS:
        return True
    if perm == "botowner":
        return False
    if not ctx.guild:
        return perm in ("",)
    if perm == "guildowner":
        return ctx.guild.owner_id == ctx.author.id
    if perm == "ownerx":
        return is_extra_owner(ctx.bot, ctx.guild, ctx.author.id)
    perms = ctx.author.guild_permissions if isinstance(ctx.author, discord.Member) else discord.Permissions.none()
    if perms.administrator:
        return True
    mapping = {
        "admin": perms.administrator, "mod": perms.manage_messages or perms.kick_members,
        "manage_guild": perms.manage_guild, "kick": perms.kick_members, "ban": perms.ban_members,
        "timeout": perms.moderate_members, "manage_channels": perms.manage_channels,
        "manage_roles": perms.manage_roles, "manage_messages": perms.manage_messages,
    }
    return bool(mapping.get(perm, False))

async def http_json(url, headers=None, timeout=12):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as s:
        async with s.get(url, headers=headers or {"User-Agent": "BlightBot/1.0"}) as r:
            if r.status >= 400:
                return None
            return await r.json(content_type=None)

async def http_text(url, timeout=12, limit=200000):
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=timeout)) as s:
        async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
            if r.status >= 400:
                return None
            data = await r.content.read(limit)
            return data.decode("utf-8", "ignore")

def log_case(ctx, action, target, reason=""):
    db = ctx.bot.db
    cid = db.add_item("guild", _gid(ctx), "modcase",
                      {"action": action, "target": str(target), "target_id": getattr(target, "id", None),
                       "mod": str(ctx.author), "mod_id": ctx.author.id, "reason": reason, "time": time.time()})
    return cid

async def mod_log(ctx, text):
    if not ctx.guild:
        return
    ch_id = ctx.bot.db.cfg(ctx.guild.id, "logging.moderation") or ctx.bot.db.cfg(ctx.guild.id, "logging.channel")
    ch = ctx.guild.get_channel(ch_id) if ch_id else None
    if ch:
        try:
            await ch.send(utils.swap(text)[:1900], allowed_mentions=discord.AllowedMentions.none())
        except Exception:
            pass

# ---------- generic config / list handling ----------
SYSTEM_GROUPS = {"antinuke", "antiraid", "logging", "automod", "antispam", "antilink", "badwords",
                 "anticaps", "antimention", "greet", "farewell", "leveling", "giveaway", "voicemaster",
                 "suggestions", "feedback", "staff", "ticket", "autorespond", "autoreact", "sticky",
                 "automation", "autopost", "selfrole", "liveleaderboard", "lockdown"}

async def generic_config(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name in ("setup", "enable", "open"):
        db.set_cfg(gid, group + ".enabled", True)
        ch = args.get("channel")
        if ch is not None:
            db.set_cfg(gid, group + ".channel", ch.id if hasattr(ch, "id") else ch)
        extra = ""
        if group == "logging" and name == "setup":
            extra = await setup_logging(ctx)
        if group == "voicemaster" and name == "setup":
            extra = await setup_voicemaster(ctx)
        if group == "ticket" and name == "setup":
            extra = await setup_tickets(ctx)
        if group == "staff" and name == "setup":
            if not db.cfg(gid, "staff.questions"):
                db.set_cfg(gid, "staff.questions", ["Why do you want to join staff?", "How active are you daily?", "Any past experience?"])
        await send_card(ctx, "✅ " + group.title() + " ready", (extra or group.title() + " is enabled.") )
        return True
    if name in ("disable", "close") and group not in ("ticket",):
        db.set_cfg(gid, group + ".enabled", False)
        await send_card(ctx, "🔒 " + group.title() + " disabled", group.title() + " has been turned off.")
        return True
    if name == "reset" and group not in ("leveling",):
        db.delete_prefix("guild", gid, group + ".")
        await send_card(ctx, "🧹 Reset", group.title() + " settings were reset.")
        return True
    if name in ("config", "status", "show") and group in SYSTEM_GROUPS:
        data = db.all_prefix("guild", gid, group + ".")
        if not data:
            await send_card(ctx, "⚙️ " + group.title(), "Not configured yet. Run the setup command first.")
        else:
            fields = [(k.split(".", 1)[1], str(v)[:300]) for k, v in list(data.items())[:12]]
            await send_card(ctx, "⚙️ " + group.title() + " configuration", "", fields)
        return True
    if name == "channel" and group in SYSTEM_GROUPS:
        ch = args.get("channel")
        if ch is None:
            await send_card(ctx, "📢 Channel", "Current: <#" + str(db.cfg(gid, group + ".channel")) + ">")
        else:
            # logging channel <channel> <category>
            cat = (args.get("text") or "").strip().lower()
            key = group + "." + cat if group == "logging" and cat in ("message", "member", "moderation", "voice", "server") else group + ".channel"
            db.set_cfg(gid, key, ch.id)
            await send_card(ctx, "✅ Channel set", group.title() + " channel set to " + ch.mention)
        return True
    return False

async def setup_logging(ctx):
    guild = ctx.guild
    if not guild or not guild.me.guild_permissions.manage_channels:
        return "Logging enabled, but I need Manage Channels to create log channels."
    cat = discord.utils.get(guild.categories, name="Blight Logs")
    if cat is None:
        overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
        cat = await guild.create_category("Blight Logs", overwrites=overwrites)
    made = []
    for kind in ("message", "member", "moderation", "voice", "server"):
        ch = discord.utils.get(cat.text_channels, name=kind + "-logs")
        if ch is None:
            ch = await guild.create_text_channel(kind + "-logs", category=cat)
        ctx.bot.db.set_cfg(guild.id, "logging." + kind, ch.id)
        made.append(ch.mention)
    ctx.bot.db.set_cfg(guild.id, "logging.channel", ctx.bot.db.cfg(guild.id, "logging.server"))
    return "Log channels ready: " + " ".join(made)

async def setup_voicemaster(ctx):
    guild = ctx.guild
    if not guild or not guild.me.guild_permissions.manage_channels:
        return "Voicemaster enabled, but I need Manage Channels to create the join channel."
    cat = discord.utils.get(guild.categories, name="Voice Channels")
    if cat is None:
        cat = await guild.create_category("Voice Channels")
    join = discord.utils.get(cat.voice_channels, name="Join to Create")
    if join is None:
        join = await guild.create_voice_channel("Join to Create", category=cat)
    ctx.bot.db.set_cfg(guild.id, "voicemaster.join_channel", join.id)
    ctx.bot.db.set_cfg(guild.id, "voicemaster.category", cat.id)
    return "Join **" + join.name + "** to create your own voice channel."

async def setup_tickets(ctx):
    guild = ctx.guild
    if guild and guild.me.guild_permissions.manage_channels:
        cat = discord.utils.get(guild.categories, name="Tickets")
        if cat is None:
            cat = await guild.create_category("Tickets")
        ctx.bot.db.set_cfg(guild.id, "ticket.category", cat.id)
    if not ctx.bot.db.cfg(_gid(ctx), "ticket.categories"):
        ctx.bot.db.set_cfg(_gid(ctx), "ticket.categories", ["General Support", "Report", "Appeal"])
    return "Tickets ready. Send the panel with the panelsend command."

def list_cfg(ctx, key):
    return ctx.bot.db.cfg(_gid(ctx), key, []) or []

def set_list_cfg(ctx, key, value):
    ctx.bot.db.set_cfg(_gid(ctx), key, value)

# ---------- main dispatch ----------
async def run(ctx, category, group, name, args, perm=""):
    try:
        if not check_perm(ctx, perm):
            await _deny(ctx, "You do not have permission to use this command.")
            return
        # AFK clear on any command
        handler = SPECIFIC.get((group, name)) or SPECIFIC.get((None, name)) or CATEGORY_HANDLERS.get(category)
        if handler is not None:
            done = await handler(ctx, group, name, args)
            if done:
                return
        if group in SYSTEM_GROUPS and await generic_config(ctx, group, name, args):
            return
        await send_card(ctx, "🌑 Blight", "That action is not available here yet.")
    except discord.Forbidden:
        await _deny(ctx, "I do not have permission to do that. Check my role position and permissions.")
    except discord.HTTPException as exc:
        await send_card(ctx, "⚠️ Discord error", str(exc)[:500], ephemeral=True)
    except Exception as exc:
        await send_card(ctx, "⚠️ Error", str(exc)[:500], ephemeral=True)

SPECIFIC = {}
CATEGORY_HANDLERS = {}

def specific(group, name):
    def deco(fn):
        SPECIFIC[(group, name)] = fn
        return fn
    return deco

def category_handler(cat):
    def deco(fn):
        CATEGORY_HANDLERS[cat] = fn
        return fn
    return deco

# import handler modules for registration side effects
from core import handlers_security, handlers_mod, handlers_systems, handlers_music, handlers_utility, handlers_fun  # noqa: E402,F401
