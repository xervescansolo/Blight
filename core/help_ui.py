import discord
from discord import ui
import config
from core.catalog import CATEGORIES
from core.utils import swap, customise_view, select_emoji, ACCENT

# Category page descriptions (select menu uses the shorter catalog text).
PAGE_DESC = {
    "Security": "Protect your server from nukers, malicious bots and mass pings",
    "Moderation": "Moderation tools for managing your server",
    "Leveling": "XP-based leveling with rank cards and leaderboards",
    "Music": "Full-featured music player — Spotify, YouTube, SoundCloud and more",
    "Giveaways": "Create and manage Discord giveaways",
    "Tickets": "Full-featured support ticket system with categories, panels and ticket management",
    "Utility": "Server, member, and bot information plus general tools",
    "Tracking": "Track invites, messages and voice time across your server",
    "LiveLeaderboard": "Live updating chat leaderboards for daily, weekly, and monthly",
    "Misc": "AI, search, media, and personal productivity commands",
    "Image & Meme Tools": "Create memes, apply image effects and work with emoji images",
}

GROUP_TITLE = {
    "mod": "Moderation", "modtools": "Mod Tools", "extraowner": "Extraowner",
    "supportrole": "Support Role", "liveleaderboard": "LiveLeaderboard",
    "info": "Server & Member Info", "tools": "General Tools",
    "ai": "AI Tools", "misc": "Personal & Productivity", "fun": "Fun",
    "player": "Player", "levels": "Leaderboard", "image": "Image Tools",
    "meme": "Meme Tools", "autorespond": "Autorespond", "autoreact": "Autoreact",
    "sticky": "Sticky Messages", "antiraid": "Antiraid", "honeypot": "Honeypot",
    "lockdown": "Lockdown", "antispam": "Antispam", "antilink": "Antilink",
    "badwords": "Bad Words", "anticaps": "Anticaps", "antimention": "Antimention",
    "voicemaster": "Voicemaster", "selfrole": "Selfrole", "autopost": "Autopost",
}

GROUP_ICON = {
    "ai": "🤖", "animal": "🐾", "anticaps": "🔤", "antilink": "🔗",
    "antimention": "📢", "antinuke": "🛡️", "antiraid": "⚔️", "antispam": "🚫",
    "automation": "⚙️", "automod": "🤖", "autopost": "📢", "autoreact": "✨",
    "autorespond": "💬", "autorole": "🎭", "badwords": "🚫", "birthday": "🎂",
    "boost": "💎", "bump": "⏰", "category": "📁", "channel": "📝",
    "confession": "🤫", "counter": "🔢", "economy": "🪙", "extraowner": "👑",
    "extras": "🧰", "family": "❤️", "farewell": "👋", "feedback": "📨",
    "fun": "🎲", "giveaway": "🎁", "greet": "👋", "guard": "🛡️",
    "highlight": "🔔", "honeypot": "🍯", "identity": "🎨", "image": "🖼️",
    "info": "ℹ️", "information": "ℹ️", "jail": "🔒", "leaderboard": "🏆",
    "leveling": "📈", "levels": "🏆", "list": "📊", "liveleaderboard": "🏆",
    "lockdown": "🔒", "logging": "📝", "meme": "🎭", "misc": "✨",
    "mod": "⚔️", "modtools": "🛠️", "music": "🎵", "player": "🎧",
    "role": "🎭", "roleplay": "💬", "selfrole": "🎭", "social": "💬",
    "socialfeed": "📡", "staff": "👥", "sticky": "📌", "suggestions": "💡",
    "supportrole": "🎫", "thread": "🧵", "ticket": "🎫", "timezone": "🌐",
    "tools": "🧰", "tracking": "📊", "vanity": "💎", "verify": "✅",
    "voicemaster": "🔊", "whitelist": "✅",
}

# Groups whose chips are shown as the bare command name, like the reference
# (kick, play, hug, serverinfo); every other group shows "group command"
# (antinuke enable, ticket setup, leveling rank).
BARE_CHIP_GROUPS = {"mod", "music", "player", "info", "tools", "misc", "fun",
                    "ai", "tracking", "information", "roleplay", "image", "meme", "levels"}


def _category(name):
    for cat in CATEGORIES:
        if cat[0].lower() == (name or "").lower():
            return cat
    return None


def _find_command(query):
    query = query.lower().strip().lstrip(",/")
    for cat_name, icon, desc, groups in CATEGORIES:
        for group, names in groups:
            for leaf in names:
                full = (group + " " + leaf).strip()
                if query in (leaf, full):
                    return cat_name, group, leaf
    return None


def _chip(group, leaf):
    if group in BARE_CHIP_GROUPS or not group:
        return leaf
    return group + " " + leaf


