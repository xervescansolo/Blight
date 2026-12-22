"""Community systems: confessions, birthdays, counters, verify, boost,
bump reminders, social feeds, vanity, jail, threads, guard tools,
identity and extra lookups/conversions."""
import base64
import binascii
import codecs
import hashlib
import io
import json
import re
import time
from datetime import datetime, timezone
from urllib.parse import quote

import aiohttp
import discord
from discord.ext import commands, tasks

import config
from core.utils import send_card, send_text, safe_url, swap


async def fetch_json(url):
    if not safe_url(url):
        return None
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
                if r.status >= 400:
                    return None
                return await r.json(content_type=None)
    except Exception:
        return None


async def fetch_text(url):
    if not safe_url(url):
        return None
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
                if r.status >= 400:
                    return None
                return (await r.content.read(512 * 1024)).decode("utf-8", "ignore")
    except Exception:
        return None


def is_admin(ctx):
    return bool(ctx.guild and ctx.author.guild_permissions.manage_guild)


def is_owner(ctx):
    return ctx.author.id in config.OWNER_IDS


class VerifyView(discord.ui.View):
    def __init__(self, cog):
        super().__init__(timeout=None)
        self.cog = cog

    @discord.ui.button(label="Verify", style=discord.ButtonStyle.success,
                       custom_id="blight:verify")
    async def verify_btn(self, interaction, button):
        cog = self.cog
        gid = interaction.guild.id
        role_id = cog.db.cfg(gid, "verify.role")
        role = interaction.guild.get_role(role_id) if role_id else None
        if not role:
            await interaction.response.send_message(
                "Verification role is not set up yet.", ephemeral=True)
            return
        try:
            await interaction.user.add_roles(role, reason="Verified")
            await interaction.response.send_message("You are verified.", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message(
                "I cannot give that role. Move my role above it.", ephemeral=True)


class CommunityPlus(commands.Cog, name="CommunityPlus"):
    def __init__(self, bot):
        self.bot = bot
        self._feed_seen = {}
        bot.add_view(VerifyView(self))

    @property
    def db(self):
        return self.bot.db

    async def cog_load(self):
        self.birthday_loop.start()
        self.bump_loop.start()
        self.feed_loop.start()

    async def cog_unload(self):
        self.birthday_loop.cancel()
        self.bump_loop.cancel()
        self.feed_loop.cancel()

    async def bot_check(self, ctx):
        if is_owner(ctx):
            return True
        if self.db.user(ctx.author.id, "guard.blacklisted"):
            return False
        if ctx.guild and self.db.cfg(ctx.guild.id, "guard.blacklisted"):
            return False
        if ctx.guild:
            if ctx.channel.id in (self.db.cfg(ctx.guild.id, "guard.ignore_channels", []) or []):
                if not is_admin(ctx):
                    return False
            if ctx.author.id in (self.db.cfg(ctx.guild.id, "guard.ignore_users", []) or []):
                return False
            locked = self.db.cfg(ctx.guild.id, "guard.locked", []) or []
            if ctx.command and ctx.command.qualified_name.split()[0] in locked and not is_admin(ctx):
                return False
        return True

    async def _admin(self, ctx):
        if not is_admin(ctx) and not is_owner(ctx):
            await send_card(ctx, "🔒 Permission", "You need **Manage Server** for this.",
                            ephemeral=True)
            return False
        return True

    async def _owner(self, ctx):
        if not is_owner(ctx):
            await send_card(ctx, "🔒 Permission", "Bot owner only.", ephemeral=True)
            return False
        return True

    # ---------- confessions ----------
    @commands.hybrid_group(name="confession", description="Anonymous confessions")
    async def conf(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.conf_config(ctx)

    @conf.command(name="setup", description="Set up confessions channel")
    async def conf_setup(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        self.db.set_cfg(ctx.guild.id, "conf.channel", channel.id)
        self.db.set_cfg(ctx.guild.id, "conf.enabled", True)
        await send_card(ctx, "🤫 Confessions", "Confessions will post in " + channel.mention + ".")

    @conf.command(name="channel", description="Change confessions channel")
    async def conf_channel(self, ctx, channel: discord.TextChannel):
        await self.conf_setup(ctx, channel)

    @conf.command(name="config", description="View confession settings")
    async def conf_config(self, ctx):
        ch = self.db.cfg(ctx.guild.id, "conf.channel") if ctx.guild else None
        await send_card(ctx, "🤫 Confessions", "Enabled: **" +
                        str(bool(ctx.guild and self.db.cfg(ctx.guild.id, "conf.enabled", True))) +
                        "**\nChannel: " + ("<#" + str(ch) + ">" if ch else "not set"))

    @conf.command(name="enable", description="Enable confessions")
    async def conf_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "conf.enabled", True)
            await send_card(ctx, "🤫 Confessions", "Enabled.")

    @conf.command(name="disable", description="Disable confessions")
    async def conf_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "conf.enabled", False)
            await send_card(ctx, "🤫 Confessions", "Disabled.")

    @conf.command(name="send", description="Send an anonymous confession")
    async def conf_send(self, ctx, *, text: str):
        if not ctx.guild or not self.db.cfg(ctx.guild.id, "conf.enabled", True):
            await send_card(ctx, "🤫 Confessions", "Confessions are off here.", ephemeral=True)
            return
        ch_id = self.db.cfg(ctx.guild.id, "conf.channel")
        channel = ctx.guild.get_channel(ch_id) if ch_id else None
        if not channel:
            await send_card(ctx, "🤫 Confessions", "No confession channel set. Ask staff to run setup.",
                            ephemeral=True)
            return
        num = int(self.db.incr("guild", ctx.guild.id, "conf.count", 1))
        self.db.add_item("guild", ctx.guild.id, "confession",
                         {"num": num, "author": ctx.author.id, "text": text[:1000]})
        from core.utils import Card
        await channel.send(view=Card("🤫 Confession #" + str(num), text[:1500],
                                     footer="Anonymous confession"))
        await send_card(ctx, "🤫 Confessions", "Your confession #" + str(num) + " was posted anonymously.",
                        ephemeral=True)

    @conf.command(name="reply", description="Reply anonymously to a confession")
    async def conf_reply(self, ctx, number: int, *, text: str):
        ch_id = self.db.cfg(ctx.guild.id, "conf.channel") if ctx.guild else None
        channel = ctx.guild.get_channel(ch_id) if ch_id else None
        if not channel:
            await send_card(ctx, "🤫 Confessions", "No confession channel set.", ephemeral=True)
            return
        from core.utils import Card
        await channel.send(view=Card("🤫 Reply to confession #" + str(number), text[:1500],
                                     footer="Anonymous reply"))
        await send_card(ctx, "🤫 Confessions", "Reply posted anonymously.", ephemeral=True)

    # ---------- birthdays ----------
    @commands.hybrid_group(name="birthday", description="Birthday announcements")
    async def bday(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.bday_upcoming(ctx)

    @bday.command(name="set", description="Set your birthday DD-MM")
    async def bday_set(self, ctx, date: str):
        m = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})", date.strip())
        if not m or not (1 <= int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12):
            await send_card(ctx, "🎂 Birthday", "Use format `DD-MM`, like `25-12`.", ephemeral=True)
            return
        value = m.group(1).zfill(2) + "-" + m.group(2).zfill(2)
        self.db.set_user(ctx.author.id, "birthday", value)
        await send_card(ctx, "🎂 Birthday", "Your birthday is set to **" + value + "**.")

    @bday.command(name="remove", description="Remove your birthday")
    async def bday_remove(self, ctx):
        self.db.delete("user", ctx.author.id, "birthday")
        await send_card(ctx, "🎂 Birthday", "Birthday removed.")

    @bday.command(name="list", description="List member birthdays")
    async def bday_list(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🎂 Birthdays", "Use this in a server.")
            return
        lines = []
        for member in ctx.guild.members:
            value = self.db.user(member.id, "birthday")
            if value:
                lines.append("**" + value + "** — " + member.mention)
        await send_card(ctx, "🎂 Birthdays", "\n".join(sorted(lines)[:30]) or "No birthdays set.")

    @bday.command(name="upcoming", description="Upcoming birthdays")
    async def bday_upcoming(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🎂 Birthdays", "Use this in a server.")
            return
        today = datetime.now(timezone.utc)
        rows = []
        for member in ctx.guild.members:
            value = self.db.user(member.id, "birthday")
            if not value:
                continue
            day, month = map(int, value.split("-"))
            when = datetime(today.year, month, min(day, 28), tzinfo=timezone.utc)
            if when < today:
                when = datetime(today.year + 1, month, min(day, 28), tzinfo=timezone.utc)
            rows.append(((when - today).days, value, member.mention))
        rows.sort()
        lines = ["in **" + str(d) + "d** (" + v + ") — " + m for d, v, m in rows[:15]]
        await send_card(ctx, "🎂 Upcoming birthdays", "\n".join(lines) or "No birthdays set.")

    @bday.command(name="setup", description="Set birthday announcement channel")
    async def bday_setup(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        self.db.set_cfg(ctx.guild.id, "bday.channel", channel.id)
        self.db.set_cfg(ctx.guild.id, "bday.enabled", True)
        await send_card(ctx, "🎂 Birthdays", "Announcements will post in " + channel.mention + ".")

    @bday.command(name="config", description="View birthday settings")
    async def bday_config(self, ctx):
        ch = self.db.cfg(ctx.guild.id, "bday.channel") if ctx.guild else None
        await send_card(ctx, "🎂 Birthdays", "Channel: " + ("<#" + str(ch) + ">" if ch else "not set"))

    @bday.command(name="enable", description="Enable birthday announcements")
    async def bday_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "bday.enabled", True)
            await send_card(ctx, "🎂 Birthdays", "Enabled.")

    @bday.command(name="disable", description="Disable birthday announcements")
    async def bday_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "bday.enabled", False)
            await send_card(ctx, "🎂 Birthdays", "Disabled.")

    @tasks.loop(hours=1)
    async def birthday_loop(self):
        today = datetime.now(timezone.utc).strftime("%d-%m")
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        for guild in self.bot.guilds:
            if not self.db.cfg(guild.id, "bday.enabled", True):
                continue
            ch_id = self.db.cfg(guild.id, "bday.channel")
            channel = guild.get_channel(ch_id) if ch_id else None
            if not channel:
                continue
            for member in guild.members:
                if self.db.user(member.id, "birthday") != today:
                    continue
                key = "bday.sent." + stamp + "." + str(member.id)
                if self.db.cfg(guild.id, key):
                    continue
                self.db.set_cfg(guild.id, key, True)
                try:
                    await channel.send(swap("🎂 Happy birthday ") + member.mention + "!")
                except discord.Forbidden:
                    pass

    @birthday_loop.before_loop
    async def _bday_wait(self):
        await self.bot.wait_until_ready()

    # ---------- counters ----------
    def counter_value(self, guild, kind):
        if kind == "members":
            return guild.member_count or len(guild.members)
        if kind == "bots":
            return sum(1 for m in guild.members if m.bot)
        if kind == "humans":
            return sum(1 for m in guild.members if not m.bot)
        if kind == "boosts":
            return guild.premium_subscription_count or 0
        if kind == "channels":
            return len(guild.channels)
        if kind == "roles":
            return len(guild.roles)
        return 0

    async def refresh_counters(self, guild):
        counters = self.db.cfg(guild.id, "counter.list", []) or []
        for item in counters:
            channel = guild.get_channel(item["channel"])
            if not channel:
                continue
            name = item.get("label", item["kind"].title()) + ": " + str(
                self.counter_value(guild, item["kind"]))
            if channel.name != name[:100]:
                try:
                    await channel.edit(name=name[:100], reason="Counter update")
                except discord.Forbidden:
                    pass

    @commands.hybrid_group(name="counter", description="Server stat counter channels")
    async def counter(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.counter_list(ctx)

    @counter.command(name="setup", description="Create a member counter channel")
    async def counter_setup(self, ctx):
        if not await self._admin(ctx):
            return
        await self.counter_create(ctx, "members")

    @counter.command(name="create", description="Create a counter channel")
    async def counter_create(self, ctx, kind: str = "members"):
        if not await self._admin(ctx):
            return
        kind = kind.lower()
        if kind not in ("members", "bots", "humans", "boosts", "channels", "roles"):
            await send_card(ctx, "🔢 Counter", "Kinds: members, bots, humans, boosts, channels, roles.",
                            ephemeral=True)
            return
        if not self.db.cfg(ctx.guild.id, "counter.enabled", True):
            await send_card(ctx, "🔢 Counter", "Counters are disabled here.")
            return
        name = kind.title() + ": " + str(self.counter_value(ctx.guild, kind))
        try:
            channel = await ctx.guild.create_voice_channel(name, reason="Stat counter")
        except discord.Forbidden:
            await send_card(ctx, "🔢 Counter", "I need Manage Channels permission.")
            return
        counters = self.db.cfg(ctx.guild.id, "counter.list", []) or []
        counters.append({"kind": kind, "channel": channel.id, "label": kind.title()})
        self.db.set_cfg(ctx.guild.id, "counter.list", counters)
        await send_card(ctx, "🔢 Counter", "Created counter **" + name + "**.")

    @counter.command(name="list", description="List counter channels")
    async def counter_list(self, ctx):
        counters = self.db.cfg(ctx.guild.id, "counter.list", []) or [] if ctx.guild else []
        lines = ["**" + c["kind"] + "** — <#" + str(c["channel"]) + "> = " +
                 str(self.counter_value(ctx.guild, c["kind"])) for c in counters]
        await send_card(ctx, "🔢 Counters", "\n".join(lines) or "No counters. Run `,counter setup`.")

    @counter.command(name="delete", description="Delete a counter by kind")
    async def counter_delete(self, ctx, kind: str):
        if not await self._admin(ctx):
            return
        counters = self.db.cfg(ctx.guild.id, "counter.list", []) or []
        keep = []
        for item in counters:
            if item["kind"] == kind.lower():
                channel = ctx.guild.get_channel(item["channel"])
                if channel:
                    try:
                        await channel.delete(reason="Counter removed")
                    except discord.Forbidden:
                        pass
            else:
                keep.append(item)
        self.db.set_cfg(ctx.guild.id, "counter.list", keep)
        await send_card(ctx, "🔢 Counter", "Removed **" + kind.lower() + "** counter.")

    @counter.command(name="update", description="Refresh counter channels now")
    async def counter_update(self, ctx):
        if ctx.guild:
            await self.refresh_counters(ctx.guild)
        await send_card(ctx, "🔢 Counter", "Counters refreshed.")

    @counter.command(name="enable", description="Enable counters")
    async def counter_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "counter.enabled", True)
            await send_card(ctx, "🔢 Counter", "Enabled.")

    @counter.command(name="disable", description="Disable counters")
    async def counter_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "counter.enabled", False)
            await send_card(ctx, "🔢 Counter", "Disabled.")

    @commands.Cog.listener()
    async def on_member_join(self, member):
        await self.refresh_counters(member.guild)
        # boost message handled in on_member_update; vanity check on join
        await self._vanity_check(member)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        await self.refresh_counters(member.guild)

    # ---------- verify ----------
    @commands.hybrid_group(name="verify", description="Button verification system")
    async def verify(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.verify_config(ctx)

    @verify.command(name="setup", description="Set verification role and channel")
    async def verify_setup(self, ctx, role: discord.Role, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        self.db.set_cfg(ctx.guild.id, "verify.role", role.id)
        self.db.set_cfg(ctx.guild.id, "verify.channel", channel.id)
        self.db.set_cfg(ctx.guild.id, "verify.enabled", True)
        await send_card(ctx, "✅ Verify", "Role " + role.mention + " will be given in " +
                        channel.mention + ". Post the panel with `,verify panel`.")

    @verify.command(name="panel", description="Post the verify button panel")
    async def verify_panel(self, ctx):
        if not await self._admin(ctx):
            return
        ch_id = self.db.cfg(ctx.guild.id, "verify.channel")
        channel = ctx.guild.get_channel(ch_id) if ch_id else ctx.channel
        from core.utils import Card
        await channel.send(view=Card("✅ Verification",
                                     "Click the button below to verify and access the server.",
                                     extra_items=[discord.ui.ActionRow(
                                         discord.ui.Button(label="Verify",
                                                           style=discord.ButtonStyle.success,
                                                           custom_id="blight:verify"))]))
        await send_card(ctx, "✅ Verify", "Panel posted in " + channel.mention + ".", ephemeral=True)

    @verify.command(name="role", description="Set verification role")
    async def verify_role(self, ctx, role: discord.Role):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "verify.role", role.id)
            await send_card(ctx, "✅ Verify", "Role set to " + role.mention + ".")

    @verify.command(name="channel", description="Set verification channel")
    async def verify_channel(self, ctx, channel: discord.TextChannel):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "verify.channel", channel.id)
            await send_card(ctx, "✅ Verify", "Channel set to " + channel.mention + ".")

    @verify.command(name="config", description="View verification settings")
    async def verify_config(self, ctx):
        role = self.db.cfg(ctx.guild.id, "verify.role") if ctx.guild else None
        ch = self.db.cfg(ctx.guild.id, "verify.channel") if ctx.guild else None
        await send_card(ctx, "✅ Verify", "Role: " + ("<@&" + str(role) + ">" if role else "not set") +
                        "\nChannel: " + ("<#" + str(ch) + ">" if ch else "not set"))

    @verify.command(name="enable", description="Enable verification")
    async def verify_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "verify.enabled", True)
            await send_card(ctx, "✅ Verify", "Enabled.")

    @verify.command(name="disable", description="Disable verification")
    async def verify_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "verify.enabled", False)
            await send_card(ctx, "✅ Verify", "Disabled.")

    # ---------- boost message ----------
    @commands.hybrid_group(name="boost", description="Server boost thank-you messages")
    async def boost(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.boost_config(ctx)

    @boost.command(name="setup", description="Set boost message channel")
    async def boost_setup(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        self.db.set_cfg(ctx.guild.id, "boost.channel", channel.id)
        self.db.set_cfg(ctx.guild.id, "boost.enabled", True)
        await send_card(ctx, "💎 Boost", "Boost messages will post in " + channel.mention + ".")

    @boost.command(name="channel", description="Change boost message channel")
    async def boost_channel(self, ctx, channel: discord.TextChannel):
        await self.boost_setup(ctx, channel)

    @boost.command(name="message", description="Set boost message text")
    async def boost_message(self, ctx, *, text: str):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "boost.message", text[:500])
            await send_card(ctx, "💎 Boost", "Message saved. Use {user} and {server} placeholders.")

    @boost.command(name="config", description="View boost settings")
    async def boost_config(self, ctx):
        ch = self.db.cfg(ctx.guild.id, "boost.channel") if ctx.guild else None
        await send_card(ctx, "💎 Boost", "Channel: " + ("<#" + str(ch) + ">" if ch else "not set") +
                        "\nMessage: " + (self.db.cfg(ctx.guild.id, "boost.message") or
                                          "Thank you {user} for boosting {server}!") if ctx.guild else "Use in a server.")

    @boost.command(name="test", description="Test the boost message")
    async def boost_test(self, ctx):
        await self._send_boost(ctx.guild, ctx.author)
        await send_card(ctx, "💎 Boost", "Test sent.", ephemeral=True)

    @boost.command(name="enable", description="Enable boost messages")
    async def boost_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "boost.enabled", True)
            await send_card(ctx, "💎 Boost", "Enabled.")

    @boost.command(name="disable", description="Disable boost messages")
    async def boost_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "boost.enabled", False)
            await send_card(ctx, "💎 Boost", "Disabled.")

    async def _send_boost(self, guild, member):
        if not guild or not self.db.cfg(guild.id, "boost.enabled", True):
            return
        ch_id = self.db.cfg(guild.id, "boost.channel")
        channel = guild.get_channel(ch_id) if ch_id else guild.system_channel
        if not channel:
            return
        text = self.db.cfg(guild.id, "boost.message") or "💎 Thank you {user} for boosting {server}!"
        text = text.replace("{user}", member.mention).replace("{server}", guild.name)
        try:
            await channel.send(text[:1000])
        except discord.Forbidden:
            pass

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if not before.premium_since and after.premium_since:
            await self._send_boost(after.guild, after)
        await self._vanity_check(after)

    # ---------- bump reminder ----------
    @commands.hybrid_group(name="bump", description="Bump reminder system")
    async def bump(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.bump_config(ctx)

    @bump.command(name="setup", description="Set bump reminder channel")
    async def bump_setup(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        self.db.set_cfg(ctx.guild.id, "bump.channel", channel.id)
        self.db.set_cfg(ctx.guild.id, "bump.enabled", True)
        await send_card(ctx, "⏰ Bump", "Reminders will post in " + channel.mention +
                        " every 2 hours. Mark a bump with `,bump done`.")

    @bump.command(name="config", description="View bump reminder settings")
    async def bump_config(self, ctx):
        ch = self.db.cfg(ctx.guild.id, "bump.channel") if ctx.guild else None
        last = self.db.cfg(ctx.guild.id, "bump.last", 0) if ctx.guild else 0
        await send_card(ctx, "⏰ Bump", "Channel: " + ("<#" + str(ch) + ">" if ch else "not set") +
                        "\nLast bump: " + ("<t:" + str(int(last)) + ":R>" if last else "never"))

    @bump.command(name="channel", description="Change bump reminder channel")
    async def bump_channel(self, ctx, channel: discord.TextChannel):
        await self.bump_setup(ctx, channel)

    @bump.command(name="role", description="Role to ping for bump reminders")
    async def bump_role(self, ctx, role: discord.Role = None):
        if not await self._admin(ctx):
            return
        self.db.set_cfg(ctx.guild.id, "bump.role", role.id if role else None)
        await send_card(ctx, "⏰ Bump", "Reminder role: " + (role.mention if role else "none"))

    @bump.command(name="done", description="Mark server as bumped now")
    async def bump_done(self, ctx):
        self.db.set_cfg(ctx.guild.id, "bump.last", time.time())
        await send_card(ctx, "⏰ Bump", "Marked as bumped. Reminder in 2 hours.")

    @bump.command(name="enable", description="Enable bump reminders")
    async def bump_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "bump.enabled", True)
            await send_card(ctx, "⏰ Bump", "Enabled.")

    @bump.command(name="disable", description="Disable bump reminders")
    async def bump_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "bump.enabled", False)
            await send_card(ctx, "⏰ Bump", "Disabled.")

    @tasks.loop(minutes=10)
    async def bump_loop(self):
        for guild in self.bot.guilds:
            if not self.db.cfg(guild.id, "bump.enabled"):
                continue
            last = self.db.cfg(guild.id, "bump.last", 0) or 0
            if time.time() - last < 7200:
                continue
            ch_id = self.db.cfg(guild.id, "bump.channel")
            channel = guild.get_channel(ch_id) if ch_id else None
            if not channel:
                continue
            self.db.set_cfg(guild.id, "bump.last", time.time())
            role_id = self.db.cfg(guild.id, "bump.role")
            ping = "<@&" + str(role_id) + "> " if role_id else ""
            try:
                await channel.send(ping + swap("⏰ Time to bump the server again!"))
            except discord.Forbidden:
                pass

    @bump_loop.before_loop
    async def _bump_wait(self):
        await self.bot.wait_until_ready()

    # ---------- social feeds ----------
    @commands.hybrid_group(name="socialfeed", description="Social media post notifications")
    async def feed(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.feed_list(ctx)

    @feed.command(name="add", description="Add a feed: youtube channel id or rss url")
    async def feed_add(self, ctx, platform: str, handle: str, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        feeds = self.db.cfg(ctx.guild.id, "feed.list", []) or []
        feeds.append({"platform": platform.lower(), "handle": handle[:200],
                      "channel": channel.id})
        self.db.set_cfg(ctx.guild.id, "feed.list", feeds)
        self.db.set_cfg(ctx.guild.id, "feed.enabled", True)
        await send_card(ctx, "📡 Social feed", "Added **" + platform.lower() + " / " + handle +
                        "** → " + channel.mention +
                        ". YouTube channel IDs and RSS URLs are polled automatically.")

    @feed.command(name="remove", description="Remove a feed by number")
    async def feed_remove(self, ctx, number: int):
        if not await self._admin(ctx):
            return
        feeds = self.db.cfg(ctx.guild.id, "feed.list", []) or []
        if 1 <= number <= len(feeds):
            removed = feeds.pop(number - 1)
            self.db.set_cfg(ctx.guild.id, "feed.list", feeds)
            await send_card(ctx, "📡 Social feed", "Removed " + removed["platform"] + " / " + removed["handle"] + ".")
        else:
            await send_card(ctx, "📡 Social feed", "No feed with that number.", ephemeral=True)

    @feed.command(name="list", description="List social feeds")
    async def feed_list(self, ctx):
        feeds = self.db.cfg(ctx.guild.id, "feed.list", []) or [] if ctx.guild else []
        lines = [str(i) + ". **" + f["platform"] + "** / " + f["handle"] +
                 " → <#" + str(f["channel"]) + ">" for i, f in enumerate(feeds, 1)]
        await send_card(ctx, "📡 Social feeds", "\n".join(lines) or "No feeds added.")

    @feed.command(name="test", description="Send a test feed notification")
    async def feed_test(self, ctx):
        feeds = self.db.cfg(ctx.guild.id, "feed.list", []) or []
        if not feeds:
            await send_card(ctx, "📡 Social feed", "Add a feed first.", ephemeral=True)
            return
        channel = ctx.guild.get_channel(feeds[0]["channel"]) or ctx.channel
        await channel.send(swap("📡 Test notification for **") + feeds[0]["platform"] +
                           " / " + feeds[0]["handle"] + "**.")
        await send_card(ctx, "📡 Social feed", "Test sent.", ephemeral=True)

    @feed.command(name="enable", description="Enable social feeds")
    async def feed_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "feed.enabled", True)
            await send_card(ctx, "📡 Social feed", "Enabled.")

    @feed.command(name="disable", description="Disable social feeds")
    async def feed_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "feed.enabled", False)
            await send_card(ctx, "📡 Social feed", "Disabled.")

    @tasks.loop(minutes=15)
    async def feed_loop(self):
        for guild in self.bot.guilds:
            if not self.db.cfg(guild.id, "feed.enabled", True):
                continue
            for feed in self.db.cfg(guild.id, "feed.list", []) or []:
                url = None
                if feed["platform"] == "youtube":
                    url = ("https://www.youtube.com/feeds/videos.xml?channel_id=" +
                           quote(feed["handle"]))
                elif feed["handle"].startswith("http"):
                    url = feed["handle"]
                if not url:
                    continue
                text = await fetch_text(url)
                if not text:
                    continue
                links = re.findall(r"<link[^>]+href=\"(https?://[^\"]+)\"", text)
                titles = re.findall(r"<title>([^<]+)</title>", text)
                if not links:
                    continue
                latest = links[1] if len(links) > 1 else links[0]
                key = str(guild.id) + ":" + feed["platform"] + ":" + feed["handle"]
                if self._feed_seen.get(key) == latest:
                    continue
                first = key not in self._feed_seen
                self._feed_seen[key] = latest
                if first:
                    continue
                channel = guild.get_channel(feed["channel"])
                if channel:
                    title = titles[1] if len(titles) > 1 else "New post"
                    try:
                        await channel.send(swap("📡 **") + title[:200] + "**\n" + latest)
                    except discord.Forbidden:
                        pass

    @feed_loop.before_loop
    async def _feed_wait(self):
        await self.bot.wait_until_ready()

    # ---------- vanity ----------
    async def _vanity_check(self, member):
        guild = member.guild
        if not self.db.cfg(guild.id, "vanity.enabled"):
            return
        role_id = self.db.cfg(guild.id, "vanity.role")
        text = (self.db.cfg(guild.id, "vanity.text") or "").lower()
        role = guild.get_role(role_id) if role_id else None
        if not role or not text:
            return
        status = ""
        for activity in member.activities or []:
            status += " " + str(getattr(activity, "name", "") or "")
            status += " " + str(getattr(activity, "state", "") or "")
        try:
            if text in status.lower() and role not in member.roles:
                await member.add_roles(role, reason="Vanity status")
            elif text not in status.lower() and role in member.roles:
                await member.remove_roles(role, reason="Vanity status removed")
        except discord.Forbidden:
            pass

    @commands.Cog.listener()
    async def on_presence_update(self, before, after):
        if isinstance(after, discord.Member):
            await self._vanity_check(after)

    @commands.hybrid_group(name="vanity", description="Vanity status role system")
    async def vanity(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.vanity_config(ctx)

    @vanity.command(name="setup", description="Set vanity role and status text")
    async def vanity_setup(self, ctx, role: discord.Role, *, text: str):
        if not await self._admin(ctx):
            return
        self.db.set_cfg(ctx.guild.id, "vanity.role", role.id)
        self.db.set_cfg(ctx.guild.id, "vanity.text", text[:100])
        self.db.set_cfg(ctx.guild.id, "vanity.enabled", True)
        await send_card(ctx, "✨ Vanity", "Members with **" + text + "** in their status get " +
                        role.mention + ".")

    @vanity.command(name="role", description="Set vanity role")
    async def vanity_role(self, ctx, role: discord.Role):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "vanity.role", role.id)
            await send_card(ctx, "✨ Vanity", "Role set to " + role.mention + ".")

    @vanity.command(name="text", description="Set vanity status text")
    async def vanity_text(self, ctx, *, text: str):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "vanity.text", text[:100])
            await send_card(ctx, "✨ Vanity", "Status text: **" + text + "**")

    @vanity.command(name="config", description="View vanity settings")
    async def vanity_config(self, ctx):
        role = self.db.cfg(ctx.guild.id, "vanity.role") if ctx.guild else None
        await send_card(ctx, "✨ Vanity", "Role: " + ("<@&" + str(role) + ">" if role else "not set") +
                        "\nText: " + (self.db.cfg(ctx.guild.id, "vanity.text") or "not set") if ctx.guild
                        else "Use in a server.")

    @vanity.command(name="status", description="Check your vanity status")
    async def vanity_status(self, ctx):
        role_id = self.db.cfg(ctx.guild.id, "vanity.role") if ctx.guild else None
        has = bool(role_id and ctx.guild and ctx.author.get_role(role_id))
        await send_card(ctx, "✨ Vanity", "You " + ("have" if has else "do not have") + " the vanity role.")

    @vanity.command(name="enable", description="Enable vanity roles")
    async def vanity_enable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "vanity.enabled", True)
            await send_card(ctx, "✨ Vanity", "Enabled.")

    @vanity.command(name="disable", description="Disable vanity roles")
    async def vanity_disable(self, ctx):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "vanity.enabled", False)
            await send_card(ctx, "✨ Vanity", "Disabled.")

    # ---------- jail ----------
    @commands.hybrid_group(name="jail", description="Jail system for members")
    async def jail(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.jail_jailed(ctx)

    @jail.command(name="setup", description="Set up jail role and channel")
    async def jail_setup(self, ctx):
        if not await self._admin(ctx):
            return
        guild = ctx.guild
        role = guild.get_role(self.db.cfg(guild.id, "jail.role") or 0)
        if not role:
            try:
                role = await guild.create_role(name="Jailed", reason="Jail setup")
            except discord.Forbidden:
                await send_card(ctx, "🔒 Jail", "I need Manage Roles permission.")
                return
        channel = guild.get_channel(self.db.cfg(guild.id, "jail.channel") or 0)
        if not channel:
            overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
                          role: discord.PermissionOverwrite(view_channel=True, send_messages=True),
                          guild.me: discord.PermissionOverwrite(view_channel=True)}
            try:
                channel = await guild.create_text_channel("jail", overwrites=overwrites,
                                                          reason="Jail setup")
            except discord.Forbidden:
                await send_card(ctx, "🔒 Jail", "I need Manage Channels permission.")
                return
        self.db.set_cfg(guild.id, "jail.role", role.id)
        self.db.set_cfg(guild.id, "jail.channel", channel.id)
        self.db.set_cfg(guild.id, "jail.enabled", True)
        await send_card(ctx, "🔒 Jail", "Jail ready: role " + role.mention +
                        ", channel " + channel.mention + ". Move the Jailed role high and "
                        "deny it in other channels for full effect.")

    @jail.command(name="config", description="View jail settings")
    async def jail_config(self, ctx):
        role = self.db.cfg(ctx.guild.id, "jail.role") if ctx.guild else None
        ch = self.db.cfg(ctx.guild.id, "jail.channel") if ctx.guild else None
        await send_card(ctx, "🔒 Jail", "Role: " + ("<@&" + str(role) + ">" if role else "not set") +
                        "\nChannel: " + ("<#" + str(ch) + ">" if ch else "not set"))

    @jail.command(name="put", description="Put a member in jail")
    async def jail_put(self, ctx, member: discord.Member, *, reason: str = ""):
        if not await self._admin(ctx):
            return
        role = ctx.guild.get_role(self.db.cfg(ctx.guild.id, "jail.role") or 0)
        if not role:
            await send_card(ctx, "🔒 Jail", "Run `,jail setup` first.", ephemeral=True)
            return
        saved = [r.id for r in member.roles if r != ctx.guild.default_role]
        self.db.set_cfg(ctx.guild.id, "jail.saved." + str(member.id), saved)
        try:
            await member.edit(roles=[role], reason="Jailed: " + reason)
        except discord.Forbidden:
            await send_card(ctx, "🔒 Jail", "I cannot edit that member. Check role order.")
            return
        await send_card(ctx, "🔒 Jail", member.mention + " was jailed. " + reason)

    @jail.command(name="release", description="Release a member from jail")
    async def jail_release(self, ctx, member: discord.Member):
        if not await self._admin(ctx):
            return
        saved = self.db.cfg(ctx.guild.id, "jail.saved." + str(member.id), []) or []
        roles = [ctx.guild.get_role(r) for r in saved]
        roles = [r for r in roles if r]
        try:
            await member.edit(roles=roles, reason="Released from jail")
        except discord.Forbidden:
            await send_card(ctx, "🔒 Jail", "I cannot edit that member. Check role order.")
            return
        self.db.delete("guild", ctx.guild.id, "jail.saved." + str(member.id))
        await send_card(ctx, "🔒 Jail", member.mention + " was released.")

    @jail.command(name="jailed", description="List jailed members")
    async def jail_jailed(self, ctx):
        role = ctx.guild.get_role(self.db.cfg(ctx.guild.id, "jail.role") or 0) if ctx.guild else None
        members = role.members if role else []
        await send_card(ctx, "🔒 Jailed", "\n".join(m.mention for m in members) or "Nobody is jailed.")

    @jail.command(name="role", description="Set jail role")
    async def jail_role(self, ctx, role: discord.Role):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "jail.role", role.id)
            await send_card(ctx, "🔒 Jail", "Role set to " + role.mention + ".")

    @jail.command(name="channel", description="Set jail channel")
    async def jail_channel(self, ctx, channel: discord.TextChannel):
        if await self._admin(ctx):
            self.db.set_cfg(ctx.guild.id, "jail.channel", channel.id)
            await send_card(ctx, "🔒 Jail", "Channel set to " + channel.mention + ".")

    # ---------- threads ----------
    @commands.hybrid_group(name="thread", description="Thread management")
    async def thread(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🧵 Thread", "Use lock, unlock, hide, unhide, archive or slowmode in a thread.")

    async def _thread(self, ctx):
        if not isinstance(ctx.channel, discord.Thread):
            await send_card(ctx, "🧵 Thread", "Use this inside a thread.", ephemeral=True)
            return None
        if not await self._admin(ctx) and ctx.channel.owner_id != ctx.author.id:
            return None
        return ctx.channel

    @thread.command(name="lock", description="Lock this thread")
    async def thread_lock(self, ctx):
        th = await self._thread(ctx)
        if th:
            await th.edit(locked=True, archived=False)
            await send_card(ctx, "🧵 Thread", "Thread locked.")

    @thread.command(name="unlock", description="Unlock this thread")
    async def thread_unlock(self, ctx):
        th = await self._thread(ctx)
        if th:
            await th.edit(locked=False, archived=False)
            await send_card(ctx, "🧵 Thread", "Thread unlocked.")

    @thread.command(name="hide", description="Archive and hide this thread")
    async def thread_hide(self, ctx):
        th = await self._thread(ctx)
        if th:
            await send_card(ctx, "🧵 Thread", "Thread archived.")
            await th.edit(archived=True)

    @thread.command(name="unhide", description="Unarchive this thread")
    async def thread_unhide(self, ctx):
        th = await self._thread(ctx)
        if th:
            await th.edit(archived=False)
            await send_card(ctx, "🧵 Thread", "Thread unarchived.")

    @thread.command(name="archive", description="Archive this thread")
    async def thread_archive(self, ctx):
        await self.thread_hide(ctx)

    @thread.command(name="slowmode", description="Set thread slowmode seconds")
    async def thread_slowmode(self, ctx, seconds: int = 0):
        th = await self._thread(ctx)
        if th:
            await th.edit(slowmode_delay=max(0, min(seconds, 21600)))
            await send_card(ctx, "🧵 Thread", "Slowmode set to **" + str(seconds) + "s**.")

    # ---------- guard ----------
    @commands.hybrid_group(name="guard", description="Command locks, ignores, blacklist, snapshots")
    async def guard(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.guard_locked(ctx)

    @guard.command(name="commandlock", description="Lock a command for non-admins")
    async def guard_lock(self, ctx, command: str):
        if not await self._admin(ctx):
            return
        locked = self.db.cfg(ctx.guild.id, "guard.locked", []) or []
        if command.lower() not in locked:
            locked.append(command.lower())
            self.db.set_cfg(ctx.guild.id, "guard.locked", locked)
        await send_card(ctx, "🛡️ Guard", "Command `" + command.lower() + "` locked for non-admins.")

    @guard.command(name="commandunlock", description="Unlock a command")
    async def guard_unlock(self, ctx, command: str):
        if not await self._admin(ctx):
            return
        locked = self.db.cfg(ctx.guild.id, "guard.locked", []) or []
        if command.lower() in locked:
            locked.remove(command.lower())
            self.db.set_cfg(ctx.guild.id, "guard.locked", locked)
        await send_card(ctx, "🛡️ Guard", "Command `" + command.lower() + "` unlocked.")

    @guard.command(name="locked", description="List locked commands")
    async def guard_locked(self, ctx):
        locked = self.db.cfg(ctx.guild.id, "guard.locked", []) or [] if ctx.guild else []
        await send_card(ctx, "🛡️ Guard", "Locked: " + (", ".join(locked) or "none"))

    @guard.command(name="ignorechannel", description="Ignore commands in a channel")
    async def guard_igch(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        rows = self.db.cfg(ctx.guild.id, "guard.ignore_channels", []) or []
        if channel.id not in rows:
            rows.append(channel.id)
            self.db.set_cfg(ctx.guild.id, "guard.ignore_channels", rows)
        await send_card(ctx, "🛡️ Guard", "Ignoring commands in " + channel.mention + " (admins exempt).")

    @guard.command(name="unignorechannel", description="Stop ignoring a channel")
    async def guard_unigch(self, ctx, channel: discord.TextChannel = None):
        if not await self._admin(ctx):
            return
        channel = channel or ctx.channel
        rows = self.db.cfg(ctx.guild.id, "guard.ignore_channels", []) or []
        if channel.id in rows:
            rows.remove(channel.id)
            self.db.set_cfg(ctx.guild.id, "guard.ignore_channels", rows)
        await send_card(ctx, "🛡️ Guard", "Commands work again in " + channel.mention + ".")

    @guard.command(name="ignoreuser", description="Ignore commands from a user")
    async def guard_iguser(self, ctx, user: discord.User):
        if not await self._admin(ctx):
            return
        rows = self.db.cfg(ctx.guild.id, "guard.ignore_users", []) or []
        if user.id not in rows:
            rows.append(user.id)
            self.db.set_cfg(ctx.guild.id, "guard.ignore_users", rows)
        await send_card(ctx, "🛡️ Guard", "Ignoring commands from " + str(user) + ".")

    @guard.command(name="unignoreuser", description="Stop ignoring a user")
    async def guard_uniguser(self, ctx, user: discord.User):
        if not await self._admin(ctx):
            return
        rows = self.db.cfg(ctx.guild.id, "guard.ignore_users", []) or []
        if user.id in rows:
            rows.remove(user.id)
            self.db.set_cfg(ctx.guild.id, "guard.ignore_users", rows)
        await send_card(ctx, "🛡️ Guard", "Commands from " + str(user) + " work again.")

    @guard.command(name="blacklist", description="Blacklist a user from the bot (owner)")
    async def guard_blacklist(self, ctx, user: discord.User):
        if not await self._owner(ctx):
            return
        self.db.set_user(user.id, "guard.blacklisted", True)
        await send_card(ctx, "🛡️ Guard", str(user) + " is blacklisted from the bot.")

    @guard.command(name="unblacklist", description="Remove a user from blacklist (owner)")
    async def guard_unblacklist(self, ctx, user: discord.User):
        if not await self._owner(ctx):
            return
        self.db.delete("user", user.id, "guard.blacklisted")
        await send_card(ctx, "🛡️ Guard", str(user) + " removed from blacklist.")

    @guard.command(name="blacklisted", description="Check if a user is blacklisted")
    async def guard_blacklisted(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "🛡️ Guard", str(user) + " is " +
                        ("blacklisted." if self.db.user(user.id, "guard.blacklisted") else "not blacklisted."))

    @guard.command(name="noprefixadd", description="Allow a user commands without prefix (owner)")
    async def guard_np_add(self, ctx, user: discord.User):
        if not await self._owner(ctx):
            return
        self.db.set_user(user.id, "guard.noprefix", True)
        await send_card(ctx, "🛡️ Guard", str(user) + " can now use commands without prefix.")

    @guard.command(name="noprefixremove", description="Remove no-prefix access (owner)")
    async def guard_np_remove(self, ctx, user: discord.User):
        if not await self._owner(ctx):
            return
        self.db.delete("user", user.id, "guard.noprefix")
        await send_card(ctx, "🛡️ Guard", str(user) + " no-prefix access removed.")

    @guard.command(name="noprefixlist", description="Check no-prefix access")
    async def guard_np_list(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "🛡️ Guard", str(user) + " no-prefix: **" +
                        str(bool(self.db.user(user.id, "guard.noprefix"))) + "**")

    @guard.command(name="dump", description="Export server lists as a file")
    async def guard_dump(self, ctx, kind: str = "roles"):
        if not await self._admin(ctx):
            return
        guild = ctx.guild
        data = {"roles": [r.name for r in guild.roles],
                "channels": [c.name for c in guild.channels],
                "emojis": [e.name for e in guild.emojis],
                "bots": [str(m) for m in guild.members if m.bot],
                "humans": [str(m) for m in guild.members if not m.bot]}
        if kind.lower() == "bans":
            data["bans"] = [str(b.user) async for b in guild.bans(limit=500)]
        rows = data.get(kind.lower())
        if rows is None:
            await send_card(ctx, "🛡️ Dump", "Kinds: roles, channels, emojis, bots, humans, bans.",
                            ephemeral=True)
            return
        file = discord.File(io.BytesIO(("\n".join(rows) or "empty").encode()),
                            filename="dump-" + kind.lower() + ".txt")
        await send_card(ctx, "🛡️ Dump", kind.title() + ": **" + str(len(rows)) + "** entries.",
                        file=file)

    @guard.command(name="snapshot", description="Save a server structure snapshot")
    async def guard_snapshot(self, ctx):
        if not await self._admin(ctx):
            return
        guild = ctx.guild
        snap = {"roles": [{"name": r.name, "color": r.color.value} for r in guild.roles
                          if r != guild.default_role],
                "channels": [{"name": c.name, "type": str(c.type)} for c in guild.channels],
                "ts": time.time()}
        item_id = self.db.add_item("guild", guild.id, "snapshot", snap)
        await send_card(ctx, "🛡️ Snapshot", "Snapshot **#" + str(item_id) + "** saved: " +
                        str(len(snap["roles"])) + " roles, " + str(len(snap["channels"])) + " channels.")

    @guard.command(name="snapshots", description="List server snapshots")
    async def guard_snapshots(self, ctx):
        rows = self.db.items("guild", ctx.guild.id, "snapshot", 10) if ctx.guild else []
        lines = ["**#" + str(i) + "** — " + str(len(d["roles"])) + " roles, " +
                 str(len(d["channels"])) + " channels" for i, d, _t in rows]
        await send_card(ctx, "🛡️ Snapshots", "\n".join(lines) or "No snapshots yet.")

    @guard.command(name="restoresnapshot", description="Recreate missing roles/channels from snapshot")
    async def guard_restore(self, ctx, number: int):
        if not await self._admin(ctx):
            return
        rows = [r for r in self.db.items("guild", ctx.guild.id, "snapshot", 50) if r[0] == number]
        if not rows:
            await send_card(ctx, "🛡️ Snapshot", "Snapshot not found.", ephemeral=True)
            return
        snap = rows[0][1]
        made_roles = made_channels = 0
        existing_roles = {r.name for r in ctx.guild.roles}
        for role in snap["roles"]:
            if role["name"] not in existing_roles:
                try:
                    await ctx.guild.create_role(name=role["name"],
                                                color=discord.Color(role["color"]),
                                                reason="Snapshot restore")
                    made_roles += 1
                except discord.Forbidden:
                    break
        existing_channels = {c.name for c in ctx.guild.channels}
        for channel in snap["channels"]:
            if channel["name"] not in existing_channels and channel["type"] == "text":
                try:
                    await ctx.guild.create_text_channel(channel["name"],
                                                        reason="Snapshot restore")
                    made_channels += 1
                except discord.Forbidden:
                    break
        await send_card(ctx, "🛡️ Snapshot", "Restored **" + str(made_roles) + "** roles and **" +
                        str(made_channels) + "** channels (missing ones only).")

    @guard.command(name="credits", description="View social credits")
    async def guard_credits(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "🛡️ Social credits", str(user.mention) + " has **" +
                        str(int(self.db.count("user", user.id, "social.credits"))) + "** credits.")

    @guard.command(name="givecredits", description="Give or take social credits (admin)")
    async def guard_givecredits(self, ctx, user: discord.User, amount: int):
        if not await self._admin(ctx):
            return
        total = int(self.db.incr("user", user.id, "social.credits", amount))
        await send_card(ctx, "🛡️ Social credits", str(user.mention) + " now has **" +
                        str(total) + "** credits.")

    @guard.command(name="permguard", description="Audit dangerous permissions")
    async def guard_permguard(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🛡️ PermGuard", "Use in a server.")
            return
        risky = []
        for role in ctx.guild.roles:
            perms = role.permissions
            flags = [name for name in ("administrator", "manage_guild", "manage_roles",
                                       "manage_channels", "ban_members", "mention_everyone")
                     if getattr(perms, name)]
            if flags and role != ctx.guild.default_role:
                risky.append(role.mention + " — " + ", ".join(flags))
        await send_card(ctx, "🛡️ PermGuard", "\n".join(risky[:20]) or "No risky roles found.")

    # ---------- identity ----------
    @commands.hybrid_group(name="identity", description="Bot and server profile customization")
    async def identity(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🎨 Identity", "Use server or bot subcommands.")

    @identity.group(name="server", description="Bot profile in this server")
    async def id_server(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🎨 Identity", "Use name, avatar, banner, bio or reset.")

    @id_server.command(name="name", description="Set bot nickname in this server")
    async def id_server_name(self, ctx, *, name: str = ""):
        if not await self._admin(ctx):
            return
        try:
            await ctx.guild.me.edit(nick=name[:32] or None)
            await send_card(ctx, "🎨 Identity", "Bot nickname updated.")
        except discord.Forbidden:
            await send_card(ctx, "🎨 Identity", "I cannot change my nickname here.")

    @id_server.command(name="avatar", description="Set bot avatar in this server from image url")
    async def id_server_avatar(self, ctx, url: str):
        if not await self._admin(ctx):
            return
        data = await self._image_bytes(url)
        if not data:
            await send_card(ctx, "🎨 Identity", "Could not fetch that image.", ephemeral=True)
            return
        try:
            await ctx.guild.me.edit(avatar=data)
            await send_card(ctx, "🎨 Identity", "Server avatar updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_server.command(name="banner", description="Set bot banner in this server from image url")
    async def id_server_banner(self, ctx, url: str):
        if not await self._admin(ctx):
            return
        data = await self._image_bytes(url)
        if not data:
            await send_card(ctx, "🎨 Identity", "Could not fetch that image.", ephemeral=True)
            return
        try:
            await ctx.guild.me.edit(banner=data)
            await send_card(ctx, "🎨 Identity", "Server banner updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_server.command(name="bio", description="Set bot bio in this server")
    async def id_server_bio(self, ctx, *, text: str):
        if not await self._admin(ctx):
            return
        try:
            await ctx.guild.me.edit(bio=text[:190])
            await send_card(ctx, "🎨 Identity", "Server bio updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_server.command(name="reset", description="Reset bot profile in this server")
    async def id_server_reset(self, ctx):
        if not await self._admin(ctx):
            return
        try:
            await ctx.guild.me.edit(nick=None, avatar=None, banner=None, bio=None)
            await send_card(ctx, "🎨 Identity", "Server profile reset.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @identity.group(name="bot", description="Global bot profile (owner)")
    async def id_bot(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🎨 Identity", "Use name, avatar, banner or bio.")

    async def _image_bytes(self, url):
        if not safe_url(url):
            return None
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as s:
                async with s.get(url) as r:
                    if r.status >= 400:
                        return None
                    data = await r.content.read(8 * 1024 * 1024 + 1)
                    return data if len(data) <= 8 * 1024 * 1024 else None
        except Exception:
            return None

    @id_bot.command(name="name", description="Set global bot username (owner)")
    async def id_bot_name(self, ctx, *, name: str):
        if not await self._owner(ctx):
            return
        try:
            await self.bot.user.edit(username=name[:32])
            await send_card(ctx, "🎨 Identity", "Bot username updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_bot.command(name="avatar", description="Set global bot avatar from image url (owner)")
    async def id_bot_avatar(self, ctx, url: str):
        if not await self._owner(ctx):
            return
        data = await self._image_bytes(url)
        if not data:
            await send_card(ctx, "🎨 Identity", "Could not fetch that image.", ephemeral=True)
            return
        try:
            await self.bot.user.edit(avatar=data)
            await send_card(ctx, "🎨 Identity", "Bot avatar updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_bot.command(name="banner", description="Set global bot banner from image url (owner)")
    async def id_bot_banner(self, ctx, url: str):
        if not await self._owner(ctx):
            return
        data = await self._image_bytes(url)
        if not data:
            await send_card(ctx, "🎨 Identity", "Could not fetch that image.", ephemeral=True)
            return
        try:
            await self.bot.user.edit(banner=data)
            await send_card(ctx, "🎨 Identity", "Bot banner updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    @id_bot.command(name="bio", description="Set global bot bio (owner)")
    async def id_bot_bio(self, ctx, *, text: str):
        if not await self._owner(ctx):
            return
        try:
            await self.bot.user.edit(bio=text[:190])
            await send_card(ctx, "🎨 Identity", "Bot bio updated.")
        except Exception as exc:
            await send_card(ctx, "🎨 Identity", "Failed: " + str(exc)[:200])

    # ---------- extras: platform lookups + conversions + text ----------
    @commands.hybrid_group(name="extras", description="Platform lookups and text tools")
    async def extras(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🧩 Extras", "Try minecraft, pokemon, rot13, hash, reverse.")

    @extras.command(name="minecraft", description="Minecraft player lookup")
    async def ex_minecraft(self, ctx, name: str):
        data = await fetch_json("https://api.mojang.com/users/profiles/minecraft/" + quote(name))
        if data and data.get("id"):
            await send_card(ctx, "⛏️ Minecraft", "**" + data.get("name", name) + "**\nUUID: `" +
                            data["id"] + "`",
                            thumbnail="https://crafatar.com/avatars/" + data["id"])
        else:
            await send_card(ctx, "⛏️ Minecraft", "Player not found.")

    @extras.command(name="roblox", description="Roblox user lookup")
    async def ex_roblox(self, ctx, name: str):
        data = await fetch_json("https://users.roblox.com/v1/users/search?keyword=" +
                                quote(name) + "&limit=1")
        rows = (data or {}).get("data") or []
        if rows:
            user = rows[0]
            await send_card(ctx, "🎮 Roblox", "**" + user.get("displayName", "") + "** (@" +
                            user.get("name", "") + ")\nID: " + str(user.get("id")))
        else:
            await send_card(ctx, "🎮 Roblox", "User not found.")

    @extras.command(name="steam", description="Steam game search")
    async def ex_steam(self, ctx, *, name: str):
        data = await fetch_json("https://store.steampowered.com/api/storesearch/?term=" +
                                quote(name) + "&l=english&cc=US")
        rows = (data or {}).get("items") or []
        if rows:
            game = rows[0]
            price = (game.get("price") or {}).get("final", 0)
            await send_card(ctx, "🎮 Steam", "**" + game.get("name", name) + "**\nPrice: " +
                            ("$" + str(price / 100) if price else "free/unknown") +
                            "\nhttps://store.steampowered.com/app/" + str(game.get("id")))
        else:
            await send_card(ctx, "🎮 Steam", "Game not found.")

    @extras.command(name="npm", description="npm package lookup")
    async def ex_npm(self, ctx, name: str):
        data = await fetch_json("https://registry.npmjs.org/" + quote(name, safe="@/"))
        if data and data.get("name"):
            latest = (data.get("dist-tags") or {}).get("latest", "?")
            await send_card(ctx, "📦 npm", "**" + data["name"] + "** v" + latest + "\n" +
                            str(data.get("description") or "")[:300])
        else:
            await send_card(ctx, "📦 npm", "Package not found.")

    @extras.command(name="pypi", description="PyPI package lookup")
    async def ex_pypi(self, ctx, name: str):
        data = await fetch_json("https://pypi.org/pypi/" + quote(name) + "/json")
        info = (data or {}).get("info") or {}
        if info:
            await send_card(ctx, "🐍 PyPI", "**" + info.get("name", name) + "** v" +
                            str(info.get("version")) + "\n" + str(info.get("summary") or "")[:300])
        else:
            await send_card(ctx, "🐍 PyPI", "Package not found.")

    @extras.command(name="pokemon", description="Pokemon lookup")
    async def ex_pokemon(self, ctx, name: str):
        data = await fetch_json("https://pokeapi.co/api/v2/pokemon/" + quote(name.lower()))
        if data and data.get("name"):
            types = ", ".join(t["type"]["name"] for t in data.get("types", []))
            sprite = ((data.get("sprites") or {}).get("front_default"))
            await send_card(ctx, "⚡ Pokemon", "**" + data["name"].title() + "** #" +
                            str(data.get("id")) + "\nTypes: " + types +
                            "\nHeight: " + str(data.get("height")) +
                            " · Weight: " + str(data.get("weight")), thumbnail=sprite)
        else:
            await send_card(ctx, "⚡ Pokemon", "Pokemon not found.")

    @extras.command(name="anime", description="Anime lookup")
    async def ex_anime(self, ctx, *, name: str):
        data = await fetch_json("https://api.jikan.moe/v4/anime?q=" + quote(name) + "&limit=1")
        rows = (data or {}).get("data") or []
        if rows:
            anime = rows[0]
            image = (((anime.get("images") or {}).get("jpg") or {}).get("image_url"))
            await send_card(ctx, "🌸 Anime", "**" + str(anime.get("title")) + "**\nScore: " +
                            str(anime.get("score")) + " · Episodes: " +
                            str(anime.get("episodes")) + "\n" +
                            str(anime.get("synopsis") or "")[:400], thumbnail=image)
        else:
            await send_card(ctx, "🌸 Anime", "Anime not found.")

    @extras.command(name="manga", description="Manga lookup")
    async def ex_manga(self, ctx, *, name: str):
        data = await fetch_json("https://api.jikan.moe/v4/manga?q=" + quote(name) + "&limit=1")
        rows = (data or {}).get("data") or []
        if rows:
            manga = rows[0]
            image = (((manga.get("images") or {}).get("jpg") or {}).get("image_url"))
            await send_card(ctx, "📚 Manga", "**" + str(manga.get("title")) + "**\nScore: " +
                            str(manga.get("score")) + " · Chapters: " +
                            str(manga.get("chapters")) + "\n" +
                            str(manga.get("synopsis") or "")[:400], thumbnail=image)
        else:
            await send_card(ctx, "📚 Manga", "Manga not found.")

    @extras.command(name="chess", description="Chess.com player lookup")
    async def ex_chess(self, ctx, name: str):
        data = await fetch_json("https://api.chess.com/pub/player/" + quote(name.lower()))
        stats = await fetch_json("https://api.chess.com/pub/player/" +
                                 quote(name.lower()) + "/stats")
        if data and data.get("username"):
            rapid = (((stats or {}).get("chess_rapid") or {}).get("last") or {}).get("rating")
            await send_card(ctx, "♟️ Chess", "**" + data["username"] + "**\nRapid rating: " +
                            str(rapid or "unrated") + "\n" + str(data.get("url") or ""),
                            thumbnail=data.get("avatar"))
        else:
            await send_card(ctx, "♟️ Chess", "Player not found.")

    @extras.command(name="docker", description="Docker Hub image lookup")
    async def ex_docker(self, ctx, name: str):
        repo = name if "/" in name else "library/" + name
        data = await fetch_json("https://hub.docker.com/v2/repositories/" + quote(repo, safe="/"))
        if data and data.get("name"):
            await send_card(ctx, "🐳 Docker", "**" + repo + "**\nPulls: " +
                            str(data.get("pull_count")) + "\n" +
                            str(data.get("description") or "")[:300])
        else:
            await send_card(ctx, "🐳 Docker", "Image not found.")

    @extras.command(name="rot13", description="Encode or decode rot13 text")
    async def ex_rot13(self, ctx, *, text: str):
        await send_card(ctx, "🔤 Rot13", codecs.encode(text[:500], "rot_13"))

    @extras.command(name="tobinary", description="Text to binary")
    async def ex_tobinary(self, ctx, *, text: str):
        await send_card(ctx, "🔤 Binary", " ".join(format(ord(c), "08b") for c in text[:100]))

    @extras.command(name="frombinary", description="Binary to text")
    async def ex_frombinary(self, ctx, *, text: str):
        try:
            out = "".join(chr(int(b, 2)) for b in text.split())
        except ValueError:
            out = "Invalid binary."
        await send_card(ctx, "🔤 Binary", out[:500])

    @extras.command(name="tohex", description="Text to hex")
    async def ex_tohex(self, ctx, *, text: str):
        await send_card(ctx, "🔤 Hex", text.encode()[:200].hex())

    @extras.command(name="fromhex", description="Hex to text")
    async def ex_fromhex(self, ctx, *, text: str):
        try:
            out = bytes.fromhex(text.replace(" ", "")).decode("utf-8", "replace")
        except ValueError:
            out = "Invalid hex."
        await send_card(ctx, "🔤 Hex", out[:500])

    @extras.command(name="base32", description="Base32 encode or decode")
    async def ex_base32(self, ctx, mode: str, *, text: str):
        try:
            if mode.lower() == "decode":
                out = base64.b32decode(text.upper()).decode("utf-8", "replace")
            else:
                out = base64.b32encode(text.encode()).decode()
        except (binascii.Error, ValueError):
            out = "Invalid input."
        await send_card(ctx, "🔤 Base32", out[:800])

    @extras.command(name="ascii85", description="Ascii85 encode or decode")
    async def ex_ascii85(self, ctx, mode: str, *, text: str):
        try:
            if mode.lower() == "decode":
                out = base64.a85decode(text.encode()).decode("utf-8", "replace")
            else:
                out = base64.a85encode(text.encode()).decode()
        except (binascii.Error, ValueError):
            out = "Invalid input."
        await send_card(ctx, "🔤 Ascii85", out[:800])

    @extras.command(name="reverse", description="Reverse text")
    async def ex_reverse(self, ctx, *, text: str):
        await send_card(ctx, "🔤 Reverse", text[::-1][:800])

    @extras.command(name="hash", description="Hash text with sha256 and md5")
    async def ex_hash(self, ctx, *, text: str):
        await send_card(ctx, "🔤 Hash", "SHA256: `" + hashlib.sha256(text.encode()).hexdigest() +
                        "`\nMD5: `" + hashlib.md5(text.encode()).hexdigest() + "`")

    @extras.command(name="texttoemoji", description="Turn text into emoji letters")
    async def ex_texttoemoji(self, ctx, *, text: str):
        out = []
        for char in text.lower()[:60]:
            if char.isalpha():
                out.append(":regional_indicator_" + char + ":")
            elif char.isdigit():
                out.append(":" + ["zero", "one", "two", "three", "four", "five",
                                   "six", "seven", "eight", "nine"][int(char)] + ":")
            elif char == " ":
                out.append("   ")
        await send_text(ctx, " ".join(out) or "Nothing to convert.")

    @extras.command(name="snowflake", description="Decode a Discord snowflake id")
    async def ex_snowflake(self, ctx, value: str):
        if not value.isdigit():
            await send_card(ctx, "❄️ Snowflake", "Give a numeric Discord ID.", ephemeral=True)
            return
        ts = (int(value) >> 22) + 1420070400000
        when = datetime.fromtimestamp(ts / 1000, timezone.utc)
        await send_card(ctx, "❄️ Snowflake", "Created: **" + when.strftime("%Y-%m-%d %H:%M UTC") +
                        "** (<t:" + str(ts // 1000) + ":R>)")

    @extras.command(name="timestamp", description="Discord timestamp maker")
    async def ex_timestamp(self, ctx, style: str = "R"):
        now = int(time.time())
        style = style if style in ("t", "T", "d", "D", "f", "F", "R") else "R"
        await send_card(ctx, "🕐 Timestamp", "<t:" + str(now) + ":" + style +
                        ">\nCopy: `<t:" + str(now) + ":" + style + ">`")

    @extras.command(name="matrix", description="Matrix rain text art")
    async def ex_matrix(self, ctx):
        import random as _random
        chars = "ﾊﾐﾋｰｳｼﾅﾓﾆｻﾜﾂｵﾘｱﾎﾃﾏｹﾒｴｶｷﾑﾕﾗｾﾈｽﾀﾇﾇ"
        rows = [" ".join(_random.choice(chars) for _ in range(18)) for _ in range(10)]
        await send_card(ctx, "🟩 Matrix", "```\n" + "\n".join(rows) + "\n```")

    @extras.command(name="fakemessage", description="Fake message card for fun")
    async def ex_fakemessage(self, ctx, user: discord.User, *, text: str):
        await send_card(ctx, "💬 " + str(user), text[:500] + "\n-# fake message, just for fun",
                        thumbnail=str(user.display_avatar.url))


async def setup(bot):
    await bot.add_cog(CommunityPlus(bot))
