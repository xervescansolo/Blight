"""Staff commands."""
import discord
from discord.ext import commands
from core.actions import run

class StaffCog(commands.Cog, name='Staff'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='staff', description='Staff commands')
    async def staff_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Staff')

    @staff_group.command(name='setup', description='Set up staff applications')
    async def staff_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Staff', 'staff', 'setup', {'channel': channel}, 'admin')

    @staff_group.command(name='enable', description='Enable applications')
    async def staff_enable(self, ctx):
        await run(ctx, 'Staff', 'staff', 'enable', {}, 'admin')

    @staff_group.command(name='disable', description='Disable applications')
    async def staff_disable(self, ctx):
        await run(ctx, 'Staff', 'staff', 'disable', {}, 'admin')

    @staff_group.command(name='config', description='View application config')
    async def staff_config(self, ctx):
        await run(ctx, 'Staff', 'staff', 'config', {}, 'admin')

    @staff_group.command(name='reset', description='Reset applications')
    async def staff_reset(self, ctx):
        await run(ctx, 'Staff', 'staff', 'reset', {}, 'admin')

    @staff_group.command(name='panel', description='Send application panel')
    async def staff_panel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Staff', 'staff', 'panel', {'channel': channel}, 'admin')

    @staff_group.command(name='addquestion', description='Add an application question')
    async def staff_addquestion(self, ctx, text: str = ""):
        await run(ctx, 'Staff', 'staff', 'addquestion', {'text': text}, 'admin')

    @staff_group.command(name='removequestion', description='Remove a question')
    async def staff_removequestion(self, ctx, amount: int = 0):
        await run(ctx, 'Staff', 'staff', 'removequestion', {'amount': amount}, 'admin')

    @staff_group.command(name='questions', description='List application questions')
    async def staff_questions(self, ctx):
        await run(ctx, 'Staff', 'staff', 'questions', {}, 'admin')

    @staff_group.command(name='apply', description='Apply for staff')
    async def staff_apply(self, ctx):
        await run(ctx, 'Staff', 'staff', 'apply', {}, '')

    @staff_group.command(name='review', description='Review an application')
    async def staff_review(self, ctx, amount: int = 0):
        await run(ctx, 'Staff', 'staff', 'review', {'amount': amount}, '')

    @staff_group.command(name='accept', description='Accept an application')
    async def staff_accept(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Staff', 'staff', 'accept', {'amount': amount, 'text': text}, 'manage_guild')

    @staff_group.command(name='reject', description='Reject an application')
    async def staff_reject(self, ctx, amount: int = 0, text: str = ""):
        await run(ctx, 'Staff', 'staff', 'reject', {'amount': amount, 'text': text}, 'manage_guild')

    @staff_group.command(name='list', description='List applications')
    async def staff_list(self, ctx):
        await run(ctx, 'Staff', 'staff', 'list', {}, 'manage_guild')

    @staff_group.command(name='channel', description='Set application review channel')
    async def staff_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Staff', 'staff', 'channel', {'channel': channel}, 'admin')

    @staff_group.command(name='role', description='Set staff role on accept')
    async def staff_role(self, ctx, role: discord.Role = None):
        await run(ctx, 'Staff', 'staff', 'role', {'role': role}, 'admin')

    @staff_group.command(name='open', description='Open applications')
    async def staff_open(self, ctx):
        await run(ctx, 'Staff', 'staff', 'open', {}, 'admin')

    @staff_group.command(name='close', description='Close applications')
    async def staff_close(self, ctx):
        await run(ctx, 'Staff', 'staff', 'close', {}, 'admin')

async def setup(bot):
    await bot.add_cog(StaffCog(bot))
