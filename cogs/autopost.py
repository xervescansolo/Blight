"""Autopost commands."""
import discord
from discord.ext import commands
from core.actions import run

class AutopostCog(commands.Cog, name='Autopost'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='autopost', description='Autopost commands')
    async def autopost_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Autopost')

    @autopost_group.command(name='setup', description='Set up autopost')
    async def autopost_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Autopost', 'autopost', 'setup', {'channel': channel}, 'admin')

    @autopost_group.command(name='enable', description='Enable autopost')
    async def autopost_enable(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'enable', {}, 'admin')

    @autopost_group.command(name='disable', description='Disable autopost')
    async def autopost_disable(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'disable', {}, 'admin')

    @autopost_group.command(name='config', description='View autopost config')
    async def autopost_config(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'config', {}, 'admin')

    @autopost_group.command(name='reset', description='Reset autopost')
    async def autopost_reset(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'reset', {}, 'admin')

    @autopost_group.command(name='channel', description='Set autopost channel')
    async def autopost_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Autopost', 'autopost', 'channel', {'channel': channel}, 'admin')

    @autopost_group.command(name='interval', description='Set interval seconds')
    async def autopost_interval(self, ctx, amount: int = 0):
        await run(ctx, 'Autopost', 'autopost', 'interval', {'amount': amount}, 'admin')

    @autopost_group.command(name='add', description='Add an image URL')
    async def autopost_add(self, ctx, text: str = ""):
        await run(ctx, 'Autopost', 'autopost', 'add', {'text': text}, 'admin')

    @autopost_group.command(name='remove', description='Remove an image URL')
    async def autopost_remove(self, ctx, amount: int = 0):
        await run(ctx, 'Autopost', 'autopost', 'remove', {'amount': amount}, 'admin')

    @autopost_group.command(name='list', description='List autopost images')
    async def autopost_list(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'list', {}, 'admin')

    @autopost_group.command(name='post', description='Post one now')
    async def autopost_post(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'post', {}, 'admin')

    @autopost_group.command(name='clear', description='Clear autopost images')
    async def autopost_clear(self, ctx):
        await run(ctx, 'Autopost', 'autopost', 'clear', {}, 'admin')

async def setup(bot):
    await bot.add_cog(AutopostCog(bot))
