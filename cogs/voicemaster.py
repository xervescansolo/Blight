"""Voicemaster commands."""
import discord
from discord.ext import commands
from core.actions import run

class VoicemasterCog(commands.Cog, name='Voicemaster'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='voicemaster', description='Voicemaster commands')
    async def voicemaster_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Voicemaster')

    @voicemaster_group.command(name='setup', description='Create join-to-create setup')
    async def voicemaster_setup(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'setup', {}, 'admin')

    @voicemaster_group.command(name='enable', description='Enable voicemaster')
    async def voicemaster_enable(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'enable', {}, 'admin')

    @voicemaster_group.command(name='disable', description='Disable voicemaster')
    async def voicemaster_disable(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'disable', {}, 'admin')

    @voicemaster_group.command(name='config', description='View voicemaster config')
    async def voicemaster_config(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'config', {}, 'admin')

    @voicemaster_group.command(name='reset', description='Reset voicemaster')
    async def voicemaster_reset(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'reset', {}, 'admin')

    @voicemaster_group.command(name='panel', description='Send control panel')
    async def voicemaster_panel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Voicemaster', 'voicemaster', 'panel', {'channel': channel}, 'admin')

    @voicemaster_group.command(name='category', description='Set temp voice category by ID')
    async def voicemaster_category(self, ctx, text: str = ""):
        await run(ctx, 'Voicemaster', 'voicemaster', 'category', {'text': text}, 'admin')

    @voicemaster_group.command(name='name', description='Rename your temp channel')
    async def voicemaster_name(self, ctx, text: str = ""):
        await run(ctx, 'Voicemaster', 'voicemaster', 'name', {'text': text}, '')

    @voicemaster_group.command(name='limit', description='Set your channel user limit')
    async def voicemaster_limit(self, ctx, amount: int = 0):
        await run(ctx, 'Voicemaster', 'voicemaster', 'limit', {'amount': amount}, '')

    @voicemaster_group.command(name='lock', description='Lock your temp channel')
    async def voicemaster_lock(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'lock', {}, '')

    @voicemaster_group.command(name='unlock', description='Unlock your temp channel')
    async def voicemaster_unlock(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'unlock', {}, '')

    @voicemaster_group.command(name='hide', description='Hide your temp channel')
    async def voicemaster_hide(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'hide', {}, '')

    @voicemaster_group.command(name='unhide', description='Unhide your temp channel')
    async def voicemaster_unhide(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'unhide', {}, '')

    @voicemaster_group.command(name='claim', description='Claim an abandoned temp channel')
    async def voicemaster_claim(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'claim', {}, '')

    @voicemaster_group.command(name='transfer', description='Transfer channel ownership')
    async def voicemaster_transfer(self, ctx, user: discord.Member):
        await run(ctx, 'Voicemaster', 'voicemaster', 'transfer', {'user': user}, '')

    @voicemaster_group.command(name='permit', description='Permit a user to join')
    async def voicemaster_permit(self, ctx, user: discord.Member):
        await run(ctx, 'Voicemaster', 'voicemaster', 'permit', {'user': user}, '')

    @voicemaster_group.command(name='reject', description='Reject a user from channel')
    async def voicemaster_reject(self, ctx, user: discord.Member):
        await run(ctx, 'Voicemaster', 'voicemaster', 'reject', {'user': user}, '')

    @voicemaster_group.command(name='bitrate', description='Set channel bitrate')
    async def voicemaster_bitrate(self, ctx, amount: int = 0):
        await run(ctx, 'Voicemaster', 'voicemaster', 'bitrate', {'amount': amount}, '')

    @voicemaster_group.command(name='region', description='Set voice region')
    async def voicemaster_region(self, ctx, text: str = ""):
        await run(ctx, 'Voicemaster', 'voicemaster', 'region', {'text': text}, '')

    @voicemaster_group.command(name='info', description='View your temp channel info')
    async def voicemaster_info(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'info', {}, '')

    @voicemaster_group.command(name='delete', description='Delete your temp channel')
    async def voicemaster_delete(self, ctx):
        await run(ctx, 'Voicemaster', 'voicemaster', 'delete', {}, '')

    @voicemaster_group.command(name='invite', description='Invite user to your channel')
    async def voicemaster_invite(self, ctx, user: discord.Member):
        await run(ctx, 'Voicemaster', 'voicemaster', 'invite', {'user': user}, '')

async def setup(bot):
    await bot.add_cog(VoicemasterCog(bot))
