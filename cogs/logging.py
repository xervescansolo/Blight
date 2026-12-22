"""Logging commands."""
import discord
from discord.ext import commands
from core.actions import run

class LoggingCog(commands.Cog, name='Logging'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='logging', description='Logging commands')
    async def logging_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Logging')

    @logging_group.command(name='setup', description='Create logging channels')
    async def logging_setup(self, ctx):
        await run(ctx, 'Logging', 'logging', 'setup', {}, 'admin')

    @logging_group.command(name='enable', description='Enable logging')
    async def logging_enable(self, ctx):
        await run(ctx, 'Logging', 'logging', 'enable', {}, 'admin')

    @logging_group.command(name='disable', description='Disable logging')
    async def logging_disable(self, ctx):
        await run(ctx, 'Logging', 'logging', 'disable', {}, 'admin')

    @logging_group.command(name='config', description='View logging configuration')
    async def logging_config(self, ctx):
        await run(ctx, 'Logging', 'logging', 'config', {}, 'admin')

    @logging_group.command(name='reset', description='Reset logging settings')
    async def logging_reset(self, ctx):
        await run(ctx, 'Logging', 'logging', 'reset', {}, 'admin')

    @logging_group.command(name='channel', description='Set a log category channel')
    async def logging_channel(self, ctx, channel: discord.TextChannel = None, text: str = ""):
        await run(ctx, 'Logging', 'logging', 'channel', {'channel': channel, 'text': text}, 'admin')

    @logging_group.command(name='message', description='Set message log channel')
    async def logging_message(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'message', {'channel': channel}, 'admin')

    @logging_group.command(name='member', description='Set member log channel')
    async def logging_member(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'member', {'channel': channel}, 'admin')

    @logging_group.command(name='moderation', description='Set moderation log channel')
    async def logging_moderation(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'moderation', {'channel': channel}, 'admin')

    @logging_group.command(name='voice', description='Set voice log channel')
    async def logging_voice(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'voice', {'channel': channel}, 'admin')

    @logging_group.command(name='server', description='Set server log channel')
    async def logging_server(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'server', {'channel': channel}, 'admin')

    @logging_group.command(name='ignore', description='Ignore a channel in logs')
    async def logging_ignore(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'ignore', {'channel': channel}, 'admin')

    @logging_group.command(name='unignore', description='Stop ignoring a channel')
    async def logging_unignore(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Logging', 'logging', 'unignore', {'channel': channel}, 'admin')

    @logging_group.command(name='ignored', description='List ignored channels')
    async def logging_ignored(self, ctx):
        await run(ctx, 'Logging', 'logging', 'ignored', {}, 'admin')

    @logging_group.command(name='test', description='Send a test log')
    async def logging_test(self, ctx):
        await run(ctx, 'Logging', 'logging', 'test', {}, 'admin')

    @logging_group.command(name='status', description='View logging status')
    async def logging_status(self, ctx):
        await run(ctx, 'Logging', 'logging', 'status', {}, 'admin')

async def setup(bot):
    await bot.add_cog(LoggingCog(bot))
