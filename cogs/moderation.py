"""Moderation commands."""
import discord
from discord.ext import commands
from core.actions import run

class ModerationCog(commands.Cog, name='Moderation'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='mod', description='Moderation commands')
    async def mod_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @mod_group.command(name='kick', description='Kick a member')
    async def mod_kick(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'kick', {'user': user, 'text': text}, 'kick')

    @mod_group.command(name='ban', description='Ban a member')
    async def mod_ban(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'ban', {'user': user, 'text': text}, 'ban')

    @mod_group.command(name='unban', description='Unban by user ID')
    async def mod_unban(self, ctx, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'unban', {'text': text}, 'ban')

    @mod_group.command(name='tempban', description='Ban for a number of days')
    async def mod_tempban(self, ctx, user: discord.Member, text: str = "", amount: int = 0):
        await run(ctx, 'Moderation', 'mod', 'tempban', {'user': user, 'text': text, 'amount': amount}, 'ban')

    @mod_group.command(name='softban', description='Ban and unban to clear messages')
    async def mod_softban(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'softban', {'user': user, 'text': text}, 'ban')

    @mod_group.command(name='mute', description='Timeout a member (e.g. 10m)')
    async def mod_mute(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'mute', {'user': user, 'text': text}, 'timeout')

    @mod_group.command(name='unmute', description='Remove a timeout')
    async def mod_unmute(self, ctx, user: discord.Member):
        await run(ctx, 'Moderation', 'mod', 'unmute', {'user': user}, 'timeout')

    @mod_group.command(name='warn', description='Warn a member')
    async def mod_warn(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'warn', {'user': user, 'text': text}, 'mod')

    @mod_group.command(name='warnings', description='View member warnings')
    async def mod_warnings(self, ctx, user: discord.Member = None):
        await run(ctx, 'Moderation', 'mod', 'warnings', {'user': user}, 'mod')

    @mod_group.command(name='clearwarns', description='Clear member warnings')
    async def mod_clearwarns(self, ctx, user: discord.Member):
        await run(ctx, 'Moderation', 'mod', 'clearwarns', {'user': user}, 'admin')

    @mod_group.command(name='purge', description='Delete recent messages')
    async def mod_purge(self, ctx, amount: int = 0):
        await run(ctx, 'Moderation', 'mod', 'purge', {'amount': amount}, 'manage_messages')

    @mod_group.command(name='slowmode', description='Set channel slowmode seconds')
    async def mod_slowmode(self, ctx, amount: int = 0, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'mod', 'slowmode', {'amount': amount, 'channel': channel}, 'manage_channels')

    @mod_group.command(name='lock', description='Lock a channel')
    async def mod_lock(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'mod', 'lock', {'channel': channel}, 'manage_channels')

    @mod_group.command(name='unlock', description='Unlock a channel')
    async def mod_unlock(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'mod', 'unlock', {'channel': channel}, 'manage_channels')

    @mod_group.command(name='hide', description='Hide a channel')
    async def mod_hide(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'mod', 'hide', {'channel': channel}, 'manage_channels')

    @mod_group.command(name='unhide', description='Unhide a channel')
    async def mod_unhide(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'mod', 'unhide', {'channel': channel}, 'manage_channels')

    @mod_group.command(name='nickname', description='Change a member nickname')
    async def mod_nickname(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'nickname', {'user': user, 'text': text}, 'manage_roles')

    @mod_group.command(name='snipe', description='View recently deleted message')
    async def mod_snipe(self, ctx):
        await run(ctx, 'Moderation', 'mod', 'snipe', {}, 'mod')

    @mod_group.command(name='editsnipe', description='View recently edited message')
    async def mod_editsnipe(self, ctx):
        await run(ctx, 'Moderation', 'mod', 'editsnipe', {}, 'mod')

    @mod_group.command(name='ghostping', description='View recent ghost pings')
    async def mod_ghostping(self, ctx):
        await run(ctx, 'Moderation', 'mod', 'ghostping', {}, 'mod')

    @mod_group.command(name='massban', description='Ban multiple user IDs')
    async def mod_massban(self, ctx, text: str = ""):
        await run(ctx, 'Moderation', 'mod', 'massban', {'text': text}, 'ban')

    @mod_group.command(name='strip', description='Remove all roles from a member')
    async def mod_strip(self, ctx, user: discord.Member):
        await run(ctx, 'Moderation', 'mod', 'strip', {'user': user}, 'admin')

    @mod_group.command(name='quarantine', description='Quarantine a member')
    async def mod_quarantine(self, ctx, user: discord.Member):
        await run(ctx, 'Moderation', 'mod', 'quarantine', {'user': user}, 'admin')

    @mod_group.command(name='unquarantine', description='Release a quarantined member')
    async def mod_unquarantine(self, ctx, user: discord.Member):
        await run(ctx, 'Moderation', 'mod', 'unquarantine', {'user': user}, 'admin')

    @commands.hybrid_group(name='modtools', description='Moderation commands')
    async def modtools_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @modtools_group.command(name='modlogs', description='View moderation history')
    async def modtools_modlogs(self, ctx, user: discord.Member = None):
        await run(ctx, 'Moderation', 'modtools', 'modlogs', {'user': user}, 'mod')

    @modtools_group.command(name='case', description='View a moderation case')
    async def modtools_case(self, ctx, amount: int = 0):
        await run(ctx, 'Moderation', 'modtools', 'case', {'amount': amount}, 'mod')

    @modtools_group.command(name='reason', description='Update a case reason')
    async def modtools_reason(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Moderation', 'modtools', 'reason', {'amount': amount, 'text': text}, 'mod')

    @modtools_group.command(name='notes', description='Add a note to a member')
    async def modtools_notes(self, ctx, user: discord.Member, text: str = ""):
        await run(ctx, 'Moderation', 'modtools', 'notes', {'user': user, 'text': text}, 'mod')

    @modtools_group.command(name='seenotes', description='View member notes')
    async def modtools_seenotes(self, ctx, user: discord.Member = None):
        await run(ctx, 'Moderation', 'modtools', 'seenotes', {'user': user}, 'mod')

    @commands.hybrid_group(name='role', description='Moderation commands')
    async def role_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @role_group.command(name='add', description='Add a role to a member')
    async def role_add(self, ctx, user: discord.Member, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'add', {'user': user, 'role': role}, 'manage_roles')

    @role_group.command(name='remove', description='Remove a role from a member')
    async def role_remove(self, ctx, user: discord.Member, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'remove', {'user': user, 'role': role}, 'manage_roles')

    @role_group.command(name='create', description='Create a role')
    async def role_create(self, ctx, text: str = ""):
        await run(ctx, 'Moderation', 'role', 'create', {'text': text}, 'manage_roles')

    @role_group.command(name='delete', description='Delete a role')
    async def role_delete(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'delete', {'role': role}, 'manage_roles')

    @role_group.command(name='rename', description='Rename a role')
    async def role_rename(self, ctx, role: discord.Role = None, text: str = ""):
        await run(ctx, 'Moderation', 'role', 'rename', {'role': role, 'text': text}, 'manage_roles')

    @role_group.command(name='color', description='Set role color hex')
    async def role_color(self, ctx, role: discord.Role = None, text: str = ""):
        await run(ctx, 'Moderation', 'role', 'color', {'role': role, 'text': text}, 'manage_roles')

    @role_group.command(name='hoist', description='Toggle role hoist')
    async def role_hoist(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'hoist', {'role': role}, 'manage_roles')

    @role_group.command(name='mentionable', description='Toggle role mentionable')
    async def role_mentionable(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'mentionable', {'role': role}, 'manage_roles')

    @role_group.command(name='giveall', description='Give a role to all members')
    async def role_giveall(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'giveall', {'role': role}, 'admin')

    @role_group.command(name='removeall', description='Remove a role from all members')
    async def role_removeall(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'role', 'removeall', {'role': role}, 'admin')

    @commands.hybrid_group(name='channel', description='Moderation commands')
    async def channel_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @channel_group.command(name='create', description='Create a text channel')
    async def channel_create(self, ctx, text: str = ""):
        await run(ctx, 'Moderation', 'channel', 'create', {'text': text}, 'manage_channels')

    @channel_group.command(name='delete', description='Delete a channel')
    async def channel_delete(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'channel', 'delete', {'channel': channel}, 'manage_channels')

    @channel_group.command(name='rename', description='Rename a channel')
    async def channel_rename(self, ctx, channel: discord.TextChannel = None, text: str = ""):
        await run(ctx, 'Moderation', 'channel', 'rename', {'channel': channel, 'text': text}, 'manage_channels')

    @channel_group.command(name='topic', description='Set channel topic')
    async def channel_topic(self, ctx, channel: discord.TextChannel = None, text: str = ""):
        await run(ctx, 'Moderation', 'channel', 'topic', {'channel': channel, 'text': text}, 'manage_channels')

    @channel_group.command(name='clone', description='Clone a channel')
    async def channel_clone(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'channel', 'clone', {'channel': channel}, 'manage_channels')

    @channel_group.command(name='move', description='Move channel position')
    async def channel_move(self, ctx, channel: discord.TextChannel = None, amount: int = 0):
        await run(ctx, 'Moderation', 'channel', 'move', {'channel': channel, 'amount': amount}, 'manage_channels')

    @channel_group.command(name='category', description='Create a category')
    async def channel_category(self, ctx, channel: discord.TextChannel = None, text: str = ""):
        await run(ctx, 'Moderation', 'channel', 'category', {'channel': channel, 'text': text}, 'manage_channels')

    @channel_group.command(name='nsfw', description='Toggle channel NSFW')
    async def channel_nsfw(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'channel', 'nsfw', {'channel': channel}, 'manage_channels')

    @channel_group.command(name='clear', description='Clear messages in a channel')
    async def channel_clear(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Moderation', 'channel', 'clear', {'channel': channel}, 'manage_messages')

    @channel_group.command(name='slowmode', description='Set slowmode')
    async def channel_slowmode(self, ctx, channel: discord.TextChannel = None, amount: int = 0):
        await run(ctx, 'Moderation', 'channel', 'slowmode', {'channel': channel, 'amount': amount}, 'manage_channels')

    @commands.hybrid_group(name='list', description='Moderation commands')
    async def list_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @list_group.command(name='boosters', description='List server boosters')
    async def list_boosters(self, ctx):
        await run(ctx, 'Moderation', 'list', 'boosters', {}, '')

    @list_group.command(name='bots', description='List bots')
    async def list_bots(self, ctx):
        await run(ctx, 'Moderation', 'list', 'bots', {}, '')

    @list_group.command(name='bans', description='List banned users')
    async def list_bans(self, ctx):
        await run(ctx, 'Moderation', 'list', 'bans', {}, 'mod')

    @list_group.command(name='roles', description='List server roles')
    async def list_roles(self, ctx):
        await run(ctx, 'Moderation', 'list', 'roles', {}, '')

    @list_group.command(name='inrole', description='List members with a role')
    async def list_inrole(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'list', 'inrole', {'role': role}, '')

    @list_group.command(name='admins', description='List administrators')
    async def list_admins(self, ctx):
        await run(ctx, 'Moderation', 'list', 'admins', {}, '')

    @list_group.command(name='mods', description='List moderators')
    async def list_mods(self, ctx):
        await run(ctx, 'Moderation', 'list', 'mods', {}, '')

    @list_group.command(name='emojis', description='List server emojis')
    async def list_emojis(self, ctx):
        await run(ctx, 'Moderation', 'list', 'emojis', {}, '')

    @commands.hybrid_group(name='autorole', description='Moderation commands')
    async def autorole_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Moderation')

    @autorole_group.command(name='add', description='Add an autorole')
    async def autorole_add(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'autorole', 'add', {'role': role}, 'admin')

    @autorole_group.command(name='remove', description='Remove an autorole')
    async def autorole_remove(self, ctx, role: discord.Role = None):
        await run(ctx, 'Moderation', 'autorole', 'remove', {'role': role}, 'admin')

    @autorole_group.command(name='list', description='List autoroles')
    async def autorole_list(self, ctx):
        await run(ctx, 'Moderation', 'autorole', 'list', {}, 'admin')

    @autorole_group.command(name='show', description='Show autorole settings')
    async def autorole_show(self, ctx):
        await run(ctx, 'Moderation', 'autorole', 'show', {}, '')

    @autorole_group.command(name='clear', description='Clear autoroles')
    async def autorole_clear(self, ctx):
        await run(ctx, 'Moderation', 'autorole', 'clear', {}, 'admin')

async def setup(bot):
    await bot.add_cog(ModerationCog(bot))
