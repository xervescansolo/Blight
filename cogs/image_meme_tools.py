"""Image & Meme Tools commands."""
import discord
from discord.ext import commands
from core.actions import run

class ImageMemeToolsCog(commands.Cog, name='Image & Meme Tools'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='image', description='Image & Meme Tools commands')
    async def image_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Image & Meme Tools')

    @image_group.command(name='blur', description='Image effect: blur')
    async def image_blur(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'blur', {'user': user, 'text': text}, '')

    @image_group.command(name='pixelate', description='Image effect: pixelate')
    async def image_pixelate(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'pixelate', {'user': user, 'text': text}, '')

    @image_group.command(name='invert', description='Image effect: invert')
    async def image_invert(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'invert', {'user': user, 'text': text}, '')

    @image_group.command(name='grayscale', description='Image effect: grayscale')
    async def image_grayscale(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'grayscale', {'user': user, 'text': text}, '')

    @image_group.command(name='sepia', description='Image effect: sepia')
    async def image_sepia(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'sepia', {'user': user, 'text': text}, '')

    @image_group.command(name='sharpen', description='Image effect: sharpen')
    async def image_sharpen(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'sharpen', {'user': user, 'text': text}, '')

    @image_group.command(name='edges', description='Image effect: edges')
    async def image_edges(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'edges', {'user': user, 'text': text}, '')

    @image_group.command(name='emboss', description='Image effect: emboss')
    async def image_emboss(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'emboss', {'user': user, 'text': text}, '')

    @image_group.command(name='posterize', description='Image effect: posterize')
    async def image_posterize(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'posterize', {'user': user, 'text': text}, '')

    @image_group.command(name='solarize', description='Image effect: solarize')
    async def image_solarize(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'solarize', {'user': user, 'text': text}, '')

    @image_group.command(name='flip', description='Image effect: flip')
    async def image_flip(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'flip', {'user': user, 'text': text}, '')

    @image_group.command(name='mirror', description='Image effect: mirror')
    async def image_mirror(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'mirror', {'user': user, 'text': text}, '')

    @image_group.command(name='rotate', description='Image effect: rotate')
    async def image_rotate(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'rotate', {'user': user, 'text': text}, '')

    @image_group.command(name='circle', description='Image effect: circle')
    async def image_circle(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'circle', {'user': user, 'text': text}, '')

    @image_group.command(name='rounded', description='Image effect: rounded')
    async def image_rounded(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'rounded', {'user': user, 'text': text}, '')

    @image_group.command(name='border', description='Image effect: border')
    async def image_border(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'border', {'user': user, 'text': text}, '')

    @image_group.command(name='caption', description='Image effect: caption')
    async def image_caption(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'caption', {'user': user, 'text': text}, '')

    @image_group.command(name='meme', description='Image effect: meme')
    async def image_meme(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'meme', {'user': user, 'text': text}, '')

    @image_group.command(name='wanted', description='Image effect: wanted')
    async def image_wanted(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'wanted', {'user': user, 'text': text}, '')

    @image_group.command(name='jail', description='Image effect: jail')
    async def image_jail(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'jail', {'user': user, 'text': text}, '')

    @image_group.command(name='triggered', description='Image effect: triggered')
    async def image_triggered(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'triggered', {'user': user, 'text': text}, '')

    @image_group.command(name='deepfry', description='Image effect: deepfry')
    async def image_deepfry(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'deepfry', {'user': user, 'text': text}, '')

    @image_group.command(name='glitch', description='Image effect: glitch')
    async def image_glitch(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'glitch', {'user': user, 'text': text}, '')

    @image_group.command(name='rainbow', description='Image effect: rainbow')
    async def image_rainbow(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'image', 'rainbow', {'user': user, 'text': text}, '')

    @commands.hybrid_group(name='meme', description='Image & Meme Tools commands')
    async def meme_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Image & Meme Tools')

    @meme_group.command(name='sketch', description='Image effect: sketch')
    async def meme_sketch(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'meme', 'sketch', {'user': user, 'text': text}, '')

    @meme_group.command(name='emoji', description='Image effect: emoji')
    async def meme_emoji(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'meme', 'emoji', {'user': user, 'text': text}, '')

    @meme_group.command(name='stealemoji', description='Image effect: stealemoji')
    async def meme_stealemoji(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'meme', 'stealemoji', {'user': user, 'text': text}, '')

    @meme_group.command(name='emojify', description='Image effect: emojify')
    async def meme_emojify(self, ctx, user: discord.Member = None, text: str = ""):
        await run(ctx, 'Image & Meme Tools', 'meme', 'emojify', {'user': user, 'text': text}, '')

async def setup(bot):
    await bot.add_cog(ImageMemeToolsCog(bot))