def _select(placeholder, current=None):
    options = []
    for name, icon, desc, _groups in CATEGORIES[:25]:
        options.append(discord.SelectOption(
            label=name[:100], value=name, description=desc[:100],
            emoji=select_emoji(icon), default=(name == current)))
    return ui.Select(placeholder=placeholder, options=options)


class HelpView(ui.LayoutView):
    """Reference layout: one white container, website line on top, category
    select inside the container, More details expandable row on the home
    page, grouped command chips on category pages, footer last."""

    def __init__(self, bot, author_id, category=None, expanded=False):
        super().__init__(timeout=300)
        self.bot = bot
        self.author_id = author_id
        self.category = category
        self.expanded = expanded
        self.message = None
        self._build()

    def _build(self):
        self.clear_items()
        container = ui.Container(accent_colour=ACCENT)
        if config.WEBSITE_URL:
            top = "You can visit our [website](" + config.WEBSITE_URL + ") to know more about Blight by nyxora_xd."
        else:
            top = "You can visit our website to know more about Blight by nyxora_xd."
        container.add_item(ui.TextDisplay(swap(top)))
        cat = _category(self.category) if self.category else None
        if cat:
            cat_name, icon, desc, groups = cat
            container.add_item(ui.Separator())
            container.add_item(ui.TextDisplay(swap(
                icon + " **" + cat_name + "**\n" + PAGE_DESC.get(cat_name, desc))))
            for group, names in groups:
                chips = " ".join("`" + _chip(group, n) + "`" for n in names)
                title = GROUP_TITLE.get(group, group.title() if group else cat_name)
                container.add_item(ui.TextDisplay(swap(GROUP_ICON.get(group, "✨") + " **" + title + "**\n" + chips)))
            select = _select("Select a category...", current=cat_name)
            select.callback = self._on_select
            container.add_item(ui.ActionRow(select))
        else:
            select = _select("Choose a category")
            select.callback = self._on_select
            container.add_item(ui.ActionRow(select))
            expand_btn = ui.Button(label="›", style=discord.ButtonStyle.secondary)
            expand_btn.callback = self._on_more
            container.add_item(ui.Section(
                ui.TextDisplay(swap("**More details**\n-# Expand to reveal additional content")),
                accessory=expand_btn))
            if self.expanded:
                total = sum(len(names) for _c, _i, _d, groups in CATEGORIES
                            for _g, names in groups)
                lines = ["**" + str(total) + " commands** · " + str(len(CATEGORIES)) +
                         " categories · prefix `,` · slash commands work too"]
                for cat_name, icon, desc, groups in CATEGORIES:
                    count = sum(len(names) for _g, names in groups)
                    lines.append(icon + " **" + cat_name + "** — " + str(count) + " commands")
                lines.append("Use `,help` (command) for details about a specific command.")
                container.add_item(ui.TextDisplay(swap("\n".join(lines))))
        container.add_item(ui.TextDisplay(swap(
            "-# Use `,help` (command) for details about a specific command. · Blight - nyxora_xd")))
        self.add_item(container)
        customise_view(self)

    async def interaction_check(self, interaction):
        if interaction.user.id != self.author_id:
            await interaction.response.send_message(
                "This help menu belongs to someone else. Run ,help yourself.",
                ephemeral=True)
            return False
        return True

    async def _on_select(self, interaction):
        self.category = interaction.data["values"][0]
        self.expanded = False
        self._build()
        await interaction.response.edit_message(view=self)

    async def _on_more(self, interaction):
        self.expanded = not self.expanded
        self._build()
        await interaction.response.edit_message(view=self)

    async def on_timeout(self):
        # Prefix help cannot be ephemeral, so remove it when it expires.
        if self.message is not None:
            try:
                await self.message.delete()
            except Exception:
                pass


async def send_help(ctx, query=None):
    if query:
        found = _find_command(query)
        cat = _category(query)
        if found and not cat:
            from core.utils import send_card
            cat_name, group, leaf = found
            full = (group + " " + leaf).strip()
            await send_card(ctx, "🌑 ," + _chip(group, leaf), "",
                            [("Category", cat_name),
                             ("Usage", "`," + _chip(group, leaf) + "` or `/" + full + "`")])
            return
        view = HelpView(ctx.bot, ctx.author.id, category=cat[0] if cat else None)
    else:
        view = HelpView(ctx.bot, ctx.author.id)
    if getattr(ctx, "interaction", None) is not None and not ctx.interaction.response.is_done():
        await ctx.interaction.response.send_message(view=view, ephemeral=True)
    elif getattr(ctx, "interaction", None) is not None:
        await ctx.interaction.followup.send(view=view, ephemeral=True)
    else:
        view.message = await ctx.send(view=view)
