"""Giveaways commands."""
import discord
from discord.ext import commands
from core.actions import run

class GiveawaysCog(commands.Cog, name='Giveaways'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='giveaway', description='Giveaways commands')
    async def giveaway_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Giveaways')

    @giveaway_group.command(name='start', description='Start a giveaway (duration prize winners)')
    async def giveaway_start(self, ctx, text: str = "", text2: str = "", amount: int = None):
        await run(ctx, 'Giveaways', 'giveaway', 'start', {'text': text, 'text2': text2, 'amount': amount}, 'manage_guild')

    @giveaway_group.command(name='edit', description='Edit giveaway prize')
    async def giveaway_edit(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Giveaways', 'giveaway', 'edit', {'amount': amount, 'text': text}, 'manage_guild')

    @giveaway_group.command(name='reroll', description='Reroll a giveaway')
    async def giveaway_reroll(self, ctx, amount: int = None):
        await run(ctx, 'Giveaways', 'giveaway', 'reroll', {'amount': amount}, 'manage_guild')

    @giveaway_group.command(name='end', description='End a giveaway early')
    async def giveaway_end(self, ctx, amount: int = None):
        await run(ctx, 'Giveaways', 'giveaway', 'end', {'amount': amount}, 'manage_guild')

    @giveaway_group.command(name='list', description='List active giveaways')
    async def giveaway_list(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'list', {}, '')

    @giveaway_group.command(name='setup', description='Set giveaway channel')
    async def giveaway_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Giveaways', 'giveaway', 'setup', {'channel': channel}, 'admin')

    @giveaway_group.command(name='config', description='View giveaway config')
    async def giveaway_config(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'config', {}, 'admin')

    @giveaway_group.command(name='enable', description='Enable giveaways')
    async def giveaway_enable(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'enable', {}, 'admin')

    @giveaway_group.command(name='disable', description='Disable giveaways')
    async def giveaway_disable(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'disable', {}, 'admin')

    @giveaway_group.command(name='blacklist', description='Blacklist from giveaways')
    async def giveaway_blacklist(self, ctx, user: discord.Member):
        await run(ctx, 'Giveaways', 'giveaway', 'blacklist', {'user': user}, 'admin')

    @giveaway_group.command(name='unblacklist', description='Remove giveaway blacklist')
    async def giveaway_unblacklist(self, ctx, user: discord.Member):
        await run(ctx, 'Giveaways', 'giveaway', 'unblacklist', {'user': user}, 'admin')

    @giveaway_group.command(name='blacklisted', description='List giveaway blacklist')
    async def giveaway_blacklisted(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'blacklisted', {}, 'admin')

    @giveaway_group.command(name='entries', description='View giveaway entries')
    async def giveaway_entries(self, ctx, amount: int = 0):
        await run(ctx, 'Giveaways', 'giveaway', 'entries', {'amount': amount}, '')

    @giveaway_group.command(name='winchance', description='View your win chance info')
    async def giveaway_winchance(self, ctx):
        await run(ctx, 'Giveaways', 'giveaway', 'winchance', {}, '')

async def setup(bot):
    await bot.add_cog(GiveawaysCog(bot))
