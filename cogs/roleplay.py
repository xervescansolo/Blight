"""Roleplay commands."""
import discord
from discord.ext import commands
from core.actions import run

class RoleplayCog(commands.Cog, name='Roleplay'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='roleplay', description='Roleplay commands')
    async def roleplay_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Roleplay')

    @roleplay_group.command(name='hug', description='Roleplay action: hug')
    async def roleplay_hug(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'hug', {'user': user}, '')

    @roleplay_group.command(name='kiss', description='Roleplay action: kiss')
    async def roleplay_kiss(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'kiss', {'user': user}, '')

    @roleplay_group.command(name='pat', description='Roleplay action: pat')
    async def roleplay_pat(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'pat', {'user': user}, '')

    @roleplay_group.command(name='slap', description='Roleplay action: slap')
    async def roleplay_slap(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'slap', {'user': user}, '')

    @roleplay_group.command(name='poke', description='Roleplay action: poke')
    async def roleplay_poke(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'poke', {'user': user}, '')

    @roleplay_group.command(name='wave', description='Roleplay action: wave')
    async def roleplay_wave(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'wave', {'user': user}, '')

    @roleplay_group.command(name='smile', description='Roleplay action: smile')
    async def roleplay_smile(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'smile', {'user': user}, '')

    @roleplay_group.command(name='cry', description='Roleplay action: cry')
    async def roleplay_cry(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'cry', {'user': user}, '')

    @roleplay_group.command(name='laugh', description='Roleplay action: laugh')
    async def roleplay_laugh(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'laugh', {'user': user}, '')

    @roleplay_group.command(name='dance', description='Roleplay action: dance')
    async def roleplay_dance(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'dance', {'user': user}, '')

    @roleplay_group.command(name='wink', description='Roleplay action: wink')
    async def roleplay_wink(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'wink', {'user': user}, '')

    @roleplay_group.command(name='blush', description='Roleplay action: blush')
    async def roleplay_blush(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'blush', {'user': user}, '')

    @roleplay_group.command(name='highfive', description='Roleplay action: highfive')
    async def roleplay_highfive(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'highfive', {'user': user}, '')

    @roleplay_group.command(name='handshake', description='Roleplay action: handshake')
    async def roleplay_handshake(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'handshake', {'user': user}, '')

    @roleplay_group.command(name='cuddle', description='Roleplay action: cuddle')
    async def roleplay_cuddle(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'cuddle', {'user': user}, '')

    @roleplay_group.command(name='feed', description='Roleplay action: feed')
    async def roleplay_feed(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'feed', {'user': user}, '')

    @roleplay_group.command(name='tickle', description='Roleplay action: tickle')
    async def roleplay_tickle(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'tickle', {'user': user}, '')

    @roleplay_group.command(name='bite', description='Roleplay action: bite')
    async def roleplay_bite(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'bite', {'user': user}, '')

    @roleplay_group.command(name='bonk', description='Roleplay action: bonk')
    async def roleplay_bonk(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'bonk', {'user': user}, '')

    @roleplay_group.command(name='yeet', description='Roleplay action: yeet')
    async def roleplay_yeet(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'yeet', {'user': user}, '')

    @roleplay_group.command(name='sleep', description='Roleplay action: sleep')
    async def roleplay_sleep(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'sleep', {'user': user}, '')

    @roleplay_group.command(name='thumbsup', description='Roleplay action: thumbsup')
    async def roleplay_thumbsup(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'thumbsup', {'user': user}, '')

    @roleplay_group.command(name='happy', description='Roleplay action: happy')
    async def roleplay_happy(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'happy', {'user': user}, '')

    @roleplay_group.command(name='angry', description='Roleplay action: angry')
    async def roleplay_angry(self, ctx, user: discord.Member = None):
        await run(ctx, 'Roleplay', 'roleplay', 'angry', {'user': user}, '')

async def setup(bot):
    await bot.add_cog(RoleplayCog(bot))
