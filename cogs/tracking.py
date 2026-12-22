"""Tracking commands."""
import discord
from discord.ext import commands
from core.actions import run

class TrackingCog(commands.Cog, name='Tracking'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='tracking', description='Tracking commands')
    async def tracking_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Tracking')

    @tracking_group.command(name='invites', description='View invite count')
    async def tracking_invites(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'invites', {'user': user}, '')

    @tracking_group.command(name='inviter', description='Who invited a member')
    async def tracking_inviter(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'inviter', {'user': user}, '')

    @tracking_group.command(name='invited', description='Members invited by user')
    async def tracking_invited(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'invited', {'user': user}, '')

    @tracking_group.command(name='inviteinfo', description='Invite code information')
    async def tracking_inviteinfo(self, ctx, text: str = ""):
        await run(ctx, 'Tracking', 'tracking', 'inviteinfo', {'text': text}, '')

    @tracking_group.command(name='addinvites', description='Add invites to a member')
    async def tracking_addinvites(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'addinvites', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='removeinvites', description='Remove invites')
    async def tracking_removeinvites(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'removeinvites', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='clearinvites', description='Clear invite count')
    async def tracking_clearinvites(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'clearinvites', {'user': user}, 'admin')

    @tracking_group.command(name='resetinvites', description='Reset all invites')
    async def tracking_resetinvites(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'resetinvites', {}, 'admin')

    @tracking_group.command(name='messages', description='View message count')
    async def tracking_messages(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'messages', {'user': user}, '')

    @tracking_group.command(name='addmessages', description='Add message count')
    async def tracking_addmessages(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'addmessages', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='removemessages', description='Remove message count')
    async def tracking_removemessages(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'removemessages', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='clearmessages', description='Clear message count')
    async def tracking_clearmessages(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'clearmessages', {'user': user}, 'admin')

    @tracking_group.command(name='resetmessages', description='Reset all message counts')
    async def tracking_resetmessages(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'resetmessages', {}, 'admin')

    @tracking_group.command(name='vc', description='View voice time')
    async def tracking_vc(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'vc', {'user': user}, '')

    @tracking_group.command(name='addvoicetime', description='Add voice minutes')
    async def tracking_addvoicetime(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'addvoicetime', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='reducevoicetime', description='Reduce voice minutes')
    async def tracking_reducevoicetime(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Tracking', 'tracking', 'reducevoicetime', {'user': user, 'amount': amount}, 'admin')

    @tracking_group.command(name='clearvoicetime', description='Clear voice time')
    async def tracking_clearvoicetime(self, ctx, user: discord.Member = None):
        await run(ctx, 'Tracking', 'tracking', 'clearvoicetime', {'user': user}, 'admin')

    @tracking_group.command(name='resetvoice', description='Reset all voice time')
    async def tracking_resetvoice(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'resetvoice', {}, 'admin')

    @tracking_group.command(name='trackingsetup', description='Set up tracking')
    async def tracking_trackingsetup(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'trackingsetup', {}, 'admin')

    @tracking_group.command(name='trackingconfig', description='View tracking config')
    async def tracking_trackingconfig(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'trackingconfig', {}, 'admin')

    @tracking_group.command(name='setresettime', description='Set daily reset time')
    async def tracking_setresettime(self, ctx, text: str = ""):
        await run(ctx, 'Tracking', 'tracking', 'setresettime', {'text': text}, 'admin')

    @tracking_group.command(name='weeklyvoice', description='Weekly voice info')
    async def tracking_weeklyvoice(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'weeklyvoice', {}, '')

    @tracking_group.command(name='dailyvoice', description='Daily voice info')
    async def tracking_dailyvoice(self, ctx):
        await run(ctx, 'Tracking', 'tracking', 'dailyvoice', {}, '')

    @commands.hybrid_group(name='leaderboard', description='Tracking commands')
    async def leaderboard_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Tracking')

    @leaderboard_group.command(name='invites', description='Invite leaderboard')
    async def leaderboard_invites(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'invites', {}, '')

    @leaderboard_group.command(name='votes', description='Vote leaderboard')
    async def leaderboard_votes(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'votes', {}, '')

    @leaderboard_group.command(name='messages', description='Message leaderboard')
    async def leaderboard_messages(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'messages', {}, '')

    @leaderboard_group.command(name='dailymessages', description='Daily message leaderboard')
    async def leaderboard_dailymessages(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'dailymessages', {}, '')

    @leaderboard_group.command(name='weeklymessages', description='Weekly message leaderboard')
    async def leaderboard_weeklymessages(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'weeklymessages', {}, '')

    @leaderboard_group.command(name='voice', description='Voice leaderboard')
    async def leaderboard_voice(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'voice', {}, '')

    @leaderboard_group.command(name='dailyvoice', description='Daily voice leaderboard')
    async def leaderboard_dailyvoice(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'dailyvoice', {}, '')

    @leaderboard_group.command(name='weeklyvoice', description='Weekly voice leaderboard')
    async def leaderboard_weeklyvoice(self, ctx):
        await run(ctx, 'Tracking', 'leaderboard', 'weeklyvoice', {}, '')

async def setup(bot):
    await bot.add_cog(TrackingCog(bot))
