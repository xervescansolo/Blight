"""Greet & Farewell commands."""
import discord
from discord.ext import commands
from core.actions import run

class GreetFarewellCog(commands.Cog, name='Greet & Farewell'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='greet', description='Greet & Farewell commands')
    async def greet_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Greet & Farewell')

    @greet_group.command(name='setup', description='Set up welcome messages')
    async def greet_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Greet & Farewell', 'greet', 'setup', {'channel': channel}, 'admin')

    @greet_group.command(name='enable', description='Enable welcome')
    async def greet_enable(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'enable', {}, 'admin')

    @greet_group.command(name='disable', description='Disable welcome')
    async def greet_disable(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'disable', {}, 'admin')

    @greet_group.command(name='config', description='View welcome configuration')
    async def greet_config(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'config', {}, 'admin')

    @greet_group.command(name='channel', description='Set welcome channel')
    async def greet_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Greet & Farewell', 'greet', 'channel', {'channel': channel}, 'admin')

    @greet_group.command(name='message', description='Set welcome message')
    async def greet_message(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'greet', 'message', {'text': text}, 'admin')

    @greet_group.command(name='test', description='Test welcome message')
    async def greet_test(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'test', {}, 'admin')

    @greet_group.command(name='variables', description='List message variables')
    async def greet_variables(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'variables', {}, '')

    @greet_group.command(name='embed', description='Toggle welcome card style on/off')
    async def greet_embed(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'greet', 'embed', {'text': text}, 'admin')

    @greet_group.command(name='reset', description='Reset welcome settings')
    async def greet_reset(self, ctx):
        await run(ctx, 'Greet & Farewell', 'greet', 'reset', {}, 'admin')

    @greet_group.command(name='autorole', description='Set welcome autorole')
    async def greet_autorole(self, ctx, role: discord.Role = None):
        await run(ctx, 'Greet & Farewell', 'greet', 'autorole', {'role': role}, 'admin')

    @greet_group.command(name='dm', description='Toggle welcome DM on/off')
    async def greet_dm(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'greet', 'dm', {'text': text}, 'admin')

    @greet_group.command(name='dmmessage', description='Set welcome DM message')
    async def greet_dmmessage(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'greet', 'dmmessage', {'text': text}, 'admin')

    @greet_group.command(name='image', description='Set welcome image URL')
    async def greet_image(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'greet', 'image', {'text': text}, 'admin')

    @commands.hybrid_group(name='farewell', description='Greet & Farewell commands')
    async def farewell_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Greet & Farewell')

    @farewell_group.command(name='setup', description='Set up farewell messages')
    async def farewell_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Greet & Farewell', 'farewell', 'setup', {'channel': channel}, 'admin')

    @farewell_group.command(name='enable', description='Enable farewell')
    async def farewell_enable(self, ctx):
        await run(ctx, 'Greet & Farewell', 'farewell', 'enable', {}, 'admin')

    @farewell_group.command(name='disable', description='Disable farewell')
    async def farewell_disable(self, ctx):
        await run(ctx, 'Greet & Farewell', 'farewell', 'disable', {}, 'admin')

    @farewell_group.command(name='config', description='View farewell configuration')
    async def farewell_config(self, ctx):
        await run(ctx, 'Greet & Farewell', 'farewell', 'config', {}, 'admin')

    @farewell_group.command(name='channel', description='Set farewell channel')
    async def farewell_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Greet & Farewell', 'farewell', 'channel', {'channel': channel}, 'admin')

    @farewell_group.command(name='message', description='Set farewell message')
    async def farewell_message(self, ctx, text: str = ""):
        await run(ctx, 'Greet & Farewell', 'farewell', 'message', {'text': text}, 'admin')

    @farewell_group.command(name='test', description='Test farewell message')
    async def farewell_test(self, ctx):
        await run(ctx, 'Greet & Farewell', 'farewell', 'test', {}, 'admin')

    @farewell_group.command(name='reset', description='Reset farewell settings')
    async def farewell_reset(self, ctx):
        await run(ctx, 'Greet & Farewell', 'farewell', 'reset', {}, 'admin')

async def setup(bot):
    await bot.add_cog(GreetFarewellCog(bot))
