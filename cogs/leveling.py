"""Leveling commands."""
import discord
from discord.ext import commands
from core.actions import run

class LevelingCog(commands.Cog, name='Leveling'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='leveling', description='Leveling commands')
    async def leveling_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Leveling')

    @leveling_group.command(name='setup', description='Set up leveling')
    async def leveling_setup(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Leveling', 'leveling', 'setup', {'channel': channel}, 'admin')

    @leveling_group.command(name='enable', description='Enable leveling')
    async def leveling_enable(self, ctx):
        await run(ctx, 'Leveling', 'leveling', 'enable', {}, 'admin')

    @leveling_group.command(name='disable', description='Disable leveling')
    async def leveling_disable(self, ctx):
        await run(ctx, 'Leveling', 'leveling', 'disable', {}, 'admin')

    @leveling_group.command(name='config', description='View leveling configuration')
    async def leveling_config(self, ctx):
        await run(ctx, 'Leveling', 'leveling', 'config', {}, 'admin')

    @leveling_group.command(name='style', description='Set rank card style')
    async def leveling_style(self, ctx, text: str = ""):
        await run(ctx, 'Leveling', 'leveling', 'style', {'text': text}, 'admin')

    @leveling_group.command(name='reset', description='Reset a member level')
    async def leveling_reset(self, ctx, user: discord.Member = None):
        await run(ctx, 'Leveling', 'leveling', 'reset', {'user': user}, 'admin')

    @leveling_group.command(name='resetall', description='Reset all levels')
    async def leveling_resetall(self, ctx):
        await run(ctx, 'Leveling', 'leveling', 'resetall', {}, 'admin')

    @leveling_group.command(name='channel', description='Set level-up channel')
    async def leveling_channel(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Leveling', 'leveling', 'channel', {'channel': channel}, 'admin')

    @leveling_group.command(name='message', description='Set level-up message')
    async def leveling_message(self, ctx, text: str = ""):
        await run(ctx, 'Leveling', 'leveling', 'message', {'text': text}, 'admin')

    @leveling_group.command(name='multiplier', description='Set XP multiplier')
    async def leveling_multiplier(self, ctx, value: float = 1.0):
        await run(ctx, 'Leveling', 'leveling', 'multiplier', {'value': value}, 'admin')

    @leveling_group.command(name='cooldown', description='Set XP cooldown seconds')
    async def leveling_cooldown(self, ctx, amount: int = 0):
        await run(ctx, 'Leveling', 'leveling', 'cooldown', {'amount': amount}, 'admin')

    @leveling_group.command(name='ignored', description='Ignore XP in a channel')
    async def leveling_ignored(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Leveling', 'leveling', 'ignored', {'channel': channel}, 'admin')

    @leveling_group.command(name='unignore', description='Stop ignoring a channel')
    async def leveling_unignore(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Leveling', 'leveling', 'unignore', {'channel': channel}, 'admin')

    @leveling_group.command(name='reward', description='Set level role reward')
    async def leveling_reward(self, ctx, amount: int = 0, role: discord.Role = None):
        await run(ctx, 'Leveling', 'leveling', 'reward', {'amount': amount, 'role': role}, 'admin')

    @leveling_group.command(name='rewards', description='List level rewards')
    async def leveling_rewards(self, ctx):
        await run(ctx, 'Leveling', 'leveling', 'rewards', {}, 'admin')

    @leveling_group.command(name='removereward', description='Remove level reward')
    async def leveling_removereward(self, ctx, amount: int = 0):
        await run(ctx, 'Leveling', 'leveling', 'removereward', {'amount': amount}, 'admin')

    @leveling_group.command(name='givexp', description='Give XP to a member')
    async def leveling_givexp(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Leveling', 'leveling', 'givexp', {'user': user, 'amount': amount}, 'admin')

    @leveling_group.command(name='takexp', description='Take XP from a member')
    async def leveling_takexp(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Leveling', 'leveling', 'takexp', {'user': user, 'amount': amount}, 'admin')

    @leveling_group.command(name='setlevel', description='Set a member level')
    async def leveling_setlevel(self, ctx, user: discord.Member, amount: int = 0):
        await run(ctx, 'Leveling', 'leveling', 'setlevel', {'user': user, 'amount': amount}, 'admin')

    @commands.hybrid_group(name='levels', description='Leveling commands')
    async def levels_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Leveling')

    @levels_group.command(name='rank', description='View rank card')
    async def levels_rank(self, ctx, user: discord.Member = None):
        await run(ctx, 'Leveling', 'levels', 'rank', {'user': user}, '')

    @levels_group.command(name='leaderboard', description='View XP leaderboard')
    async def levels_leaderboard(self, ctx, text: str = ""):
        await run(ctx, 'Leveling', 'levels', 'leaderboard', {'text': text}, '')

    @levels_group.command(name='lvl', description='View level info')
    async def levels_lvl(self, ctx, user: discord.Member = None):
        await run(ctx, 'Leveling', 'levels', 'lvl', {'user': user}, '')

async def setup(bot):
    await bot.add_cog(LevelingCog(bot))
