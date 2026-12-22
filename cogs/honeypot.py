"""Honeypot trap channel: catches spam bots and hacked accounts that post everywhere."""
import time
from datetime import timedelta

import discord
from discord import ui
from discord.ext import commands

import config
from core.actions import check_perm
from core.utils import Card, customise_view, is_extra_owner, send_card, swap

ACTIONS = ("softban", "ban", "kick", "timeout", "logonly")
ACTION_LABEL = {
    "softban": "Softban (ban + unban, last 1h messages deleted, can rejoin)",
    "ban": "Ban (last 7 days of messages deleted)",
    "kick": "Kick",
    "timeout": "Timeout (1 hour)",
    "logonly": "Log only (no punishment)",
}


def _cfg(bot, gid, key, default=None):
    return bot.db.cfg(gid, "honeypot." + key, default)


def _set(bot, gid, key, value):
    bot.db.set_cfg(gid, "honeypot." + key, value)


def is_exempt(bot, member):
    """Owner, extra owners, admins, staff perms, exempt roles and bots never trip the trap."""
    if member is None or member.bot:
        return True
    guild = member.guild
    if guild.owner_id == member.id or member.id in config.OWNER_IDS:
        return True
    if is_extra_owner(bot, guild, member.id):
        return True
    perms = member.guild_permissions
    if perms.administrator or perms.manage_guild or perms.manage_messages:
        return True
    exempt_roles = _cfg(bot, guild.id, "exempt_roles", []) or []
    return any(role.id in exempt_roles for role in member.roles)


async def _make_invite(guild):
    candidates = []
    if guild.system_channel:
        candidates.append(guild.system_channel)
    candidates.extend(guild.text_channels)
    for ch in candidates:
        try:
            if ch.permissions_for(guild.me).create_instant_invite:
                invite = await ch.create_invite(max_age=86400, max_uses=1, unique=True,
                                                reason="Blight honeypot rejoin invite")
                return invite.url
        except Exception:
            continue
    return None


async def _dm_member(member, guild, action, invite_url):
    lines = [
        "🛡️ You were caught by the honeypot trap in **" + guild.name + "**.",
        "That channel is a trap for spam bots and hacked accounts: real members are warned never to post there.",
        "Action taken: **" + action + "**.",
        "If your account was hacked, change your password and enable 2FA now.",
    ]
    if invite_url and action in ("softban", "kick"):
        lines.append("Once your account is safe, you can rejoin here: " + invite_url)
    try:
        await member.send(swap("\n".join(lines))[:1900])
        return True
    except Exception:
        return False


async def _log_catch(bot, guild, member, action, source, evidence, note=""):
    fields = [("Member", str(member) + " (`" + str(member.id) + "`)"),
              ("Action", ACTION_LABEL.get(action, action)),
              ("Trigger", source)]
    if evidence:
        fields.append(("Evidence", str(evidence)[:500]))
    if note:
        fields.append(("Note", note))
    card = Card("🛡️ Honeypot catch", member.mention + " tripped the trap.", fields, footer="Blight Honeypot")
    log_id = (_cfg(bot, guild.id, "log_channel")
              or bot.db.cfg(guild.id, "logging.moderation")
              or bot.db.cfg(guild.id, "logging.channel"))
    channel = guild.get_channel(log_id) if log_id else None
    if channel is None:
        trap_id = _cfg(bot, guild.id, "channel")
        channel = guild.get_channel(trap_id) if trap_id else None
    if channel is not None:
        try:
            await channel.send(view=card, allowed_mentions=discord.AllowedMentions.none())
        except Exception:
            pass


