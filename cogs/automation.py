"""Automation commands."""
import discord
from discord.ext import commands
from core.actions import run

class AutomationCog(commands.Cog, name='Automation'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='autorespond', description='Automation commands')
    async def autorespond_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automation')

    @autorespond_group.command(name='add', description='Add trigger and response')
    async def autorespond_add(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Automation', 'autorespond', 'add', {'text': text, 'text2': text2}, 'admin')

    @autorespond_group.command(name='remove', description='Remove a trigger')
    async def autorespond_remove(self, ctx, text: str = ""):
        await run(ctx, 'Automation', 'autorespond', 'remove', {'text': text}, 'admin')

    @autorespond_group.command(name='list', description='List autoresponders')
    async def autorespond_list(self, ctx):
        await run(ctx, 'Automation', 'autorespond', 'list', {}, 'admin')

    @autorespond_group.command(name='clear', description='Clear autoresponders')
    async def autorespond_clear(self, ctx):
        await run(ctx, 'Automation', 'autorespond', 'clear', {}, 'admin')

    @autorespond_group.command(name='enable', description='Enable autorespond')
    async def autorespond_enable(self, ctx):
        await run(ctx, 'Automation', 'autorespond', 'enable', {}, 'admin')

    @autorespond_group.command(name='disable', description='Disable autorespond')
    async def autorespond_disable(self, ctx):
        await run(ctx, 'Automation', 'autorespond', 'disable', {}, 'admin')

    @autorespond_group.command(name='config', description='View autorespond config')
    async def autorespond_config(self, ctx):
        await run(ctx, 'Automation', 'autorespond', 'config', {}, 'admin')

    @commands.hybrid_group(name='autoreact', description='Automation commands')
    async def autoreact_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automation')

    @autoreact_group.command(name='add', description='Add trigger and emoji')
    async def autoreact_add(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Automation', 'autoreact', 'add', {'text': text, 'text2': text2}, 'admin')

    @autoreact_group.command(name='remove', description='Remove a trigger')
    async def autoreact_remove(self, ctx, text: str = ""):
        await run(ctx, 'Automation', 'autoreact', 'remove', {'text': text}, 'admin')

    @autoreact_group.command(name='list', description='List autoreactions')
    async def autoreact_list(self, ctx):
        await run(ctx, 'Automation', 'autoreact', 'list', {}, 'admin')

    @autoreact_group.command(name='clear', description='Clear autoreactions')
    async def autoreact_clear(self, ctx):
        await run(ctx, 'Automation', 'autoreact', 'clear', {}, 'admin')

    @autoreact_group.command(name='enable', description='Enable autoreact')
    async def autoreact_enable(self, ctx):
        await run(ctx, 'Automation', 'autoreact', 'enable', {}, 'admin')

    @autoreact_group.command(name='disable', description='Disable autoreact')
    async def autoreact_disable(self, ctx):
        await run(ctx, 'Automation', 'autoreact', 'disable', {}, 'admin')

    @commands.hybrid_group(name='sticky', description='Automation commands')
    async def sticky_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automation')

    @sticky_group.command(name='set', description='Set sticky message here')
    async def sticky_set(self, ctx, text: str = ""):
        await run(ctx, 'Automation', 'sticky', 'set', {'text': text}, 'admin')

    @sticky_group.command(name='remove', description='Remove sticky message')
    async def sticky_remove(self, ctx):
        await run(ctx, 'Automation', 'sticky', 'remove', {}, 'admin')

    @sticky_group.command(name='list', description='List sticky channels')
    async def sticky_list(self, ctx):
        await run(ctx, 'Automation', 'sticky', 'list', {}, 'admin')

    @sticky_group.command(name='config', description='View sticky config')
    async def sticky_config(self, ctx):
        await run(ctx, 'Automation', 'sticky', 'config', {}, 'admin')

    @commands.hybrid_group(name='automation', description='Automation commands')
    async def automation_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Automation')

    @automation_group.command(name='setup', description='Set up automation')
    async def automation_setup(self, ctx):
        await run(ctx, 'Automation', 'automation', 'setup', {}, 'admin')

    @automation_group.command(name='config', description='View automation config')
    async def automation_config(self, ctx):
        await run(ctx, 'Automation', 'automation', 'config', {}, 'admin')

    @automation_group.command(name='enable', description='Enable automation')
    async def automation_enable(self, ctx):
        await run(ctx, 'Automation', 'automation', 'enable', {}, 'admin')

    @automation_group.command(name='disable', description='Disable automation')
    async def automation_disable(self, ctx):
        await run(ctx, 'Automation', 'automation', 'disable', {}, 'admin')

async def setup(bot):
    await bot.add_cog(AutomationCog(bot))
