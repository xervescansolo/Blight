"""Short prefix aliases (,play, ,kick, ,rank ...) for grouped commands."""
import re
import discord
from discord.ext import commands
from core.actions import run

# alias -> (category, group, name, perm, arg style)
ALIASES = {
    "ping": ("Utility", "info", "ping", "", "none"),
    "play": ("Music", "music", "play", "", "text"),
    "skip": ("Music", "music", "skip", "", "none"),
    "pause": ("Music", "music", "pause", "", "none"),
    "resume": ("Music", "music", "resume", "", "none"),
    "stop": ("Music", "music", "stop", "", "none"),
    "queue": ("Music", "music", "queue", "", "amount"),
    "np": ("Music", "music", "nowplaying", "", "none"),
    "nowplaying": ("Music", "music", "nowplaying", "", "none"),
    "247": ("Music", "player", "stay247", "admin", "none"),
    "kick": ("Moderation", "mod", "kick", "kick", "user_text"),
    "ban": ("Moderation", "mod", "ban", "ban", "user_text"),
    "mute": ("Moderation", "mod", "mute", "timeout", "user_text"),
    "unmute": ("Moderation", "mod", "unmute", "timeout", "user"),
    "warn": ("Moderation", "mod", "warn", "mod", "user_text"),
    "purge": ("Moderation", "mod", "purge", "manage_messages", "amount"),
    "snipe": ("Moderation", "mod", "snipe", "mod", "none"),
    "rank": ("Leveling", "levels", "rank", "", "opt_user"),
    "lvl": ("Leveling", "levels", "lvl", "", "opt_user"),
    "avatar": ("Utility", "info", "avatar", "", "opt_user"),
    "userinfo": ("Utility", "info", "userinfo", "", "opt_user"),
    "serverinfo": ("Utility", "info", "serverinfo", "", "none"),
    "afk": ("Misc", "misc", "afk", "", "text"),
    "8ball": ("Misc", "misc", "eightball", "", "text"),
    "hug": ("Roleplay", "roleplay", "hug", "", "opt_user"),
    "kiss": ("Roleplay", "roleplay", "kiss", "", "opt_user"),
    "pat": ("Roleplay", "roleplay", "pat", "", "opt_user"),
    "slap": ("Roleplay", "roleplay", "slap", "", "opt_user"),
    "invites": ("Tracking", "tracking", "invites", "", "opt_user"),
    "membercount": ("Utility", "info", "membercount", "", "none"),
    "roleinfo": ("Utility", "info", "roleinfo", "", "none"),
    "channelinfo": ("Utility", "info", "channelinfo", "", "none"),
    "invite": ("Utility", "info", "invite", "", "none"),
    "roles": ("Moderation", "list", "roles", "", "none"),
    "bans": ("Moderation", "list", "bans", "mod", "none"),
    "boosters": ("Moderation", "list", "boosters", "", "none"),
    "bots": ("Moderation", "list", "bots", "", "none"),
    "emojis": ("Moderation", "list", "emojis", "", "none"),
    "weather": ("Misc", "misc", "weather", "", "text"),
    "messages": ("Tracking", "tracking", "messages", "", "opt_user"),
}

class AliasesCog(commands.Cog, name="Aliases"):
    def __init__(self, bot):
        self.bot = bot
        for alias, (cat, group, name, perm, style) in ALIASES.items():
            self._register(alias, cat, group, name, perm, style)

    def _register(self, alias, cat, group, name, perm, style):
        async def callback(ctx, *, text=""):
            args = {}
            if style == "text":
                args["text"] = text
            elif style == "amount":
                args["amount"] = int(text) if text.strip().isdigit() else None
            elif style in ("user", "opt_user", "user_text"):
                member = None
                rest = text
                if ctx.message.mentions:
                    member = ctx.message.mentions[0]
                    rest = re.sub(r"<@!?\d+>", "", text).strip()
                elif text.strip():
                    first = text.strip().split()[0]
                    if first.isdigit() and ctx.guild:
                        member = ctx.guild.get_member(int(first))
                        rest = text.strip()[len(first):].strip()
                if style == "user" and member is None:
                    await ctx.send("Mention a user first.")
                    return
                args["user"] = member
                if style == "user_text":
                    args["text"] = rest
            await run(ctx, cat, group, name, args, perm)
        cmd = commands.Command(callback, name=alias, help=cat + " command")
        self.bot.add_command(cmd)

async def setup(bot):
    await bot.add_cog(AliasesCog(bot))
