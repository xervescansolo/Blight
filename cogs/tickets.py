"""Tickets commands."""
import discord
from discord.ext import commands
from core.actions import run

class TicketsCog(commands.Cog, name='Tickets'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='ticket', description='Tickets commands')
    async def ticket_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Tickets')

    @ticket_group.command(name='setup', description='Set up ticket system')
    async def ticket_setup(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'setup', {}, 'admin')

    @ticket_group.command(name='reset', description='Reset ticket system')
    async def ticket_reset(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'reset', {}, 'admin')

    @ticket_group.command(name='panelsend', description='Send ticket panel')
    async def ticket_panelsend(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Tickets', 'ticket', 'panelsend', {'channel': channel}, 'admin')

    @ticket_group.command(name='claim', description='Claim a ticket')
    async def ticket_claim(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'claim', {}, 'mod')

    @ticket_group.command(name='close', description='Close a ticket')
    async def ticket_close(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'ticket', 'close', {'text': text}, '')

    @ticket_group.command(name='rename', description='Rename a ticket')
    async def ticket_rename(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'ticket', 'rename', {'text': text}, 'mod')

    @ticket_group.command(name='transfer', description='Transfer ticket handler')
    async def ticket_transfer(self, ctx, user: discord.Member):
        await run(ctx, 'Tickets', 'ticket', 'transfer', {'user': user}, 'mod')

    @ticket_group.command(name='adduser', description='Add user to ticket')
    async def ticket_adduser(self, ctx, user: discord.Member):
        await run(ctx, 'Tickets', 'ticket', 'adduser', {'user': user}, '')

    @ticket_group.command(name='removeuser', description='Remove user from ticket')
    async def ticket_removeuser(self, ctx, user: discord.Member):
        await run(ctx, 'Tickets', 'ticket', 'removeuser', {'user': user}, '')

    @ticket_group.command(name='transcript', description='Get ticket transcript')
    async def ticket_transcript(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'transcript', {}, 'mod')

    @ticket_group.command(name='list', description='List open tickets')
    async def ticket_list(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'list', {}, 'mod')

    @ticket_group.command(name='config', description='View ticket config')
    async def ticket_config(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'config', {}, 'admin')

    @ticket_group.command(name='enable', description='Enable tickets')
    async def ticket_enable(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'enable', {}, 'admin')

    @ticket_group.command(name='disable', description='Disable tickets')
    async def ticket_disable(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'disable', {}, 'admin')

    @ticket_group.command(name='open', description='Open a ticket')
    async def ticket_open(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'ticket', 'open', {'text': text}, '')

    @ticket_group.command(name='priority', description='Set ticket priority')
    async def ticket_priority(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'ticket', 'priority', {'text': text}, 'mod')

    @ticket_group.command(name='note', description='Add a ticket note')
    async def ticket_note(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'ticket', 'note', {'text': text}, 'mod')

    @ticket_group.command(name='stats', description='Ticket statistics')
    async def ticket_stats(self, ctx):
        await run(ctx, 'Tickets', 'ticket', 'stats', {}, 'mod')

    @commands.hybrid_group(name='category', description='Tickets commands')
    async def category_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Tickets')

    @category_group.command(name='add', description='Add a ticket category')
    async def category_add(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'category', 'add', {'text': text}, 'admin')

    @category_group.command(name='remove', description='Remove ticket category')
    async def category_remove(self, ctx, text: str = ""):
        await run(ctx, 'Tickets', 'category', 'remove', {'text': text}, 'admin')

    @category_group.command(name='list', description='List ticket categories')
    async def category_list(self, ctx):
        await run(ctx, 'Tickets', 'category', 'list', {}, '')

    @commands.hybrid_group(name='supportrole', description='Tickets commands')
    async def supportrole_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Tickets')

    @supportrole_group.command(name='add', description='Add a support role')
    async def supportrole_add(self, ctx, role: discord.Role = None):
        await run(ctx, 'Tickets', 'supportrole', 'add', {'role': role}, 'admin')

    @supportrole_group.command(name='remove', description='Remove support role')
    async def supportrole_remove(self, ctx, role: discord.Role = None):
        await run(ctx, 'Tickets', 'supportrole', 'remove', {'role': role}, 'admin')

    @supportrole_group.command(name='list', description='List support roles')
    async def supportrole_list(self, ctx):
        await run(ctx, 'Tickets', 'supportrole', 'list', {}, 'admin')

async def setup(bot):
    await bot.add_cog(TicketsCog(bot))
