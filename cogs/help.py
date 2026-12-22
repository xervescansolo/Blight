"""Help command."""
from discord.ext import commands
from core.help_ui import send_help

class HelpCog(commands.Cog, name="Help"):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="help", description="Show the Blight help menu")
    async def help_cmd(self, ctx, query: str = ""):
        await send_help(ctx, query.strip() or None)

async def setup(bot):
    await bot.add_cog(HelpCog(bot))
