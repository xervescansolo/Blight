import asyncio, re
import discord
from discord.ext import commands
import config
from core.db import DB
from core.emoji_sync import sync_emojis
from handler import load_all

async def get_prefix(bot, message):
    prefixes = [config.PREFIX]
    if bot.db.user(message.author.id, "guard.noprefix"):
        prefixes.append("")
    if message.guild:
        custom = bot.db.cfg(message.guild.id, "prefix")
        if custom and custom != config.PREFIX:
            prefixes.insert(0, custom)
    return commands.when_mentioned_or(*prefixes)(bot, message)

def parse_mention(content, bot_id):
    """Rest after a leading @bot mention, '' for bare mention, None otherwise."""
    if not content or not bot_id:
        return None
    match = re.match(r"^<@!?" + str(bot_id) + r">\s*(.*)$", content, re.DOTALL)
    if not match:
        return None
    return match.group(1).strip()

def guild_prefix(bot, guild):
    if guild is not None:
        custom = bot.db.cfg(guild.id, "prefix")
        if custom:
            return custom
    return config.PREFIX


class Blight(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.presences = True
        intents.voice_states = True
        super().__init__(command_prefix=get_prefix, intents=intents, help_command=None,
                         activity=discord.Activity(type=discord.ActivityType.watching, name="the void · ,help"))
        self.db = DB()

    async def setup_hook(self):
        loaded = await load_all(self)
        print("[blight] loaded", len(loaded), "extensions")
        if config.SYNC_ON_START:
            synced = await self.tree.sync()
            print("[blight] synced", len(synced), "top-level slash commands")

    async def on_ready(self):
        print("[blight] online as", self.user, "·", len(self.guilds), "servers")
        await sync_emojis(self)
        # restore 24/7 music channels
        for guild in self.guilds:
            if self.db.cfg(guild.id, "music.247"):
                channel = guild.get_channel(self.db.cfg(guild.id, "music.channel") or 0)
                if channel and not guild.voice_client:
                    try:
                        from core.handlers_music import _ensure_node
                        wavelink, err = await _ensure_node(self)
                        if wavelink and not err:
                            player = await channel.connect(cls=wavelink.Player)
                            player.autoplay = wavelink.AutoPlayMode.disabled
                    except Exception as exc:
                        print("[music] 24/7 restore failed:", exc)


    async def on_message(self, message):
        # Mention-as-prefix: "@Blight help" runs help (when_mentioned_or in
        # get_prefix dispatches it through normal checks); a bare mention
        # or "@Blight prefix" replies with prefix info instead.
        if message.author.bot or message.webhook_id:
            return
        rest = parse_mention(message.content, self.user.id if self.user else None)
        if rest is not None and message.reference is not None:
            return  # reply pings never dispatch
        if rest is not None and rest.lower() in ("", "prefix"):
            prefix = guild_prefix(self, message.guild)
            from core.utils import Card
            fields = [
                ("My prefix is", "`" + prefix + "`"),
                ("Examples", "`" + prefix + "help` or mention me: <@" +
                 str(self.user.id) + "> help"),
            ]
            links = []
            if config.CLIENT_ID:
                links.append("[Invite](" + config.guild_invite_url() + ")")
            if config.SUPPORT_URL:
                links.append("[Support](" + config.SUPPORT_URL + ")")
            if config.WEBSITE_URL:
                links.append("[Website](" + config.WEBSITE_URL + ")")
            if links:
                fields.append(("Links", " · ".join(links)))
            card = Card("🌑 " + config.BOT_NAME,
                        "Mention me with a command, or use my prefix.",
                        fields, footer=config.BOT_NAME)
            try:
                await message.reply(view=card, mention_author=False)
            except Exception:
                await message.channel.send(view=card)
            return
        await self.process_commands(message)

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send("Missing argument: " + error.param.name + ". Check ,help " + (ctx.command.qualified_name if ctx.command else ""))
            return
        if isinstance(error, commands.BadArgument):
            await ctx.send("Invalid argument. Check ,help " + (ctx.command.qualified_name if ctx.command else ""))
            return
        print("[error]", type(error).__name__, error)

    async def on_app_command_error(self, interaction, error):
        print("[slash error]", type(error).__name__, error)
        try:
            if not interaction.response.is_done():
                await interaction.response.send_message("Something went wrong: " + str(error)[:300], ephemeral=True)
        except Exception:
            pass

    async def on_wavelink_track_end(self, payload):
        from core.handlers_music import _play_next
        player = payload.player
        if player and player.guild:
            await _play_next(self, player.guild)

def main():
    if not config.TOKEN:
        print("Set DISCORD_TOKEN in .env first (copy .env.example to .env).")
        return
    bot = Blight()
    bot.run(config.TOKEN)

if __name__ == "__main__":
    main()
