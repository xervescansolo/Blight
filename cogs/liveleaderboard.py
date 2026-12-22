"""LiveLeaderboard commands."""
import discord
from discord.ext import commands
from core.actions import run

class LiveleaderboardCog(commands.Cog, name='LiveLeaderboard'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='liveleaderboard', description='LiveLeaderboard commands')
    async def liveleaderboard_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'LiveLeaderboard')

    @liveleaderboard_group.command(name='setup', description='Set up live leaderboard')
    async def liveleaderboard_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'setup', {'channel': channel}, 'admin')

    @liveleaderboard_group.command(name='reset', description='Reset live leaderboard')
    async def liveleaderboard_reset(self, ctx):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'reset', {}, 'admin')

    @liveleaderboard_group.command(name='enable', description='Enable live leaderboard')
    async def liveleaderboard_enable(self, ctx):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'enable', {}, 'admin')

    @liveleaderboard_group.command(name='disable', description='Disable live leaderboard')
    async def liveleaderboard_disable(self, ctx):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'disable', {}, 'admin')

    @liveleaderboard_group.command(name='config', description='View live leaderboard config')
    async def liveleaderboard_config(self, ctx):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'config', {}, 'admin')

    @liveleaderboard_group.command(name='type', description='Set type messages/voice/invites')
    async def liveleaderboard_type(self, ctx, text: str = ""):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'type', {'text': text}, 'admin')

    @liveleaderboard_group.command(name='refresh', description='Refresh leaderboard now')
    async def liveleaderboard_refresh(self, ctx):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'refresh', {}, 'admin')

    @liveleaderboard_group.command(name='channel', description='Set leaderboard channel')
    async def liveleaderboard_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'LiveLeaderboard', 'liveleaderboard', 'channel', {'channel': channel}, 'admin')

async def setup(bot):
    await bot.add_cog(LiveleaderboardCog(bot))
