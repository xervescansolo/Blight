"""Feedback commands."""
import discord
from discord.ext import commands
from core.actions import run

class FeedbackCog(commands.Cog, name='Feedback'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='feedback', description='Feedback commands')
    async def feedback_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Feedback')

    @feedback_group.command(name='setup', description='Set up feedback')
    async def feedback_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Feedback', 'feedback', 'setup', {'channel': channel}, 'admin')

    @feedback_group.command(name='enable', description='Enable feedback')
    async def feedback_enable(self, ctx):
        await run(ctx, 'Feedback', 'feedback', 'enable', {}, 'admin')

    @feedback_group.command(name='disable', description='Disable feedback')
    async def feedback_disable(self, ctx):
        await run(ctx, 'Feedback', 'feedback', 'disable', {}, 'admin')

    @feedback_group.command(name='config', description='View feedback config')
    async def feedback_config(self, ctx):
        await run(ctx, 'Feedback', 'feedback', 'config', {}, 'admin')

    @feedback_group.command(name='reset', description='Reset feedback')
    async def feedback_reset(self, ctx):
        await run(ctx, 'Feedback', 'feedback', 'reset', {}, 'admin')

    @feedback_group.command(name='channel', description='Set feedback channel')
    async def feedback_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Feedback', 'feedback', 'channel', {'channel': channel}, 'admin')

    @feedback_group.command(name='send', description='Send feedback')
    async def feedback_send(self, ctx, text: str = ""):
        await run(ctx, 'Feedback', 'feedback', 'send', {'text': text}, '')

    @feedback_group.command(name='list', description='List recent feedback')
    async def feedback_list(self, ctx):
        await run(ctx, 'Feedback', 'feedback', 'list', {}, 'admin')

    @feedback_group.command(name='reply', description='Reply to feedback')
    async def feedback_reply(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Feedback', 'feedback', 'reply', {'amount': amount, 'text': text}, 'manage_guild')

    @feedback_group.command(name='close', description='Close feedback')
    async def feedback_close(self, ctx, amount: int = 0):
        await run(ctx, 'Feedback', 'feedback', 'close', {'amount': amount}, 'manage_guild')

    @feedback_group.command(name='anonymous', description='Toggle anonymous feedback')
    async def feedback_anonymous(self, ctx, text: str = ""):
        await run(ctx, 'Feedback', 'feedback', 'anonymous', {'text': text}, 'admin')

async def setup(bot):
    await bot.add_cog(FeedbackCog(bot))
