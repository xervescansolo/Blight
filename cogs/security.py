"""Security commands."""
import discord
from discord.ext import commands
from core.actions import run

class SecurityCog(commands.Cog, name='Security'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='antinuke', description='Security commands')
    async def antinuke_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Security')

    @antinuke_group.command(name='enable', description='Enable antinuke protection')
    async def antinuke_enable(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'enable', {}, 'ownerx')

    @antinuke_group.command(name='disable', description='Disable antinuke protection')
    async def antinuke_disable(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'disable', {}, 'ownerx')

    @antinuke_group.command(name='config', description='View antinuke configuration')
    async def antinuke_config(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'config', {}, 'ownerx')

    @antinuke_group.command(name='status', description='View active protection modules')
    async def antinuke_status(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'status', {}, 'ownerx')

    @antinuke_group.command(name='reset', description='Reset antinuke configuration')
    async def antinuke_reset(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'reset', {}, 'ownerx')

    @antinuke_group.command(name='punishment', description='Set breach punishment: ban/kick/strip')
    async def antinuke_punishment(self, ctx, text: str = ""):
        await run(ctx, 'Security', 'antinuke', 'punishment', {'text': text}, 'ownerx')

    @antinuke_group.command(name='logging', description='Set antinuke alert channel')
    async def antinuke_logging(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Security', 'antinuke', 'logging', {'channel': channel}, 'ownerx')

    @antinuke_group.command(name='threshold', description='Set actions before punishment')
    async def antinuke_threshold(self, ctx, amount: int = 0):
        await run(ctx, 'Security', 'antinuke', 'threshold', {'amount': amount}, 'ownerx')

    @antinuke_group.command(name='events', description='List protected event types')
    async def antinuke_events(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'events', {}, 'ownerx')

    @antinuke_group.command(name='test', description='Check bot role and protection readiness')
    async def antinuke_test(self, ctx):
        await run(ctx, 'Security', 'antinuke', 'test', {}, 'ownerx')

    @commands.hybrid_group(name='whitelist', description='Security commands')
    async def whitelist_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Security')

    @whitelist_group.command(name='add', description='Whitelist a user from antinuke')
    async def whitelist_add(self, ctx, user: discord.Member):
        await run(ctx, 'Security', 'whitelist', 'add', {'user': user}, 'ownerx')

    @whitelist_group.command(name='remove', description='Remove a user from whitelist')
    async def whitelist_remove(self, ctx, user: discord.Member):
        await run(ctx, 'Security', 'whitelist', 'remove', {'user': user}, 'ownerx')

    @whitelist_group.command(name='list', description='List whitelisted users')
    async def whitelist_list(self, ctx):
        await run(ctx, 'Security', 'whitelist', 'list', {}, 'ownerx')

    @whitelist_group.command(name='clear', description='Clear the whitelist')
    async def whitelist_clear(self, ctx):
        await run(ctx, 'Security', 'whitelist', 'clear', {}, 'ownerx')

    @whitelist_group.command(name='addrole', description='Whitelist a role from antinuke')
    async def whitelist_addrole(self, ctx, role: discord.Role = None):
        await run(ctx, 'Security', 'whitelist', 'addrole', {'role': role}, 'ownerx')

    @whitelist_group.command(name='removerole', description='Remove a role from whitelist')
    async def whitelist_removerole(self, ctx, role: discord.Role = None):
        await run(ctx, 'Security', 'whitelist', 'removerole', {'role': role}, 'ownerx')

    @whitelist_group.command(name='check', description='Check if a user is whitelisted')
    async def whitelist_check(self, ctx, user: discord.Member = None):
        await run(ctx, 'Security', 'whitelist', 'check', {'user': user}, 'ownerx')

    @commands.hybrid_group(name='extraowner', description='Security commands')
    async def extraowner_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Security')

    @extraowner_group.command(name='add', description='Add an extra owner')
    async def extraowner_add(self, ctx, user: discord.Member):
        await run(ctx, 'Security', 'extraowner', 'add', {'user': user}, 'guildowner')

    @extraowner_group.command(name='remove', description='Remove an extra owner')
    async def extraowner_remove(self, ctx, user: discord.Member):
        await run(ctx, 'Security', 'extraowner', 'remove', {'user': user}, 'guildowner')

    @extraowner_group.command(name='list', description='List extra owners')
    async def extraowner_list(self, ctx):
        await run(ctx, 'Security', 'extraowner', 'list', {}, 'ownerx')

    @extraowner_group.command(name='reset', description='Remove all extra owners')
    async def extraowner_reset(self, ctx):
        await run(ctx, 'Security', 'extraowner', 'reset', {}, 'guildowner')

    @extraowner_group.command(name='manage', description='View extra owner management info')
    async def extraowner_manage(self, ctx):
        await run(ctx, 'Security', 'extraowner', 'manage', {}, 'ownerx')

    @extraowner_group.command(name='check', description='Check extra owner status')
    async def extraowner_check(self, ctx, user: discord.Member = None):
        await run(ctx, 'Security', 'extraowner', 'check', {'user': user}, 'ownerx')

    @commands.hybrid_group(name='antiraid', description='Security commands')
    async def antiraid_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Security')

    @antiraid_group.command(name='setup', description='Set up antiraid protection')
    async def antiraid_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Security', 'antiraid', 'setup', {'channel': channel}, 'ownerx')

    @antiraid_group.command(name='enable', description='Enable antiraid')
    async def antiraid_enable(self, ctx):
        await run(ctx, 'Security', 'antiraid', 'enable', {}, 'ownerx')

    @antiraid_group.command(name='disable', description='Disable antiraid')
    async def antiraid_disable(self, ctx):
        await run(ctx, 'Security', 'antiraid', 'disable', {}, 'ownerx')

    @antiraid_group.command(name='config', description='View antiraid configuration')
    async def antiraid_config(self, ctx):
        await run(ctx, 'Security', 'antiraid', 'config', {}, 'ownerx')

    @antiraid_group.command(name='minage', description='Minimum account age in days')
    async def antiraid_minage(self, ctx, amount: int = 0):
        await run(ctx, 'Security', 'antiraid', 'minage', {'amount': amount}, 'ownerx')

    @antiraid_group.command(name='joinlimit', description='Max joins per minute')
    async def antiraid_joinlimit(self, ctx, amount: int = 0):
        await run(ctx, 'Security', 'antiraid', 'joinlimit', {'amount': amount}, 'ownerx')

    @antiraid_group.command(name='action', description='Raid action: kick/ban/alert')
    async def antiraid_action(self, ctx, text: str = ""):
        await run(ctx, 'Security', 'antiraid', 'action', {'text': text}, 'ownerx')

    @antiraid_group.command(name='reset', description='Reset antiraid settings')
    async def antiraid_reset(self, ctx):
        await run(ctx, 'Security', 'antiraid', 'reset', {}, 'ownerx')

    @commands.hybrid_group(name='lockdown', description='Security commands')
    async def lockdown_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Security')

    @lockdown_group.command(name='start', description='Lock all channels for @everyone')
    async def lockdown_start(self, ctx):
        await run(ctx, 'Security', 'lockdown', 'start', {}, 'ownerx')

    @lockdown_group.command(name='end', description='End server lockdown')
    async def lockdown_end(self, ctx):
        await run(ctx, 'Security', 'lockdown', 'end', {}, 'ownerx')

    @lockdown_group.command(name='status', description='View lockdown status')
    async def lockdown_status(self, ctx):
        await run(ctx, 'Security', 'lockdown', 'status', {}, 'ownerx')

    @lockdown_group.command(name='channel', description='Lock a single channel')
    async def lockdown_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Security', 'lockdown', 'channel', {'channel': channel}, 'admin')

    @lockdown_group.command(name='unlock', description='Unlock a single channel')
    async def lockdown_unlock(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Security', 'lockdown', 'unlock', {'channel': channel}, 'admin')

async def setup(bot):
    await bot.add_cog(SecurityCog(bot))