async def punish(bot, guild, member, source, evidence=""):
    """Apply the configured honeypot action. Returns (action, note)."""
    action = _cfg(bot, guild.id, "action", "softban") or "softban"
    if action not in ACTIONS:
        action = "softban"
    note = ""
    if action != "logonly" and (guild.owner_id == member.id or member.top_role >= guild.me.top_role):
        note = "Member is at or above my top role, so no punishment was applied. Drag my role higher."
        await _log_catch(bot, guild, member, "logonly", source, evidence, note)
        return "logonly", note
    invite_url = None
    if action in ("softban", "kick"):
        invite_url = await _make_invite(guild)
    if action in ("softban", "ban", "kick"):
        await _dm_member(member, guild, action, invite_url)
    reason = "Blight honeypot: " + source
    try:
        if action == "softban":
            await guild.ban(member, delete_message_seconds=3600, reason=reason)
            await guild.unban(member, reason="Blight honeypot softban complete")
        elif action == "ban":
            await guild.ban(member, delete_message_seconds=604800, reason=reason)
        elif action == "kick":
            await guild.kick(member, reason=reason)
        elif action == "timeout":
            hours = _cfg(bot, guild.id, "timeout_hours", 1) or 1
            await member.timeout(timedelta(hours=max(1, int(hours))), reason=reason)
    except discord.Forbidden:
        note = "I lack permission or role position to apply " + action + "."
        action = "logonly"
    except discord.HTTPException as exc:
        note = "Discord error: " + str(exc)[:300]
        action = "logonly"
    await _log_catch(bot, guild, member, action, source, evidence, note)
    return action, note


class ConfirmBanView(ui.LayoutView):
    def __init__(self, bot):
        super().__init__(timeout=60)
        self.bot = bot
        container = ui.Container(accent_colour=0xFFFFFF)
        container.add_item(ui.TextDisplay(swap(
            "## ⚠️ Are you sure?\nThis is a honeypot trap. Confirming applies the server's "
            "honeypot punishment to your account. Real members press **Hide Channel** instead.")))
        self.add_item(container)
        row = ui.ActionRow()
        confirm = ui.Button(label="Yes, punish me", style=discord.ButtonStyle.danger,
                            custom_id="blight_honeypot_confirm")
        cancel = ui.Button(label="Cancel", style=discord.ButtonStyle.secondary,
                           custom_id="blight_honeypot_cancel")
        confirm.callback = self._confirm
        cancel.callback = self._cancel
        row.add_item(confirm)
        row.add_item(cancel)
        self.add_item(row)
        customise_view(self)

    async def _confirm(self, interaction):
        member = interaction.user
        if not isinstance(member, discord.Member) or is_exempt(self.bot, member):
            await interaction.response.send_message(
                "You are exempt from the honeypot, so nothing happens.", ephemeral=True)
            return
        await interaction.response.send_message("Honeypot triggered.", ephemeral=True)
        await punish(self.bot, interaction.guild, member, "pressed the Ban Me button")

    async def _cancel(self, interaction):
        await interaction.response.send_message("Cancelled. Press Hide Channel to hide this trap.",
                                                ephemeral=True)


class HoneypotView(ui.LayoutView):
    """Persistent trap warning with Ban Me / Hide Channel buttons."""

    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot
        container = ui.Container(accent_colour=0xFFFFFF)
        container.add_item(ui.TextDisplay(swap(
            "## 🛡️ Do not post here\n"
            "This channel is a **honeypot trap** for spam bots and hacked accounts.\n\n"
            "Real members: press **Hide Channel** and this channel disappears for you.\n"
            "Posting a message here, or pressing **Ban Me**, triggers an automatic punishment "
            "and deletes your recent messages across the server.\n\n"
            "-# Blight Honeypot")))
        self.add_item(container)
        row = ui.ActionRow()
        ban = ui.Button(label="Ban Me", style=discord.ButtonStyle.danger,
                        custom_id="blight_honeypot_ban")
        hide = ui.Button(label="Hide Channel", style=discord.ButtonStyle.success,
                         custom_id="blight_honeypot_hide")
        ban.callback = self._ban
        hide.callback = self._hide
        row.add_item(ban)
        row.add_item(hide)
        self.add_item(row)
        customise_view(self)

    async def _ban(self, interaction):
        await interaction.response.send_message(view=ConfirmBanView(self.bot), ephemeral=True)

    async def _hide(self, interaction):
        member = interaction.user
        channel = interaction.channel
        guild = interaction.guild
        done = False
        try:
            role_id = _cfg(self.bot, guild.id, "hide_role")
            role = guild.get_role(role_id) if role_id else None
            if role is None and guild.me.guild_permissions.manage_roles:
                role = discord.utils.get(guild.roles, name="Honeypot Hidden")
                if role is None:
                    role = await guild.create_role(name="Honeypot Hidden",
                                                   reason="Blight honeypot hide role")
                _set(self.bot, guild.id, "hide_role", role.id)
            if role is not None:
                if guild.me.guild_permissions.manage_channels:
                    await channel.set_permissions(role, view_channel=False,
                                                  reason="Blight honeypot hide")
                if role < guild.me.top_role:
                    await member.add_roles(role, reason="Blight honeypot hide")
                    done = True
            if not done and guild.me.guild_permissions.manage_channels:
                await channel.set_permissions(member, view_channel=False,
                                              reason="Blight honeypot hide")
                done = True
        except Exception:
            done = False
        text = ("Done. This channel is now hidden for you." if done else
                "I could not hide it (missing Manage Roles/Channels). Just do not post here.")
        await interaction.response.send_message(text, ephemeral=True)


