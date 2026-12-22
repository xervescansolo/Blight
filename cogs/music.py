"""Music commands."""
import discord
from discord.ext import commands
from core.actions import run

class MusicCog(commands.Cog, name='Music'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='music', description='Music commands')
    async def music_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Music')

    @music_group.command(name='play', description='Play a song or search')
    async def music_play(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'music', 'play', {'text': text}, '')

    @music_group.command(name='search', description='Search and pick a song')
    async def music_search(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'music', 'search', {'text': text}, '')

    @music_group.command(name='spotify', description='Play from Spotify link or search')
    async def music_spotify(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'music', 'spotify', {'text': text}, '')

    @music_group.command(name='similar', description='Play similar tracks')
    async def music_similar(self, ctx):
        await run(ctx, 'Music', 'music', 'similar', {}, '')

    @music_group.command(name='nowplaying', description='Show current track')
    async def music_nowplaying(self, ctx):
        await run(ctx, 'Music', 'music', 'nowplaying', {}, '')

    @music_group.command(name='queue', description='Show the queue')
    async def music_queue(self, ctx, amount: int = None):
        await run(ctx, 'Music', 'music', 'queue', {'amount': amount}, '')

    @music_group.command(name='skip', description='Skip current track')
    async def music_skip(self, ctx):
        await run(ctx, 'Music', 'music', 'skip', {}, '')

    @music_group.command(name='skipto', description='Skip to queue position')
    async def music_skipto(self, ctx, amount: int = 0):
        await run(ctx, 'Music', 'music', 'skipto', {'amount': amount}, '')

    @music_group.command(name='previous', description='Play previous track')
    async def music_previous(self, ctx):
        await run(ctx, 'Music', 'music', 'previous', {}, '')

    @music_group.command(name='pause', description='Pause playback')
    async def music_pause(self, ctx):
        await run(ctx, 'Music', 'music', 'pause', {}, '')

    @music_group.command(name='resume', description='Resume playback')
    async def music_resume(self, ctx):
        await run(ctx, 'Music', 'music', 'resume', {}, '')

    @music_group.command(name='stop', description='Stop and clear queue')
    async def music_stop(self, ctx):
        await run(ctx, 'Music', 'music', 'stop', {}, '')

    @music_group.command(name='volume', description='Set or view volume')
    async def music_volume(self, ctx, amount: int = None):
        await run(ctx, 'Music', 'music', 'volume', {'amount': amount}, '')

    @music_group.command(name='seek', description='Seek to a timestamp')
    async def music_seek(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'music', 'seek', {'text': text}, '')

    @music_group.command(name='loop', description='Loop off/track/queue')
    async def music_loop(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'music', 'loop', {'text': text}, '')

    @music_group.command(name='shuffle', description='Shuffle the queue')
    async def music_shuffle(self, ctx):
        await run(ctx, 'Music', 'music', 'shuffle', {}, '')

    @music_group.command(name='move', description='Move a queue track')
    async def music_move(self, ctx, amount: int = 0, amount2: int = 0):
        await run(ctx, 'Music', 'music', 'move', {'amount': amount, 'amount2': amount2}, '')

    @music_group.command(name='remove', description='Remove a queue track')
    async def music_remove(self, ctx, amount: int = 0):
        await run(ctx, 'Music', 'music', 'remove', {'amount': amount}, '')

    @music_group.command(name='clear', description='Clear the queue')
    async def music_clear(self, ctx):
        await run(ctx, 'Music', 'music', 'clear', {}, '')

    @music_group.command(name='grab', description='DM yourself the current track')
    async def music_grab(self, ctx):
        await run(ctx, 'Music', 'music', 'grab', {}, '')

    @music_group.command(name='join', description='Join your voice channel')
    async def music_join(self, ctx):
        await run(ctx, 'Music', 'music', 'join', {}, '')

    @music_group.command(name='rejoin', description='Rejoin voice channel')
    async def music_rejoin(self, ctx):
        await run(ctx, 'Music', 'music', 'rejoin', {}, '')

    @music_group.command(name='leave', description='Leave voice channel')
    async def music_leave(self, ctx):
        await run(ctx, 'Music', 'music', 'leave', {}, '')

    @music_group.command(name='forcefix', description='Force-fix the player')
    async def music_forcefix(self, ctx):
        await run(ctx, 'Music', 'music', 'forcefix', {}, '')

    @commands.hybrid_group(name='player', description='Music commands')
    async def player_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Music')

    @player_group.command(name='stay247', description='Toggle 24/7 mode')
    async def player_stay247(self, ctx):
        await run(ctx, 'Music', 'player', 'stay247', {}, 'admin')

    @player_group.command(name='autoplay', description='Toggle autoplay on/off')
    async def player_autoplay(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'player', 'autoplay', {'text': text}, '')

    @player_group.command(name='fairplay', description='Toggle fair queue on/off')
    async def player_fairplay(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'player', 'fairplay', {'text': text}, '')

    @player_group.command(name='lyrics', description='Get song lyrics')
    async def player_lyrics(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'player', 'lyrics', {'text': text}, '')

    @player_group.command(name='like', description='Like current track')
    async def player_like(self, ctx):
        await run(ctx, 'Music', 'player', 'like', {}, '')

    @player_group.command(name='dislike', description='Dislike current track')
    async def player_dislike(self, ctx):
        await run(ctx, 'Music', 'player', 'dislike', {}, '')

    @player_group.command(name='showliked', description='Show your liked tracks')
    async def player_showliked(self, ctx):
        await run(ctx, 'Music', 'player', 'showliked', {}, '')

    @player_group.command(name='playliked', description='Play your liked tracks')
    async def player_playliked(self, ctx):
        await run(ctx, 'Music', 'player', 'playliked', {}, '')

    @player_group.command(name='clearliked', description='Clear liked tracks')
    async def player_clearliked(self, ctx):
        await run(ctx, 'Music', 'player', 'clearliked', {}, '')

    @player_group.command(name='npstyle', description='Set now-playing style')
    async def player_npstyle(self, ctx, text: str = ""):
        await run(ctx, 'Music', 'player', 'npstyle', {'text': text}, '')

    @player_group.command(name='musicconfig', description='View music configuration')
    async def player_musicconfig(self, ctx):
        await run(ctx, 'Music', 'player', 'musicconfig', {}, 'admin')

async def setup(bot):
    await bot.add_cog(MusicCog(bot))
