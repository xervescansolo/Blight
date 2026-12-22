"""Automod commands."""
import discord
from discord.ext import commands
from core.actions import run

class AutomodCog(commands.Cog, name='Automod'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='automod', description='Automod commands')
    async def automod_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @automod_group.command(name='setup', description='Set up automod')
    async def automod_setup(self, ctx):
        await run(ctx, 'Automod', 'automod', 'setup', {}, 'admin')

    @automod_group.command(name='enable', description='Enable automod')
    async def automod_enable(self, ctx):
        await run(ctx, 'Automod', 'automod', 'enable', {}, 'admin')

    @automod_group.command(name='disable', description='Disable automod')
    async def automod_disable(self, ctx):
        await run(ctx, 'Automod', 'automod', 'disable', {}, 'admin')

    @automod_group.command(name='config', description='View automod configuration')
    async def automod_config(self, ctx):
        await run(ctx, 'Automod', 'automod', 'config', {}, 'admin')

    @automod_group.command(name='reset', description='Reset automod settings')
    async def automod_reset(self, ctx):
        await run(ctx, 'Automod', 'automod', 'reset', {}, 'admin')

    @automod_group.command(name='status', description='View automod status')
    async def automod_status(self, ctx):
        await run(ctx, 'Automod', 'automod', 'status', {}, 'admin')

    @automod_group.command(name='punishment', description='Set automod punishment')
    async def automod_punishment(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'automod', 'punishment', {'text': text}, 'admin')

    @automod_group.command(name='logchannel', description='Set automod log channel')
    async def automod_logchannel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Automod', 'automod', 'logchannel', {'channel': channel}, 'admin')

    @automod_group.command(name='whitelist', description='Whitelist a channel')
    async def automod_whitelist(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Automod', 'automod', 'whitelist', {'channel': channel}, 'admin')

    @automod_group.command(name='unwhitelist', description='Remove channel whitelist')
    async def automod_unwhitelist(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Automod', 'automod', 'unwhitelist', {'channel': channel}, 'admin')

    @automod_group.command(name='whitelisted', description='List whitelisted channels')
    async def automod_whitelisted(self, ctx):
        await run(ctx, 'Automod', 'automod', 'whitelisted', {}, 'admin')

    @automod_group.command(name='strikes', description='View member strikes')
    async def automod_strikes(self, ctx, user: discord.Member = None):
        await run(ctx, 'Automod', 'automod', 'strikes', {'user': user}, 'mod')

    @automod_group.command(name='clearstrikes', description='Clear member strikes')
    async def automod_clearstrikes(self, ctx, user: discord.Member):
        await run(ctx, 'Automod', 'automod', 'clearstrikes', {'user': user}, 'admin')

    @commands.hybrid_group(name='antispam', description='Automod commands')
    async def antispam_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @antispam_group.command(name='enable', description='Enable anti-spam')
    async def antispam_enable(self, ctx):
        await run(ctx, 'Automod', 'antispam', 'enable', {}, 'admin')

    @antispam_group.command(name='disable', description='Disable anti-spam')
    async def antispam_disable(self, ctx):
        await run(ctx, 'Automod', 'antispam', 'disable', {}, 'admin')

    @antispam_group.command(name='limit', description='Messages allowed in window')
    async def antispam_limit(self, ctx, amount: int = 0):
        await run(ctx, 'Automod', 'antispam', 'limit', {'amount': amount}, 'admin')

    @antispam_group.command(name='window', description='Spam window seconds')
    async def antispam_window(self, ctx, amount: int = 0):
        await run(ctx, 'Automod', 'antispam', 'window', {'amount': amount}, 'admin')

    @antispam_group.command(name='config', description='View anti-spam config')
    async def antispam_config(self, ctx):
        await run(ctx, 'Automod', 'antispam', 'config', {}, 'admin')

    @commands.hybrid_group(name='antilink', description='Automod commands')
    async def antilink_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @antilink_group.command(name='enable', description='Block links')
    async def antilink_enable(self, ctx):
        await run(ctx, 'Automod', 'antilink', 'enable', {}, 'admin')

    @antilink_group.command(name='disable', description='Allow links')
    async def antilink_disable(self, ctx):
        await run(ctx, 'Automod', 'antilink', 'disable', {}, 'admin')

    @antilink_group.command(name='allow', description='Allow a domain')
    async def antilink_allow(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'antilink', 'allow', {'text': text}, 'admin')

    @antilink_group.command(name='remove', description='Remove allowed domain')
    async def antilink_remove(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'antilink', 'remove', {'text': text}, 'admin')

    @antilink_group.command(name='list', description='List allowed domains')
    async def antilink_list(self, ctx):
        await run(ctx, 'Automod', 'antilink', 'list', {}, 'admin')

    @antilink_group.command(name='invites', description='Toggle invite blocking on/off')
    async def antilink_invites(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'antilink', 'invites', {'text': text}, 'admin')

    @commands.hybrid_group(name='badwords', description='Automod commands')
    async def badwords_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @badwords_group.command(name='add', description='Add a bad word')
    async def badwords_add(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'badwords', 'add', {'text': text}, 'admin')

    @badwords_group.command(name='remove', description='Remove a bad word')
    async def badwords_remove(self, ctx, text: str = ""):
        await run(ctx, 'Automod', 'badwords', 'remove', {'text': text}, 'admin')

    @badwords_group.command(name='list', description='List bad words')
    async def badwords_list(self, ctx):
        await run(ctx, 'Automod', 'badwords', 'list', {}, 'admin')

    @badwords_group.command(name='clear', description='Clear bad words')
    async def badwords_clear(self, ctx):
        await run(ctx, 'Automod', 'badwords', 'clear', {}, 'admin')

    @badwords_group.command(name='enable', description='Enable bad word filter')
    async def badwords_enable(self, ctx):
        await run(ctx, 'Automod', 'badwords', 'enable', {}, 'admin')

    @badwords_group.command(name='disable', description='Disable bad word filter')
    async def badwords_disable(self, ctx):
        await run(ctx, 'Automod', 'badwords', 'disable', {}, 'admin')

    @commands.hybrid_group(name='anticaps', description='Automod commands')
    async def anticaps_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @anticaps_group.command(name='enable', description='Enable caps filter')
    async def anticaps_enable(self, ctx):
        await run(ctx, 'Automod', 'anticaps', 'enable', {}, 'admin')

    @anticaps_group.command(name='disable', description='Disable caps filter')
    async def anticaps_disable(self, ctx):
        await run(ctx, 'Automod', 'anticaps', 'disable', {}, 'admin')

    @anticaps_group.command(name='percent', description='Caps percent threshold')
    async def anticaps_percent(self, ctx, amount: int = 0):
        await run(ctx, 'Automod', 'anticaps', 'percent', {'amount': amount}, 'admin')

    @anticaps_group.command(name='config', description='View caps config')
    async def anticaps_config(self, ctx):
        await run(ctx, 'Automod', 'anticaps', 'config', {}, 'admin')

    @commands.hybrid_group(name='antimention', description='Automod commands')
    async def antimention_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automod')

    @antimention_group.command(name='enable', description='Enable mention filter')
    async def antimention_enable(self, ctx):
        await run(ctx, 'Automod', 'antimention', 'enable', {}, 'admin')

    @antimention_group.command(name='disable', description='Disable mention filter')
    async def antimention_disable(self, ctx):
        await run(ctx, 'Automod', 'antimention', 'disable', {}, 'admin')

    @antimention_group.command(name='limit', description='Max mentions per message')
    async def antimention_limit(self, ctx, amount: int = 0):
        await run(ctx, 'Automod', 'antimention', 'limit', {'amount': amount}, 'admin')

    @antimention_group.command(name='config', description='View mention config')
    async def antimention_config(self, ctx):
        await run(ctx, 'Automod', 'antimention', 'config', {}, 'admin')

async def setup(bot):
    await bot.add_cog(AutomodCog(bot))