class HoneypotCog(commands.Cog, name="Honeypot"):
    def __init__(self, bot):
        self.bot = bot
        self._recent = {}

    async def cog_load(self):
        try:
            self.bot.add_view(HoneypotView(self.bot))
        except Exception:
            pass

    # ---------- trap trigger ----------
    @commands.Cog.listener()
    async def on_message(self, message):
        if not message.guild or message.author.bot:
            return
        gid = message.guild.id
        if not _cfg(self.bot, gid, "enabled", False):
            return
        if message.channel.id != _cfg(self.bot, gid, "channel"):
            return
        if is_exempt(self.bot, message.author):
            return
        now = time.time()
        key = (gid, message.author.id)
        if now - self._recent.get(key, 0) < 600:
            try:
                await message.delete()
            except Exception:
                pass
            return
        self._recent[key] = now
        evidence = (message.content or "[no text]")[:500]
        try:
            await message.delete()
        except Exception:
            pass
        await punish(self.bot, message.guild, message.author,
                     "posted in the trap channel", evidence)

    # ---------- helpers ----------
    async def _guard(self, ctx):
        if not ctx.guild:
            await send_card(ctx, "🚫 Server only", "Honeypot commands work inside a server.", ephemeral=True)
            return False
        if not check_perm(ctx, "manage_guild"):
            await send_card(ctx, "🚫 No permission",
                            "You need Manage Server (or be an extra owner) for honeypot settings.",
                            ephemeral=True)
            return False
        return True

    def _fields(self, gid):
        guild = self.bot.get_guild(gid)
        trap_id = _cfg(self.bot, gid, "channel")
        log_id = _cfg(self.bot, gid, "log_channel")
        exempt = _cfg(self.bot, gid, "exempt_roles", []) or []
        return [
            ("Enabled", str(bool(_cfg(self.bot, gid, "enabled", False)))),
            ("Trap channel", "<#" + str(trap_id) + ">" if trap_id else "Not set"),
            ("Action", ACTION_LABEL.get(_cfg(self.bot, gid, "action", "softban"), "softban")),
            ("Log channel", "<#" + str(log_id) + ">" if log_id else "Logging channel / trap channel"),
            ("Exempt roles", ", ".join("<@&" + str(r) + ">" for r in exempt) or "None"),
            ("Always exempt", "Owner, extra owners, admins, Manage Server/Messages, bots"),
        ]

    async def _post_warning(self, channel):
        msg = await channel.send(view=HoneypotView(self.bot))
        try:
            await msg.pin(reason="Blight honeypot warning")
        except Exception:
            pass
        _set(self.bot, channel.guild.id, "warning_msg", msg.id)
        return msg

    # ---------- commands ----------
    @commands.hybrid_group(name="honeypot", description="Honeypot trap channel commands")
    async def honeypot_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, "Security")

    @honeypot_group.command(name="setup", description="Create the honeypot trap channel and enable it")
    async def honeypot_setup(self, ctx):
        if not await self._guard(ctx):
            return
        guild, gid = ctx.guild, ctx.guild.id
        trap_id = _cfg(self.bot, gid, "channel")
        channel = guild.get_channel(trap_id) if trap_id else None
        if channel is None:
            if not guild.me.guild_permissions.manage_channels:
                await send_card(ctx, "🚫 Missing permission",
                                "I need Manage Channels to create the trap channel, or set an "
                                "existing one with the channel command.", ephemeral=True)
                return
            overwrites = {guild.default_role: discord.PermissionOverwrite(
                view_channel=True, send_messages=True)}
            hide_id = _cfg(self.bot, gid, "hide_role")
            hide_role = guild.get_role(hide_id) if hide_id else None
            if hide_role is not None:
                overwrites[hide_role] = discord.PermissionOverwrite(view_channel=False)
            channel = await guild.create_text_channel(
                "do-not-post-here", overwrites=overwrites, position=0,
                topic="Honeypot trap: do not type here. Real members press Hide Channel.",
                reason="Blight honeypot setup")
        _set(self.bot, gid, "channel", channel.id)
        if not _cfg(self.bot, gid, "action"):
            _set(self.bot, gid, "action", "softban")
        await self._post_warning(channel)
        _set(self.bot, gid, "enabled", True)
        await send_card(ctx, "🛡️ Honeypot ready",
                        "Trap channel: " + channel.mention + "\nAnyone who posts there (except exempt "
                        "staff) gets: **" + _cfg(self.bot, gid, "action", "softban") + "**.\n"
                        "Tell members to press **Hide Channel** in the trap.")

    @honeypot_group.command(name="config", description="View honeypot configuration")
    async def honeypot_config(self, ctx):
        if await self._guard(ctx):
            await send_card(ctx, "⚙️ Honeypot configuration", "", self._fields(ctx.guild.id))

    @honeypot_group.command(name="status", description="View honeypot status and readiness")
    async def honeypot_status(self, ctx):
        if not await self._guard(ctx):
            return
        gid = ctx.guild.id
        trap_id = _cfg(self.bot, gid, "channel")
        channel = ctx.guild.get_channel(trap_id) if trap_id else None
        fields = self._fields(gid)
        fields.append(("Trap channel exists", str(channel is not None)))
        fields.append(("My top role position", str(ctx.guild.me.top_role.position)))
        await send_card(ctx, "🛡️ Honeypot status", "", fields)

    @honeypot_group.command(name="action", description="Set catch action: softban/ban/kick/timeout/logonly")
    @discord.app_commands.choices(text=[
        discord.app_commands.Choice(name="Softban (default, can rejoin)", value="softban"),
        discord.app_commands.Choice(name="Ban (7 days of messages deleted)", value="ban"),
        discord.app_commands.Choice(name="Kick", value="kick"),
        discord.app_commands.Choice(name="Timeout 1 hour", value="timeout"),
        discord.app_commands.Choice(name="Log only", value="logonly"),
    ])
    async def honeypot_action(self, ctx, text: str = ""):
        if not await self._guard(ctx):
            return
        val = (text or "").strip().lower().replace(" ", "").replace("_", "")
        if val not in ACTIONS:
            await send_card(ctx, "⚠️ Action", "Choose one: " + ", ".join(ACTIONS) +
                            "\nCurrent: **" + _cfg(self.bot, ctx.guild.id, "action", "softban") + "**")
            return
        _set(self.bot, ctx.guild.id, "action", val)
        await send_card(ctx, "✅ Honeypot action", ACTION_LABEL[val])

    @honeypot_group.command(name="channel", description="Use an existing channel as the trap")
    async def honeypot_channel(self, ctx, channel: discord.TextChannel = None):
        if not await self._guard(ctx):
            return
        gid = ctx.guild.id
        if channel is None:
            trap_id = _cfg(self.bot, gid, "channel")
            await send_card(ctx, "📢 Trap channel",
                            "Current: " + ("<#" + str(trap_id) + ">" if trap_id else "not set"))
            return
        _set(self.bot, gid, "channel", channel.id)
        if not _cfg(self.bot, gid, "action"):
            _set(self.bot, gid, "action", "softban")
        await self._post_warning(channel)
        _set(self.bot, gid, "enabled", True)
        await send_card(ctx, "✅ Trap channel set",
                        channel.mention + " is now the honeypot trap and the warning is pinned.")

    @honeypot_group.command(name="logchannel", description="Set where honeypot catches are reported")
    async def honeypot_logchannel(self, ctx, channel: discord.TextChannel = None):
        if not await self._guard(ctx):
            return
        if channel is None:
            log_id = _cfg(self.bot, ctx.guild.id, "log_channel")
            await send_card(ctx, "📢 Honeypot log channel",
                            "Current: " + ("<#" + str(log_id) + ">" if log_id
                                           else "logging channel, else trap channel"))
            return
        _set(self.bot, ctx.guild.id, "log_channel", channel.id)
        await send_card(ctx, "✅ Log channel set", "Honeypot catches will be reported in " + channel.mention)

    @honeypot_group.group(name="exempt", description="Manage honeypot exempt roles")
    async def honeypot_exempt(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "🛡️ Honeypot exempt",
                            "Use exempt add, exempt remove or exempt list with a role.")

    @honeypot_exempt.command(name="add", description="Exempt a role from the honeypot")
    async def honeypot_exempt_add(self, ctx, role: discord.Role):
        if not await self._guard(ctx):
            return
        roles = _cfg(self.bot, ctx.guild.id, "exempt_roles", []) or []
        if role.id not in roles:
            roles.append(role.id)
            _set(self.bot, ctx.guild.id, "exempt_roles", roles)
        await send_card(ctx, "✅ Role exempt", role.mention + " will never trip the honeypot.")

    @honeypot_exempt.command(name="remove", description="Remove a role from honeypot exemptions")
    async def honeypot_exempt_remove(self, ctx, role: discord.Role):
        if not await self._guard(ctx):
            return
        roles = [r for r in (_cfg(self.bot, ctx.guild.id, "exempt_roles", []) or []) if r != role.id]
        _set(self.bot, ctx.guild.id, "exempt_roles", roles)
        await send_card(ctx, "✅ Exemption removed", role.mention + " is no longer exempt.")

    @honeypot_exempt.command(name="list", description="List honeypot exempt roles")
    async def honeypot_exempt_list(self, ctx):
        if not await self._guard(ctx):
            return
        roles = _cfg(self.bot, ctx.guild.id, "exempt_roles", []) or []
        await send_card(ctx, "🛡️ Exempt roles",
                        "\n".join("<@&" + str(r) + ">" for r in roles) or
                        "None. Owner, extra owners, admins and staff perms are always exempt.")

    @honeypot_group.command(name="enable", description="Enable the honeypot trap")
    async def honeypot_enable(self, ctx):
        if not await self._guard(ctx):
            return
        if not _cfg(self.bot, ctx.guild.id, "channel"):
            await send_card(ctx, "⚠️ Not set up", "Run honeypot setup first.", ephemeral=True)
            return
        _set(self.bot, ctx.guild.id, "enabled", True)
        await send_card(ctx, "✅ Honeypot enabled", "The trap is live.")

    @honeypot_group.command(name="disable", description="Disable the honeypot trap")
    async def honeypot_disable(self, ctx):
        if await self._guard(ctx):
            _set(self.bot, ctx.guild.id, "enabled", False)
            await send_card(ctx, "🔒 Honeypot disabled", "The trap channel stays, but catches are off.")

    @honeypot_group.command(name="reset", description="Reset honeypot settings")
    async def honeypot_reset(self, ctx):
        if await self._guard(ctx):
            self.bot.db.delete_prefix("guild", ctx.guild.id, "honeypot.")
            await send_card(ctx, "🧹 Honeypot reset",
                            "Settings cleared. Delete the trap channel manually if you want it gone.")

    @honeypot_group.command(name="test", description="Check honeypot readiness without punishing anyone")
    async def honeypot_test(self, ctx):
        if not await self._guard(ctx):
            return
        guild, gid = ctx.guild, ctx.guild.id
        trap_id = _cfg(self.bot, gid, "channel")
        channel = guild.get_channel(trap_id) if trap_id else None
        perms = guild.me.guild_permissions
        checks = [
            ("Enabled", bool(_cfg(self.bot, gid, "enabled", False))),
            ("Trap channel set", channel is not None),
            ("Manage Channels", perms.manage_channels),
            ("Manage Roles (Hide button)", perms.manage_roles),
            ("Ban Members (softban/ban)", perms.ban_members),
            ("Kick Members", perms.kick_members),
            ("Timeout Members", perms.moderate_members),
            ("You are exempt", is_exempt(self.bot, ctx.author)),
        ]
        lines = "\n".join(("✅ " if ok else "❌ ") + name for name, ok in checks)
        await send_card(ctx, "🛡️ Honeypot test", lines +
                        "\n\nTo test for real, post in the trap from a non-staff alt account.")


async def setup(bot):
    await bot.add_cog(HoneypotCog(bot))
