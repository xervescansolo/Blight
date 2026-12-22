"""Suggestions commands."""
import discord
from discord.ext import commands
from core.actions import run

class SuggestionsCog(commands.Cog, name='Suggestions'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='suggestions', description='Suggestions commands')
    async def suggestions_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Suggestions')

    @suggestions_group.command(name='setup', description='Set up suggestions')
    async def suggestions_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Suggestions', 'suggestions', 'setup', {'channel': channel}, 'admin')

    @suggestions_group.command(name='enable', description='Enable suggestions')
    async def suggestions_enable(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'enable', {}, 'admin')

    @suggestions_group.command(name='disable', description='Disable suggestions')
    async def suggestions_disable(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'disable', {}, 'admin')

    @suggestions_group.command(name='config', description='View suggestions config')
    async def suggestions_config(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'config', {}, 'admin')

    @suggestions_group.command(name='reset', description='Reset suggestions')
    async def suggestions_reset(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'reset', {}, 'admin')

    @suggestions_group.command(name='channel', description='Set suggestions channel')
    async def suggestions_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Suggestions', 'suggestions', 'channel', {'channel': channel}, 'admin')

    @suggestions_group.command(name='suggest', description='Submit a suggestion')
    async def suggestions_suggest(self, ctx, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'suggest', {'text': text}, '')

    @suggestions_group.command(name='approve', description='Approve a suggestion')
    async def suggestions_approve(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'approve', {'amount': amount, 'text': text}, 'manage_guild')

    @suggestions_group.command(name='deny', description='Deny a suggestion')
    async def suggestions_deny(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'deny', {'amount': amount, 'text': text}, 'manage_guild')

    @suggestions_group.command(name='consider', description='Mark suggestion considered')
    async def suggestions_consider(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'consider', {'amount': amount, 'text': text}, 'manage_guild')

    @suggestions_group.command(name='implemented', description='Mark suggestion implemented')
    async def suggestions_implemented(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'implemented', {'amount': amount, 'text': text}, 'manage_guild')

    @suggestions_group.command(name='list', description='List recent suggestions')
    async def suggestions_list(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'list', {}, '')

    @suggestions_group.command(name='top', description='Top voted suggestions')
    async def suggestions_top(self, ctx):
        await run(ctx, 'Suggestions', 'suggestions', 'top', {}, '')

    @suggestions_group.command(name='anonymous', description='Toggle anonymous suggestions')
    async def suggestions_anonymous(self, ctx, text: str = ""):
        await run(ctx, 'Suggestions', 'suggestions', 'anonymous', {'text': text}, 'admin')

async def setup(bot):
    await bot.add_cog(SuggestionsCog(bot))
