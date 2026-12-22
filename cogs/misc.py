"""Misc commands."""
import discord
from discord.ext import commands
from core.actions import run

class MiscCog(commands.Cog, name='Misc'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='ai', description='Misc commands')
    async def ai_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Misc')

    @ai_group.command(name='ask', description='Ask the AI assistant')
    async def ai_ask(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'ask', {'text': text}, '')

    @ai_group.command(name='ai', description='Chat with AI')
    async def ai_ai(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'ai', {'text': text}, '')

    @ai_group.command(name='reason', description='Reason through a problem')
    async def ai_reason(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'reason', {'text': text}, '')

    @ai_group.command(name='tts', description='Text to speech info')
    async def ai_tts(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'tts', {'text': text}, '')

    @ai_group.command(name='ocr', description='Read text from image URL')
    async def ai_ocr(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'ocr', {'text': text}, '')

    @ai_group.command(name='recap', description='Recap recent messages')
    async def ai_recap(self, ctx, amount: int = None):
        await run(ctx, 'Misc', 'ai', 'recap', {'amount': amount}, '')

    @ai_group.command(name='image', description='Generate an AI image')
    async def ai_image(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'image', {'text': text}, '')

    @ai_group.command(name='summarize', description='Summarize text')
    async def ai_summarize(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'summarize', {'text': text}, '')

    @ai_group.command(name='translate', description='Translate text (lang text)')
    async def ai_translate(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Misc', 'ai', 'translate', {'text': text, 'text2': text2}, '')

    @ai_group.command(name='grammar', description='Fix grammar')
    async def ai_grammar(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'ai', 'grammar', {'text': text}, '')

    @commands.hybrid_group(name='misc', description='Misc commands')
    async def misc_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Misc')

    @misc_group.command(name='afk', description='Set AFK status')
    async def misc_afk(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'afk', {'text': text}, '')

    @misc_group.command(name='todo', description='Manage your todo list')
    async def misc_todo(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Misc', 'misc', 'todo', {'text': text, 'text2': text2}, '')

    @misc_group.command(name='timezone', description='Set or view timezone')
    async def misc_timezone(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'timezone', {'text': text}, '')

    @misc_group.command(name='timer', description='Start a timer')
    async def misc_timer(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Misc', 'misc', 'timer', {'text': text, 'text2': text2}, '')

    @misc_group.command(name='remind', description='Set a reminder')
    async def misc_remind(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Misc', 'misc', 'remind', {'text': text, 'text2': text2}, '')

    @misc_group.command(name='reminders', description='List your reminders')
    async def misc_reminders(self, ctx):
        await run(ctx, 'Misc', 'misc', 'reminders', {}, '')

    @misc_group.command(name='poll', description='Create a poll')
    async def misc_poll(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'poll', {'text': text}, '')

    @misc_group.command(name='github', description='GitHub user or repo lookup')
    async def misc_github(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'github', {'text': text}, '')

    @misc_group.command(name='imdb', description='Movie lookup')
    async def misc_imdb(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'imdb', {'text': text}, '')

    @misc_group.command(name='screenshot', description='Website screenshot link')
    async def misc_screenshot(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'screenshot', {'text': text}, '')

    @misc_group.command(name='youtube', description='YouTube search')
    async def misc_youtube(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'youtube', {'text': text}, '')

    @misc_group.command(name='pinterest', description='Pinterest search')
    async def misc_pinterest(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'pinterest', {'text': text}, '')

    @misc_group.command(name='define', description='Dictionary definition')
    async def misc_define(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'define', {'text': text}, '')

    @misc_group.command(name='sherlock', description='Username presence check')
    async def misc_sherlock(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'sherlock', {'text': text}, '')

    @misc_group.command(name='search', description='Web search')
    async def misc_search(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'search', {'text': text}, '')

    @misc_group.command(name='wallpaper', description='Wallpaper search')
    async def misc_wallpaper(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'wallpaper', {'text': text}, '')

    @misc_group.command(name='lens', description='Reverse image search link')
    async def misc_lens(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'lens', {'text': text}, '')

    @misc_group.command(name='images', description='Image search')
    async def misc_images(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'images', {'text': text}, '')

    @misc_group.command(name='news', description='Latest news headlines')
    async def misc_news(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'news', {'text': text}, '')

    @misc_group.command(name='weather', description='Weather lookup')
    async def misc_weather(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'weather', {'text': text}, '')

    @misc_group.command(name='fix', description='Fix a media link')
    async def misc_fix(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'fix', {'text': text}, '')

    @misc_group.command(name='coinflip', description='Flip a coin')
    async def misc_coinflip(self, ctx):
        await run(ctx, 'Misc', 'misc', 'coinflip', {}, '')

    @misc_group.command(name='dice', description='Roll dice e.g. 2d6')
    async def misc_dice(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'dice', {'text': text}, '')

    @misc_group.command(name='eightball', description='Magic 8-ball')
    async def misc_eightball(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'misc', 'eightball', {'text': text}, '')

    @commands.hybrid_group(name='fun', description='Misc commands')
    async def fun_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Misc')

    @fun_group.command(name='choose', description='Choose between options')
    async def fun_choose(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'fun', 'choose', {'text': text}, '')

    @fun_group.command(name='password', description='Generate a password')
    async def fun_password(self, ctx, amount: int = None):
        await run(ctx, 'Misc', 'fun', 'password', {'amount': amount}, '')

    @fun_group.command(name='uuid', description='Generate a UUID')
    async def fun_uuid(self, ctx):
        await run(ctx, 'Misc', 'fun', 'uuid', {}, '')

    @fun_group.command(name='color', description='Color information')
    async def fun_color(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'fun', 'color', {'text': text}, '')

    @fun_group.command(name='qr', description='Generate a QR code link')
    async def fun_qr(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'fun', 'qr', {'text': text}, '')

    @fun_group.command(name='shorten', description='Shorten a URL')
    async def fun_shorten(self, ctx, text: str = ""):
        await run(ctx, 'Misc', 'fun', 'shorten', {'text': text}, '')

async def setup(bot):
    await bot.add_cog(MiscCog(bot))
