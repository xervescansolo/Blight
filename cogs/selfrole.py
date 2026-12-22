"""Selfrole commands."""
import discord
from discord.ext import commands
from core.actions import run

class SelfroleCog(commands.Cog, name='Selfrole'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='selfrole', description='Selfrole commands')
    async def selfrole_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Selfrole')

    @selfrole_group.command(name='setup', description='Set up selfroles')
    async def selfrole_setup(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'setup', {}, 'admin')

    @selfrole_group.command(name='enable', description='Enable selfroles')
    async def selfrole_enable(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'enable', {}, 'admin')

    @selfrole_group.command(name='disable', description='Disable selfroles')
    async def selfrole_disable(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'disable', {}, 'admin')

    @selfrole_group.command(name='config', description='View selfrole config')
    async def selfrole_config(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'config', {}, 'admin')

    @selfrole_group.command(name='add', description='Add selfrole with label')
    async def selfrole_add(self, ctx, role: discord.Role = None, text: str = ""):
        await run(ctx, 'Selfrole', 'selfrole', 'add', {'role': role, 'text': text}, 'admin')

    @selfrole_group.command(name='remove', description='Remove a selfrole')
    async def selfrole_remove(self, ctx, role: discord.Role = None):
        await run(ctx, 'Selfrole', 'selfrole', 'remove', {'role': role}, 'admin')

    @selfrole_group.command(name='list', description='List selfroles')
    async def selfrole_list(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'list', {}, '')

    @selfrole_group.command(name='panel', description='Send selfrole panel')
    async def selfrole_panel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Selfrole', 'selfrole', 'panel', {'channel': channel}, 'admin')

    @selfrole_group.command(name='clear', description='Clear selfroles')
    async def selfrole_clear(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'clear', {}, 'admin')

    @selfrole_group.command(name='max', description='Max selfroles per member')
    async def selfrole_max(self, ctx, amount: int = 0):
        await run(ctx, 'Selfrole', 'selfrole', 'max', {'amount': amount}, 'admin')

    @selfrole_group.command(name='reset', description='Reset selfroles')
    async def selfrole_reset(self, ctx):
        await run(ctx, 'Selfrole', 'selfrole', 'reset', {}, 'admin')

    @selfrole_group.command(name='mode', description='Set panel mode button/select')
    async def selfrole_mode(self, ctx, text: str = ""):
        await run(ctx, 'Selfrole', 'selfrole', 'mode', {'text': text}, 'admin')

async def setup(bot):
    await bot.add_cog(SelfroleCog(bot))
