import asyncio, io, random, time
from datetime import datetime, timezone
import discord
from discord import ui
from core.actions import category_handler, generic_config, list_cfg, set_list_cfg, _gid, _member
from core.utils import send_card, send_text, swap, humanize, clean_template, customise_view, Card, reaction_emoji

def _on(ctx, system):
    return bool(ctx.bot.db.cfg(_gid(ctx), system + ".enabled", False))

async def _cfg_fallback(ctx, group, name, args):
    return await generic_config(ctx, group, name, args)

# ---------------- Logging / Automod ----------------
@category_handler("Logging")
async def logging_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name in ("message", "member", "moderation", "voice", "server"):
        ch = args.get("channel") or ctx.channel
        db.set_cfg(gid, "logging." + name, ch.id)
        await send_card(ctx, "📝 Log channel", name.title() + " logs → " + ch.mention)
        return True
    if name == "ignore":
        ch = args.get("channel") or ctx.channel
        lst = list_cfg(ctx, "logging.ignored")
        if ch.id not in lst:
            lst.append(ch.id); set_list_cfg(ctx, "logging.ignored", lst)
        await send_card(ctx, "✅ Ignored", ch.mention + " will not be logged.")
        return True
    if name == "unignore":
        ch = args.get("channel") or ctx.channel
        set_list_cfg(ctx, "logging.ignored", [x for x in list_cfg(ctx, "logging.ignored") if x != ch.id])
        await send_card(ctx, "✅ Unignored", ch.mention)
        return True
    if name == "ignored":
        await send_card(ctx, "📝 Ignored channels", "\n".join("<#" + str(x) + ">" for x in list_cfg(ctx, "logging.ignored")) or "None")
        return True
    if name == "test":
        ch_id = db.cfg(gid, "logging.server") or db.cfg(gid, "logging.channel")
        ch = ctx.guild.get_channel(ch_id) if ch_id else None
        if ch:
            await ch.send(swap("📝 Test log from Blight — logging works."))
            await send_card(ctx, "✅ Test sent", "Check " + ch.mention)
        else:
            await send_card(ctx, "⚠️ Logging", "Run logging setup first.")
        return True
    return await _cfg_fallback(ctx, group, name, args)

async def create_discord_automod_rules(ctx):
    """Create real Discord AutoMod rules (keyword preset, spam, mention spam).

    Using Discord's AutoMod API is what qualifies the app for Discord's
    'Uses AutoMod' profile badge. Returns (created_names, error_message).
    """
    guild = ctx.guild
    db, gid = ctx.bot.db, guild.id
    if not guild.me.guild_permissions.manage_guild:
        return [], "I need the **Manage Server** permission to create Discord AutoMod rules."
    existing = db.cfg(gid, "automod.discord_rule_ids", {}) or {}
    alert_channel = db.cfg(gid, "automod.log_channel") or db.cfg(gid, "logging.moderation")
    mention_limit = db.cfg(gid, "antimention.limit", 5)
    badwords = [w for w in (db.cfg(gid, "badwords.list", []) or []) if w][:100]
    specs = [
        ("keyword_preset", "Blight Keyword Preset",
         discord.AutoModTrigger(type=discord.AutoModRuleTriggerType.keyword_preset,
                                presets=discord.AutoModPresets(profanity=True, sexual_content=True, slurs=True))),
        ("spam", "Blight Spam Protection",
         discord.AutoModTrigger(type=discord.AutoModRuleTriggerType.spam)),
        ("mention_spam", "Blight Mention Spam",
         discord.AutoModTrigger(type=discord.AutoModRuleTriggerType.mention_spam,
                                mention_limit=max(1, min(50, mention_limit)),
                                mention_raid_protection=True)),
    ]
    if badwords:
        specs.append(("keyword", "Blight Bad Words",
                      discord.AutoModTrigger(type=discord.AutoModRuleTriggerType.keyword,
                                             keyword_filter=badwords)))
    created = []
    for key, rule_name, trigger in specs:
        if existing.get(key):
            created.append(rule_name + " (already active)")
            continue
        actions = [discord.AutoModRuleAction(type=discord.AutoModRuleActionType.block_message,
                                             custom_message="Blocked by Blight AutoMod.")]
        if alert_channel:
            actions.append(discord.AutoModRuleAction(type=discord.AutoModRuleActionType.send_alert_message,
                                                     channel_id=alert_channel))
        try:
            rule = await guild.create_automod_rule(
                name=rule_name, event_type=discord.AutoModRuleEventType.message_send,
                trigger=trigger, actions=actions, enabled=True, reason="Blight AutoMod setup")
            existing[key] = rule.id
            created.append(rule_name)
        except discord.Forbidden:
            return created, "Discord refused rule creation. Give me **Manage Server** and try again."
        except discord.HTTPException as exc:
            return created, "Discord AutoMod error: " + str(exc)[:200]
    db.set_cfg(gid, "automod.discord_rule_ids", existing)
    return created, None

async def delete_discord_automod_rules(ctx):
    guild = ctx.guild
    db, gid = ctx.bot.db, guild.id
    existing = db.cfg(gid, "automod.discord_rule_ids", {}) or {}
    removed = 0
    for key, rule_id in list(existing.items()):
        try:
            rule = await guild.fetch_automod_rule(rule_id)
            await rule.delete(reason="Blight AutoMod disabled")
            removed += 1
        except Exception:
            pass
    db.set_cfg(gid, "automod.discord_rule_ids", {})
    return removed

@category_handler("Automod")
async def automod_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if group == "automod":
        if name == "punishment":
            val = (args.get("text") or "delete").lower()
            if val not in ("delete", "warn", "timeout", "kick", "ban"):
                await send_card(ctx, "⚠️ Punishment", "Choose delete, warn, timeout, kick or ban.")
                return True
            db.set_cfg(gid, "automod.punishment", val)
            await send_card(ctx, "🤖 Punishment", val)
            return True
        if name == "logchannel":
            ch = args.get("channel") or ctx.channel
            db.set_cfg(gid, "automod.log_channel", ch.id)
            await send_card(ctx, "🤖 Log channel", ch.mention)
            return True
        if name in ("whitelist", "unwhitelist"):
            ch = args.get("channel") or ctx.channel
            lst = list_cfg(ctx, "automod.whitelist")
            if name == "whitelist" and ch.id not in lst:
                lst.append(ch.id)
            if name == "unwhitelist":
                lst = [x for x in lst if x != ch.id]
            set_list_cfg(ctx, "automod.whitelist", lst)
            await send_card(ctx, "✅ Whitelist", ch.mention + " " + name + " done.")
            return True
        if name == "whitelisted":
            await send_card(ctx, "🤖 Whitelisted", "\n".join("<#" + str(x) + ">" for x in list_cfg(ctx, "automod.whitelist")) or "None")
            return True
        if name == "strikes":
            target = _member(ctx, args.get("user"))
            await send_card(ctx, "⚠️ Strikes", target.mention + " has **" + str(int(db.count("guild", gid, "strikes." + str(target.id)))) + "** strikes.")
            return True
        if name == "clearstrikes":
            db.set_count("guild", gid, "strikes." + str(args["user"].id), 0)
            await send_card(ctx, "🧹 Cleared", args["user"].mention)
            return True
        if name in ("setup", "enable"):
            db.set_cfg(gid, "automod.enabled", True)
            for sysname in ("antispam", "antilink", "badwords", "anticaps", "antimention"):
                db.set_cfg(gid, sysname + ".enabled", True)
            created, error = await create_discord_automod_rules(ctx)
            fields = [("Internal filters", "Anti-spam, anti-link, bad words, caps, mentions"),
                      ("Discord AutoMod rules", "\n".join("• " + c for c in created) or "None created")]
            if error:
                fields.append(("Note", error))
            await send_card(ctx, "🤖 Automod ready", "Blight AutoMod is on, including real Discord AutoMod rules.", fields)
            return True
        if name in ("disable", "reset"):
            removed = await delete_discord_automod_rules(ctx)
            db.set_cfg(gid, "automod.enabled", False)
            if name == "reset":
                db.delete_prefix("guild", gid, "automod.")
            await send_card(ctx, "🤖 Automod off", "Internal automod disabled and **" + str(removed) +
                            "** Discord AutoMod rules deleted.")
            return True
        if name == "status":
            rule_ids = db.cfg(gid, "automod.discord_rule_ids", {}) or {}
            await send_card(ctx, "🤖 Automod status", "",
                            [("Enabled", bool(db.cfg(gid, "automod.enabled", False))),
                             ("Discord AutoMod rules", len(rule_ids)),
                             ("Rule IDs", ", ".join(str(v) for v in rule_ids.values()) or "None")])
            return True
    if group == "antilink":
        if name == "allow":
            dom = (args.get("text") or "").lower().strip()
            lst = list_cfg(ctx, "antilink.allowed")
            if dom and dom not in lst:
                lst.append(dom); set_list_cfg(ctx, "antilink.allowed", lst)
            await send_card(ctx, "✅ Allowed", dom)
            return True
        if name == "remove":
            dom = (args.get("text") or "").lower().strip()
            set_list_cfg(ctx, "antilink.allowed", [x for x in list_cfg(ctx, "antilink.allowed") if x != dom])
            await send_card(ctx, "✅ Removed", dom)
            return True
        if name == "list":
            await send_card(ctx, "🔗 Allowed domains", "\n".join(list_cfg(ctx, "antilink.allowed")) or "None")
            return True
        if name == "invites":
            on = (args.get("text") or "on").lower() in ("on", "true", "yes", "enable")
            db.set_cfg(gid, "antilink.invites", on)
            await send_card(ctx, "🔗 Invite blocking", str(on))
            return True
    if group == "badwords":
        words = list_cfg(ctx, "badwords.list")
        if name == "add":
            w = (args.get("text") or "").lower().strip()
            if w and w not in words:
                words.append(w); set_list_cfg(ctx, "badwords.list", words)
            db.set_cfg(gid, "badwords.enabled", True)
            await send_card(ctx, "✅ Bad word added", w)
            return True
        if name == "remove":
            w = (args.get("text") or "").lower().strip()
            set_list_cfg(ctx, "badwords.list", [x for x in words if x != w])
            await send_card(ctx, "✅ Removed", w)
            return True
        if name == "list":
            await send_card(ctx, "🤖 Bad words", ", ".join(words) or "None")
            return True
        if name == "clear":
            set_list_cfg(ctx, "badwords.list", [])
            await send_card(ctx, "🧹 Cleared", "Bad words cleared.")
            return True
    # numeric settings
    numeric = {("antispam", "limit"): "antispam.limit", ("antispam", "window"): "antispam.window",
               ("anticaps", "percent"): "anticaps.percent", ("antimention", "limit"): "antimention.limit"}
    if (group, name) in numeric:
        db.set_cfg(gid, numeric[(group, name)], max(1, args.get("amount") or 1))
        db.set_cfg(gid, group + ".enabled", True)
        await send_card(ctx, "🤖 " + group.title(), name + " set to **" + str(args.get("amount")) + "**")
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Greet ----------------
@category_handler("Greet & Farewell")
async def greet_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "message":
        db.set_cfg(gid, group + ".message", args.get("text") or "")
        await send_card(ctx, "👋 Message set", (args.get("text") or "")[:500])
        return True
    if name == "dmmessage":
        db.set_cfg(gid, "greet.dm_message", args.get("text") or "")
        await send_card(ctx, "👋 DM message set", (args.get("text") or "")[:500])
        return True
    if name == "variables":
        await send_card(ctx, "👋 Variables", "{user} mention\n{username} name\n{server} server name\n{membercount} member count")
        return True
    if name == "test":
        msg = db.cfg(gid, group + ".message") or ("Welcome {user} to {server}!" if group == "greet" else "{username} left {server}.")
        await send_text(ctx, clean_template(msg, ctx.author, ctx.guild))
        return True
    if name == "embed":
        on = (args.get("text") or "on").lower() in ("on", "true", "yes")
        db.set_cfg(gid, group + ".card", on)
        await send_card(ctx, "👋 Card style", str(on))
        return True
    if name == "dm":
        on = (args.get("text") or "on").lower() in ("on", "true", "yes")
        db.set_cfg(gid, "greet.dm", on)
        await send_card(ctx, "👋 Welcome DM", str(on))
        return True
    if name == "autorole":
        role = args.get("role")
        if role:
            db.set_cfg(gid, "greet.autorole", role.id)
            await send_card(ctx, "🎭 Autorole", role.mention)
            return True
    if name == "image":
        db.set_cfg(gid, "greet.image", args.get("text") or "")
        await send_card(ctx, "🖼️ Image set", args.get("text") or "")
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Leveling ----------------
def level_from_xp(xp):
    lvl = 0
    need = 100
    total = 0
    while xp >= total + need:
        total += need
        lvl += 1
        need = 100 + lvl * 50
    return lvl, int(xp - total), need

@category_handler("Leveling")
async def leveling_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name in ("rank", "lvl"):
        target = _member(ctx, args.get("user"))
        xp = db.count("guild", gid, "xp." + str(target.id))
        lvl, cur, need = level_from_xp(xp)
        bar_len = 12
        filled = int(bar_len * cur / max(1, need))
        bar = "█" * filled + "░" * (bar_len - filled)
        await send_card(ctx, "📈 " + target.display_name, "",
                        [("Level", lvl), ("XP", str(int(xp)) + " total"), ("Progress", bar + " " + str(cur) + "/" + str(need))],
                        thumbnail=target.display_avatar.url)
        return True
    if name == "leaderboard":
        rows = db.top("guild", "xp.", 0)  # placeholder replaced below
        all_rows = [(sid, n) for sid, n in db.top("guild", "xp", 0)] if False else None
        # counters keyed xp.<uid>: scan via top on prefix using raw query helper
        rows = _top_prefix(db, gid, "xp.", 10)
        lines = []
        for i, (key, n) in enumerate(rows, 1):
            uid = key.split(".", 1)[1]
            lvl, _c, _n = level_from_xp(n)
            lines.append(str(i) + ". <@" + uid + "> — Level " + str(lvl) + " (" + str(int(n)) + " XP)")
        await send_card(ctx, "🏆 Level leaderboard", "\n".join(lines) or "No XP yet. Chat to earn XP.")
        return True
    if group == "leveling":
        if name == "style":
            db.set_cfg(gid, "leveling.style", args.get("text") or "dark")
            await send_card(ctx, "🎨 Style", args.get("text") or "dark")
            return True
        if name == "message":
            db.set_cfg(gid, "leveling.message", args.get("text") or "")
            await send_card(ctx, "📈 Message set", (args.get("text") or "")[:300])
            return True
        if name == "multiplier":
            db.set_cfg(gid, "leveling.multiplier", max(0.1, args.get("value") or 1))
            await send_card(ctx, "📈 Multiplier", str(args.get("value")))
            return True
        if name == "cooldown":
            db.set_cfg(gid, "leveling.cooldown", max(0, args.get("amount") or 60))
            await send_card(ctx, "⏰ Cooldown", str(args.get("amount")) + "s")
            return True
        if name in ("ignored", "unignore"):
            ch = args.get("channel") or ctx.channel
            lst = list_cfg(ctx, "leveling.ignored")
            if name == "ignored" and ch.id not in lst:
                lst.append(ch.id)
            if name == "unignore":
                lst = [x for x in lst if x != ch.id]
            set_list_cfg(ctx, "leveling.ignored", lst)
            await send_card(ctx, "✅ Leveling ignore", ch.mention + " " + name)
            return True
        if name == "reward":
            role = args.get("role")
            rewards = db.cfg(gid, "leveling.rewards", {}) or {}
            rewards[str(args.get("amount"))] = role.id if role else None
            db.set_cfg(gid, "leveling.rewards", rewards)
            await send_card(ctx, "🎁 Reward", "Level " + str(args.get("amount")) + " → " + (role.mention if role else "none"))
            return True
        if name == "rewards":
            rewards = db.cfg(gid, "leveling.rewards", {}) or {}
            await send_card(ctx, "🎁 Level rewards", "\n".join("Level " + k + " → <@&" + str(v) + ">" for k, v in sorted(rewards.items(), key=lambda x: int(x[0]))) or "None")
            return True
        if name == "removereward":
            rewards = db.cfg(gid, "leveling.rewards", {}) or {}
            rewards.pop(str(args.get("amount")), None)
            db.set_cfg(gid, "leveling.rewards", rewards)
            await send_card(ctx, "✅ Removed", "Level " + str(args.get("amount")))
            return True
        if name in ("givexp", "takexp", "setlevel", "reset"):
            target = _member(ctx, args.get("user"))
            key = "xp." + str(target.id)
            if name == "givexp":
                db.incr("guild", gid, key, args.get("amount") or 0)
            elif name == "takexp":
                db.set_count("guild", gid, key, max(0, db.count("guild", gid, key) - (args.get("amount") or 0)))
            elif name == "setlevel":
                lvl = max(0, args.get("amount") or 0)
                xp_needed = sum(100 + i * 50 for i in range(lvl))
                db.set_count("guild", gid, key, xp_needed)
            else:
                db.set_count("guild", gid, key, 0)
            await send_card(ctx, "📈 Updated", target.mention + " XP: " + str(int(db.count("guild", gid, key))))
            return True
        if name == "resetall":
            _clear_prefix(db, gid, "xp.")
            await send_card(ctx, "🧹 Reset", "All levels reset.")
            return True
    return await _cfg_fallback(ctx, group, name, args)

def _top_prefix(db, gid, prefix, limit):
    with db.lock:
        rows = db.conn.execute("SELECT key,n FROM counters WHERE scope='guild' AND sid=? AND key LIKE ? ORDER BY n DESC LIMIT ?",
                               (str(gid), prefix + "%", limit)).fetchall()
    return rows

def _clear_prefix(db, gid, prefix):
    with db.lock:
        db.conn.execute("DELETE FROM counters WHERE scope='guild' AND sid=? AND key LIKE ?", (str(gid), prefix + "%"))
        db.conn.commit()

# ---------------- Giveaways ----------------
class GiveawayView(ui.View):
    def __init__(self, bot, item_id):
        super().__init__(timeout=None)
        self.bot, self.item_id = bot, item_id

    @ui.button(label="🎁 Enter", style=discord.ButtonStyle.secondary, custom_id="blight_giveaway_enter")
    async def enter(self, interaction, button):
        db = self.bot.db
        for iid, scope, sid, data, _t in db.all_items("giveaway"):
            if iid == self.item_id:
                entries = data.get("entries", [])
                if interaction.user.id in (data.get("blacklist") or []):
                    await interaction.response.send_message("You are blacklisted from giveaways.", ephemeral=True)
                    return
                if interaction.user.id in entries:
                    entries.remove(interaction.user.id)
                    msg = "You left the giveaway."
                else:
                    entries.append(interaction.user.id)
                    msg = "You entered the giveaway. Good luck."
                data["entries"] = entries
                db.update_item(iid, data)
                await interaction.response.send_message(msg + " Entries: " + str(len(entries)), ephemeral=True)
                return
        await interaction.response.send_message("This giveaway has ended.", ephemeral=True)

@category_handler("Giveaways")
async def giveaway_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "start":
        from core.utils import parse_duration
        duration = parse_duration(args.get("text")) or 3600
        # args: text=duration, text2=prize
        prize = args.get("text2") or "Prize"
        winners = max(1, args.get("amount") or 1)
        ends = time.time() + duration
        iid = db.add_item("guild", gid, "giveaway",
                          {"prize": prize, "winners": winners, "ends": ends, "entries": [], "channel": ctx.channel.id,
                           "host": ctx.author.id, "blacklist": list_cfg(ctx, "giveaway.blacklist")})
        view = GiveawayView(ctx.bot, iid)
        customise_view(view)
        card = Card("🎁 Giveaway", "**" + prize + "**\nEnds <t:" + str(int(ends)) + ":R> · Winners: " + str(winners) +
                    "\nHosted by " + ctx.author.mention, footer="Blight · Giveaway #" + str(iid), extra_items=[ui.ActionRow(view.children[0])])
        if getattr(ctx, "interaction", None) is not None and not ctx.interaction.response.is_done():
            await ctx.interaction.response.send_message(view=card)
        else:
            await ctx.send(view=card)
        return True
    if name in ("end", "reroll"):
        rows = db.items("guild", gid, "giveaway", 50)
        target = None
        for iid, data, _t in rows:
            if args.get("amount") in (None, iid) and not data.get("ended"):
                target = (iid, data); break
        if not target:
            # reroll can use ended
            for iid, data, _t in rows:
                if args.get("amount") in (None, iid):
                    target = (iid, data); break
        if not target:
            await send_card(ctx, "🎁 Giveaway", "No giveaway found.")
            return True
        iid, data = target
        entries = data.get("entries", [])
        if not entries:
            await send_card(ctx, "🎁 Giveaway ended", "No entries for **" + data.get("prize", "") + "**.")
            data["ended"] = True; db.update_item(iid, data)
            return True
        winners = random.sample(entries, min(len(entries), data.get("winners", 1)))
        data["ended"] = True; data["winner_ids"] = winners; db.update_item(iid, data)
        await send_text(ctx, "🎉 Congratulations " + " ".join("<@" + str(w) + ">" for w in winners) +
                        " — you won **" + data.get("prize", "") + "**!")
        return True
    if name == "edit":
        for iid, data, _t in db.items("guild", gid, "giveaway", 50):
            if iid == args.get("amount"):
                data["prize"] = args.get("text") or data.get("prize")
                db.update_item(iid, data)
                await send_card(ctx, "✅ Edited", "Prize: " + data["prize"])
                return True
        await send_card(ctx, "🎁 Giveaway", "Not found.")
        return True
    if name == "list":
        rows = [(i, d) for i, d, _t in db.items("guild", gid, "giveaway", 50) if not d.get("ended")]
        await send_card(ctx, "🎁 Active giveaways", "\n".join("#" + str(i) + " " + d.get("prize", "") + " — ends <t:" + str(int(d.get("ends", 0))) + ":R>" for i, d in rows) or "None")
        return True
    if name == "entries":
        for iid, data, _t in db.items("guild", gid, "giveaway", 50):
            if iid == args.get("amount"):
                await send_card(ctx, "🎁 Entries", str(len(data.get("entries", []))) + " entries for " + data.get("prize", ""))
                return True
        await send_card(ctx, "🎁 Giveaway", "Not found.")
        return True
    if name in ("blacklist", "unblacklist"):
        lst = list_cfg(ctx, "giveaway.blacklist")
        u = args["user"]
        if name == "blacklist" and u.id not in lst:
            lst.append(u.id)
        if name == "unblacklist":
            lst = [x for x in lst if x != u.id]
        set_list_cfg(ctx, "giveaway.blacklist", lst)
        await send_card(ctx, "✅ Blacklist", u.mention + " " + name + " done.")
        return True
    if name == "blacklisted":
        await send_card(ctx, "🚫 Blacklisted", "\n".join("<@" + str(x) + ">" for x in list_cfg(ctx, "giveaway.blacklist")) or "None")
        return True
    if name == "winchance":
        rows = [(i, d) for i, d, _t in db.items("guild", gid, "giveaway", 20) if not d.get("ended")]
        lines = []
        for i, d in rows:
            entries = d.get("entries", [])
            chance = (100.0 * d.get("winners", 1) / len(entries)) if entries and ctx.author.id in entries else 0
            lines.append("#" + str(i) + " " + d.get("prize", "") + " — " + ("%.1f%%" % chance if chance else "not entered"))
        await send_card(ctx, "🎁 Win chance", "\n".join(lines) or "No active giveaways.")
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Voicemaster ----------------
def _temp_channel(ctx):
    if not ctx.author.voice or not ctx.author.voice.channel:
        return None
    ch = ctx.author.voice.channel
    owner = ctx.bot.db.cfg(_gid(ctx), "voicemaster.owner." + str(ch.id))
    return ch, owner

@category_handler("Voicemaster")
async def voicemaster_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "panel":
        ch = args.get("channel") or ctx.channel
        await ch.send(view=Card("🔊 Voicemaster", "Join the **Join to Create** channel to get your own voice channel.\n"
                                "Use the voicemaster commands to lock, rename, limit and manage it.", footer="Blight"))
        await send_card(ctx, "✅ Panel sent", ch.mention)
        return True
    if name == "category":
        db.set_cfg(gid, "voicemaster.category", int("".join(c for c in (args.get("text") or "0") if c.isdigit()) or 0))
        await send_card(ctx, "🔊 Category set", str(db.cfg(gid, "voicemaster.category")))
        return True
    if name in ("setup", "enable", "disable", "config", "reset"):
        return await _cfg_fallback(ctx, group, name, args)
    found = _temp_channel(ctx)
    if not found:
        await send_card(ctx, "🔊 Voicemaster", "Join your temp voice channel first.")
        return True
    ch, owner = found
    if name == "info":
        await send_card(ctx, "🔊 " + ch.name, "", [("Owner", "<@" + str(owner) + ">" if owner else "None"),
                                                    ("Members", len(ch.members)), ("Limit", ch.user_limit or "∞")])
        return True
    if name == "claim":
        if owner and any(m.id == owner for m in ch.members):
            await send_card(ctx, "🔊 Claim", "The owner is still in the channel.")
            return True
        db.set_cfg(gid, "voicemaster.owner." + str(ch.id), ctx.author.id)
        await send_card(ctx, "✅ Claimed", ch.name + " is yours now.")
        return True
    if owner != ctx.author.id and not ctx.author.guild_permissions.administrator:
        await send_card(ctx, "🚫 Voicemaster", "Only the channel owner can do that.")
        return True
    if name == "name":
        await ch.edit(name=(args.get("text") or ch.name)[:100])
        await send_card(ctx, "✅ Renamed", ch.name)
    elif name == "limit":
        await ch.edit(user_limit=max(0, min(99, args.get("amount") or 0)))
        await send_card(ctx, "✅ Limit", str(ch.user_limit))
    elif name in ("lock", "unlock", "hide", "unhide"):
        everyone = ctx.guild.default_role
        if name == "lock":
            await ch.set_permissions(everyone, connect=False)
        elif name == "unlock":
            await ch.set_permissions(everyone, connect=None)
        elif name == "hide":
            await ch.set_permissions(everyone, view_channel=False)
        else:
            await ch.set_permissions(everyone, view_channel=None)
        await send_card(ctx, "🔒 Channel", ch.name + " " + name + " done.")
    elif name == "transfer":
        db.set_cfg(gid, "voicemaster.owner." + str(ch.id), args["user"].id)
        await send_card(ctx, "✅ Transferred", args["user"].mention + " owns " + ch.name)
    elif name == "permit":
        await ch.set_permissions(args["user"], connect=True, view_channel=True)
        await send_card(ctx, "✅ Permitted", args["user"].mention)
    elif name == "reject":
        await ch.set_permissions(args["user"], connect=False)
        m = _member(ctx, args["user"])
        if isinstance(m, discord.Member) and m.voice and m.voice.channel == ch:
            await m.move_to(None)
        await send_card(ctx, "🚫 Rejected", args["user"].mention)
    elif name == "bitrate":
        await ch.edit(bitrate=max(8000, min(ctx.guild.bitrate_limit, (args.get("amount") or 64) * 1000)))
        await send_card(ctx, "✅ Bitrate", str(ch.bitrate // 1000) + "kbps")
    elif name == "region":
        await ch.edit(rtc_region=args.get("text") or None)
        await send_card(ctx, "✅ Region", str(ch.rtc_region))
    elif name == "delete":
        await ch.delete()
        await send_card(ctx, "🧹 Deleted", "Temp channel deleted.")
    elif name == "invite":
        invite = await ch.create_invite(max_age=3600)
        try:
            await args["user"].send("Join my voice channel: " + invite.url)
        except Exception:
            pass
        await send_card(ctx, "📨 Invite sent", args["user"].mention)
    return True

# ---------------- Suggestions / Feedback ----------------
@category_handler("Suggestions")
async def suggestions_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "suggest":
        ch_id = db.cfg(gid, "suggestions.channel")
        ch = ctx.guild.get_channel(ch_id) if ch_id else ctx.channel
        iid = db.add_item("guild", gid, "suggestion", {"text": args.get("text") or "", "author": ctx.author.id, "status": "pending"})
        msg = await ch.send(view=Card("💡 Suggestion #" + str(iid), args.get("text") or "",
                                      [("By", ctx.author.mention), ("Status", "Pending")], footer="Blight · Suggestions"))
        db.set_cfg(gid, "suggestion.msg." + str(iid), msg.id)
        db.set_cfg(gid, "suggestion.chan." + str(iid), ch.id)
        try:
            await msg.add_reaction(reaction_emoji("👍")); await msg.add_reaction(reaction_emoji("👎"))
        except Exception:
            pass
        await send_card(ctx, "✅ Suggestion sent", "#" + str(iid) + " in " + ch.mention)
        return True
    if name in ("approve", "deny", "consider", "implemented"):
        status = {"approve": "Approved", "deny": "Denied", "consider": "Considered", "implemented": "Implemented"}[name]
        for iid, data, _t in db.items("guild", gid, "suggestion", 200):
            if iid == args.get("amount"):
                data["status"] = status; data["reason"] = args.get("text") or ""
                db.update_item(iid, data)
                await send_card(ctx, "💡 Suggestion " + status, "#" + str(iid) + " " + (args.get("text") or ""))
                return True
        await send_card(ctx, "💡 Suggestion", "Not found.")
        return True
    if name in ("list", "top"):
        rows = db.items("guild", gid, "suggestion", 15)
        await send_card(ctx, "💡 Suggestions", "\n".join("#" + str(i) + " [" + d.get("status", "") + "] " + d.get("text", "")[:80] for i, d, _t in rows) or "None")
        return True
    if name == "anonymous":
        on = (args.get("text") or "off").lower() in ("on", "true", "yes")
        db.set_cfg(gid, "suggestions.anonymous", on)
        await send_card(ctx, "💡 Anonymous", str(on))
        return True
    return await _cfg_fallback(ctx, group, name, args)

@category_handler("Feedback")
async def feedback_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "send":
        ch_id = db.cfg(gid, "feedback.channel")
        ch = ctx.guild.get_channel(ch_id) if ch_id else None
        iid = db.add_item("guild", gid, "feedback", {"text": args.get("text") or "", "author": ctx.author.id, "status": "open"})
        if ch:
            await ch.send(view=Card("📨 Feedback #" + str(iid), args.get("text") or "",
                                    [("By", "Anonymous" if db.cfg(gid, "feedback.anonymous") else ctx.author.mention)], footer="Blight"))
        await send_card(ctx, "✅ Feedback sent", "Thank you. Reference #" + str(iid), ephemeral=True)
        return True
    if name == "list":
        rows = db.items("guild", gid, "feedback", 15)
        await send_card(ctx, "📨 Feedback", "\n".join("#" + str(i) + " [" + d.get("status", "") + "] " + d.get("text", "")[:80] for i, d, _t in rows) or "None")
        return True
    if name == "reply":
        for iid, data, _t in db.items("guild", gid, "feedback", 200):
            if iid == args.get("amount"):
                data["reply"] = args.get("text") or ""; db.update_item(iid, data)
                user = ctx.guild.get_member(data.get("author"))
                if user:
                    try:
                        await user.send("Reply to your feedback in " + ctx.guild.name + ": " + (args.get("text") or ""))
                    except Exception:
                        pass
                await send_card(ctx, "✅ Replied", "#" + str(iid))
                return True
        await send_card(ctx, "📨 Feedback", "Not found.")
        return True
    if name == "close":
        for iid, data, _t in db.items("guild", gid, "feedback", 200):
            if iid == args.get("amount"):
                data["status"] = "closed"; db.update_item(iid, data)
                await send_card(ctx, "✅ Closed", "#" + str(iid))
                return True
        await send_card(ctx, "📨 Feedback", "Not found.")
        return True
    if name == "anonymous":
        on = (args.get("text") or "off").lower() in ("on", "true", "yes")
        db.set_cfg(gid, "feedback.anonymous", on)
        await send_card(ctx, "📨 Anonymous", str(on))
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Staff ----------------
class ApplyModal(ui.Modal, title="Staff Application"):
    def __init__(self, bot, guild_id, questions):
        super().__init__()
        self.bot, self.guild_id = bot, guild_id
        self.fields = []
        for q in questions[:5]:
            field = ui.TextInput(label=q[:45], style=discord.TextStyle.paragraph, max_length=1000)
            self.fields.append((q, field))
            self.add_item(field)

    async def on_submit(self, interaction):
        answers = [{"q": q, "a": f.value} for q, f in self.fields]
        iid = self.bot.db.add_item("guild", self.guild_id, "application",
                                   {"user": interaction.user.id, "answers": answers, "status": "pending"})
        ch_id = self.bot.db.cfg(self.guild_id, "staff.channel")
        guild = interaction.guild
        ch = guild.get_channel(ch_id) if ch_id and guild else None
        if ch:
            await ch.send(view=Card("👥 Application #" + str(iid), interaction.user.mention,
                                    [(a["q"][:60], a["a"][:400]) for a in answers], footer="Blight · Staff"))
        await interaction.response.send_message("Application submitted. Reference #" + str(iid), ephemeral=True)

class ApplyView(ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @ui.button(label="👥 Apply", style=discord.ButtonStyle.secondary, custom_id="blight_apply")
    async def apply_btn(self, interaction, button):
        if not self.bot.db.cfg(interaction.guild.id, "staff.enabled", True):
            await interaction.response.send_message("Applications are closed.", ephemeral=True)
            return
        questions = self.bot.db.cfg(interaction.guild.id, "staff.questions", ["Why do you want to join staff?"]) or []
        await interaction.response.send_modal(ApplyModal(self.bot, interaction.guild.id, questions))

@category_handler("Staff")
async def staff_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "panel":
        ch = args.get("channel") or ctx.channel
        view = ApplyView(ctx.bot); customise_view(view)
        await ch.send(view=Card("👥 Staff Applications", "Click Apply to submit your application.", footer="Blight",
                                extra_items=[ui.ActionRow(view.children[0])]))
        await send_card(ctx, "✅ Panel sent", ch.mention)
        return True
    if name == "addquestion":
        qs = list_cfg(ctx, "staff.questions")
        if len(qs) >= 5:
            await send_card(ctx, "⚠️ Questions", "Maximum 5 questions.")
            return True
        qs.append(args.get("text") or ""); set_list_cfg(ctx, "staff.questions", qs)
        await send_card(ctx, "✅ Question added", str(len(qs)) + "/5")
        return True
    if name == "removequestion":
        qs = list_cfg(ctx, "staff.questions")
        idx = (args.get("amount") or 1) - 1
        if 0 <= idx < len(qs):
            qs.pop(idx); set_list_cfg(ctx, "staff.questions", qs)
        await send_card(ctx, "✅ Removed", str(len(qs)) + " questions left.")
        return True
    if name == "questions":
        qs = list_cfg(ctx, "staff.questions")
        await send_card(ctx, "👥 Questions", "\n".join(str(i + 1) + ". " + q for i, q in enumerate(qs)) or "None")
        return True
    if name == "apply":
        if getattr(ctx, "interaction", None) is not None:
            questions = list_cfg(ctx, "staff.questions") or ["Why do you want to join staff?"]
            await ctx.interaction.response.send_modal(ApplyModal(ctx.bot, gid, questions))
        else:
            await send_card(ctx, "👥 Apply", "Use the slash version of this command or the application panel to open the form.")
        return True
    if name in ("review", "accept", "reject"):
        for iid, data, _t in db.items("guild", gid, "application", 200):
            if iid == args.get("amount"):
                if name == "review":
                    await send_card(ctx, "👥 Application #" + str(iid), "<@" + str(data.get("user")) + "> — " + data.get("status", ""),
                                    [(a["q"][:60], a["a"][:300]) for a in data.get("answers", [])])
                else:
                    data["status"] = "accepted" if name == "accept" else "rejected"
                    db.update_item(iid, data)
                    member = ctx.guild.get_member(data.get("user"))
                    if member:
                        if name == "accept":
                            role_id = db.cfg(gid, "staff.role")
                            role = ctx.guild.get_role(role_id) if role_id else None
                            if role:
                                try:
                                    await member.add_roles(role)
                                except Exception:
                                    pass
                        try:
                            await member.send("Your staff application in " + ctx.guild.name + " was " + data["status"] + ". " + (args.get("text") or ""))
                        except Exception:
                            pass
                    await send_card(ctx, "✅ Application " + data["status"], "#" + str(iid))
                return True
        await send_card(ctx, "👥 Application", "Not found.")
        return True
    if name == "list":
        rows = db.items("guild", gid, "application", 15)
        await send_card(ctx, "👥 Applications", "\n".join("#" + str(i) + " <@" + str(d.get("user")) + "> — " + d.get("status", "") for i, d, _t in rows) or "None")
        return True
    if name == "role":
        role = args.get("role")
        if role:
            db.set_cfg(gid, "staff.role", role.id)
            await send_card(ctx, "🎭 Staff role", role.mention)
            return True
    if name in ("open", "close"):
        db.set_cfg(gid, "staff.enabled", name == "open")
        await send_card(ctx, "👥 Applications", "Open" if name == "open" else "Closed")
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Tickets ----------------
class TicketView(ui.View):
    def __init__(self, bot):
        super().__init__(timeout=None)
        self.bot = bot

    @ui.button(label="🎫 Open Ticket", style=discord.ButtonStyle.secondary, custom_id="blight_ticket_open")
    async def open_btn(self, interaction, button):
        await create_ticket(self.bot, interaction.guild, interaction.user, "General Support", interaction)

async def create_ticket(bot, guild, user, category_name, interaction=None, ctx=None):
    db = bot.db
    existing = db.cfg(guild.id, "ticket.open." + str(user.id))
    if existing and guild.get_channel(existing):
        msg = "You already have an open ticket: <#" + str(existing) + ">"
        if interaction:
            await interaction.response.send_message(msg, ephemeral=True)
        elif ctx:
            await send_text(ctx, msg, ephemeral=True)
        return None
    cat_id = db.cfg(guild.id, "ticket.category")
    cat = guild.get_channel(cat_id) if cat_id else None
    overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
                  user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
                  guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
    for rid in list_cfg(type("C", (), {"bot": bot, "guild": guild})(), "ticket.support_roles") if False else (db.cfg(guild.id, "ticket.support_roles", []) or []):
        role = guild.get_role(rid)
        if role:
            overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    ch = await guild.create_text_channel("ticket-" + user.name[:20], category=cat, overwrites=overwrites,
                                         topic="Blight ticket · " + category_name + " · " + str(user.id))
    db.set_cfg(guild.id, "ticket.open." + str(user.id), ch.id)
    db.set_cfg(guild.id, "ticket.owner." + str(ch.id), user.id)
    iid = db.add_item("guild", guild.id, "ticket", {"user": user.id, "channel": ch.id, "category": category_name, "status": "open", "notes": []})
    db.set_cfg(guild.id, "ticket.id." + str(ch.id), iid)
    await ch.send(user.mention, view=Card("🎫 Ticket #" + str(iid), "Category: **" + category_name + "**\nSupport will be with you soon. Use the ticket close command when done.", footer="Blight"))
    if interaction:
        await interaction.response.send_message("Ticket created: " + ch.mention, ephemeral=True)
    elif ctx:
        await send_card(ctx, "🎫 Ticket created", ch.mention)
    return ch

@category_handler("Tickets")
async def tickets_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if group == "category":
        cats = list_cfg(ctx, "ticket.categories")
        if name == "add":
            val = args.get("text") or ""
            if val and val not in cats:
                cats.append(val); set_list_cfg(ctx, "ticket.categories", cats)
            await send_card(ctx, "✅ Category added", val)
            return True
        if name == "remove":
            set_list_cfg(ctx, "ticket.categories", [x for x in cats if x.lower() != (args.get("text") or "").lower()])
            await send_card(ctx, "✅ Removed", args.get("text") or "")
            return True
        if name == "list":
            await send_card(ctx, "🎫 Ticket categories", "\n".join("• " + c for c in cats) or "None")
            return True
    if group == "supportrole":
        roles = list_cfg(ctx, "ticket.support_roles")
        if name == "add" and args.get("role"):
            if args["role"].id not in roles:
                roles.append(args["role"].id); set_list_cfg(ctx, "ticket.support_roles", roles)
            await send_card(ctx, "✅ Support role", args["role"].mention)
            return True
        if name == "remove" and args.get("role"):
            set_list_cfg(ctx, "ticket.support_roles", [x for x in roles if x != args["role"].id])
            await send_card(ctx, "✅ Removed", args["role"].mention)
            return True
        if name == "list":
            await send_card(ctx, "🎫 Support roles", "\n".join("<@&" + str(x) + ">" for x in roles) or "None")
            return True
    if name == "panelsend":
        ch = args.get("channel") or ctx.channel
        view = TicketView(ctx.bot); customise_view(view)
        cats = list_cfg(ctx, "ticket.categories") or ["General Support"]
        await ch.send(view=Card("🎫 Support Tickets", "Click the button to open a ticket.\nCategories: " + ", ".join(cats),
                                footer="Blight", extra_items=[ui.ActionRow(view.children[0])]))
        await send_card(ctx, "✅ Panel sent", ch.mention)
        return True
    if name == "open":
        await create_ticket(ctx.bot, ctx.guild, ctx.author, args.get("text") or "General Support", ctx=ctx)
        return True
    if name in ("setup", "reset", "config", "enable", "disable"):
        return await _cfg_fallback(ctx, group, name, args)
    # in-ticket actions
    owner_id = db.cfg(gid, "ticket.owner." + str(ctx.channel.id))
    if name == "list":
        rows = [(i, d) for i, d, _t in db.items("guild", gid, "ticket", 50) if d.get("status") == "open"]
        await send_card(ctx, "🎫 Open tickets", "\n".join("#" + str(i) + " <#" + str(d.get("channel")) + "> <@" + str(d.get("user")) + ">" for i, d in rows) or "None")
        return True
    if name == "stats":
        rows = db.items("guild", gid, "ticket", 500)
        open_n = sum(1 for _i, d, _t in rows if d.get("status") == "open")
        await send_card(ctx, "🎫 Ticket stats", "", [("Total", len(rows)), ("Open", open_n), ("Closed", len(rows) - open_n)])
        return True
    if not owner_id:
        await send_card(ctx, "🎫 Tickets", "Use this inside a ticket channel.")
        return True
    if name == "claim":
        db.set_cfg(gid, "ticket.claim." + str(ctx.channel.id), ctx.author.id)
        await send_card(ctx, "✅ Claimed", ctx.author.mention + " claimed this ticket.")
        return True
    if name == "close":
        transcript = await _transcript(ctx.channel)
        owner = ctx.guild.get_member(owner_id)
        if owner and transcript:
            try:
                await owner.send("Your ticket in " + ctx.guild.name + " was closed. " + (args.get("text") or ""),
                                 file=discord.File(io.BytesIO(transcript.encode()), filename="transcript.html"))
            except Exception:
                pass
        iid = db.cfg(gid, "ticket.id." + str(ctx.channel.id))
        for i, d, _t in db.items("guild", gid, "ticket", 200):
            if i == iid:
                d["status"] = "closed"; db.update_item(i, d)
        db.delete("guild", gid, "ticket.open." + str(owner_id))
        await send_card(ctx, "🎫 Closing", "Ticket closing in 5 seconds. Transcript sent to the owner.")
        await asyncio.sleep(5)
        await ctx.channel.delete(reason="ticket closed")
        return True
    if name == "rename":
        await ctx.channel.edit(name=(args.get("text") or "ticket")[:100])
        await send_card(ctx, "✅ Renamed", ctx.channel.mention)
        return True
    if name == "transfer":
        db.set_cfg(gid, "ticket.claim." + str(ctx.channel.id), args["user"].id)
        await send_card(ctx, "✅ Transferred", args["user"].mention)
        return True
    if name in ("adduser", "removeuser"):
        await ctx.channel.set_permissions(args["user"], view_channel=True if name == "adduser" else None,
                                          send_messages=True if name == "adduser" else None)
        await send_card(ctx, "✅ Ticket user", args["user"].mention + " " + name + " done.")
        return True
    if name == "transcript":
        transcript = await _transcript(ctx.channel)
        await send_card(ctx, "🎫 Transcript", "HTML transcript attached.",
                        file=discord.File(io.BytesIO(transcript.encode()), filename="transcript.html"))
        return True
    if name == "priority":
        db.set_cfg(gid, "ticket.priority." + str(ctx.channel.id), args.get("text") or "normal")
        await send_card(ctx, "🎫 Priority", args.get("text") or "normal")
        return True
    if name == "note":
        iid = db.cfg(gid, "ticket.id." + str(ctx.channel.id))
        for i, d, _t in db.items("guild", gid, "ticket", 200):
            if i == iid:
                d.setdefault("notes", []).append(args.get("text") or "")
                db.update_item(i, d)
        await send_card(ctx, "📝 Note added", (args.get("text") or "")[:200])
        return True
    return False

async def _transcript(channel):
    rows = []
    async for msg in channel.history(limit=500, oldest_first=True):
        content = msg.content.replace("<", "&lt;").replace(">", "&gt;")
        rows.append("<div><b>" + str(msg.author).replace("<", "&lt;") + "</b> <small>" +
                    msg.created_at.strftime("%Y-%m-%d %H:%M") + "</small><p>" + content + "</p></div>")
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>Ticket transcript</title>"
            "<style>body{background:#0a0a0c;color:#e8e8ea;font-family:sans-serif;padding:24px}div{border-bottom:1px solid #26262c;padding:8px 0}</style>"
            "</head><body><h1>#" + channel.name + "</h1>" + "".join(rows) + "</body></html>")

# ---------------- Automation / Autopost / Selfrole ----------------
@category_handler("Automation")
async def automation_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if group in ("autorespond", "autoreact"):
        key = group + ".map"
        mapping = db.cfg(gid, key, {}) or {}
        if name == "add":
            trigger = (args.get("text") or "").lower()
            mapping[trigger] = args.get("text2") or ""
            db.set_cfg(gid, key, mapping)
            db.set_cfg(gid, group + ".enabled", True)
            await send_card(ctx, "⚙️ " + group.title(), "Trigger **" + trigger + "** saved.")
            return True
        if name == "remove":
            mapping.pop((args.get("text") or "").lower(), None)
            db.set_cfg(gid, key, mapping)
            await send_card(ctx, "✅ Removed", args.get("text") or "")
            return True
        if name == "list":
            await send_card(ctx, "⚙️ " + group.title(), "\n".join("`" + k + "` → " + str(v)[:60] for k, v in list(mapping.items())[:20]) or "None")
            return True
        if name == "clear":
            db.set_cfg(gid, key, {})
            await send_card(ctx, "🧹 Cleared", group.title() + " cleared.")
            return True
    if group == "sticky":
        if name == "set":
            db.set_cfg(gid, "sticky." + str(ctx.channel.id), args.get("text") or "")
            msg = await ctx.channel.send(swap("📌 " + (args.get("text") or "")))
            db.set_cfg(gid, "sticky.msg." + str(ctx.channel.id), msg.id)
            await send_card(ctx, "📌 Sticky set", "It will stay at the bottom of " + ctx.channel.mention)
            return True
        if name == "remove":
            db.delete("guild", gid, "sticky." + str(ctx.channel.id))
            await send_card(ctx, "✅ Sticky removed", ctx.channel.mention)
            return True
        if name == "list":
            data = db.all_prefix("guild", gid, "sticky.")
            chans = [k.split(".")[1] for k in data if not k.startswith("sticky.msg.")]
            await send_card(ctx, "📌 Sticky channels", "\n".join("<#" + c + ">" for c in chans) or "None")
            return True
    return await _cfg_fallback(ctx, group, name, args)

@category_handler("Autopost")
async def autopost_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    images = list_cfg(ctx, "autopost.images")
    if name == "interval":
        db.set_cfg(gid, "autopost.interval", max(45, args.get("amount") or 3600))
        await send_card(ctx, "📢 Interval", humanize(db.cfg(gid, "autopost.interval")) + " (minimum 45s)")
        return True
    if name == "add":
        url = args.get("text") or ""
        from core.utils import safe_url
        if not safe_url(url):
            await send_card(ctx, "⚠️ Autopost", "Give a public http(s) image URL.")
            return True
        images.append(url); set_list_cfg(ctx, "autopost.images", images)
        await send_card(ctx, "✅ Image added", str(len(images)) + " images in rotation.")
        return True
    if name == "remove":
        idx = (args.get("amount") or 1) - 1
        if 0 <= idx < len(images):
            images.pop(idx); set_list_cfg(ctx, "autopost.images", images)
        await send_card(ctx, "✅ Removed", str(len(images)) + " left.")
        return True
    if name == "list":
        await send_card(ctx, "📢 Autopost images", "\n".join(str(i + 1) + ". " + u[:80] for i, u in enumerate(images[:15])) or "None")
        return True
    if name == "clear":
        set_list_cfg(ctx, "autopost.images", [])
        await send_card(ctx, "🧹 Cleared", "Autopost images cleared.")
        return True
    if name == "post":
        if not images:
            await send_card(ctx, "📢 Autopost", "Add an image first.")
            return True
        ch_id = db.cfg(gid, "autopost.channel")
        ch = ctx.guild.get_channel(ch_id) if ch_id else ctx.channel
        idx = int(db.count("guild", gid, "autopost.idx")) % len(images)
        db.incr("guild", gid, "autopost.idx", 1)
        await ch.send(images[idx])
        await send_card(ctx, "✅ Posted", ch.mention)
        return True
    return await _cfg_fallback(ctx, group, name, args)

class SelfroleView(ui.View):
    def __init__(self, bot, roles):
        super().__init__(timeout=None)
        self.bot = bot
        for rid, label in roles[:25]:
            btn = ui.Button(label=label[:80] or "Role", style=discord.ButtonStyle.secondary, custom_id="blight_selfrole_" + str(rid))
            btn.callback = self._make(rid)
            self.add_item(btn)

    def _make(self, rid):
        async def callback(interaction):
            role = interaction.guild.get_role(rid)
            if not role:
                await interaction.response.send_message("That role no longer exists.", ephemeral=True)
                return
            if role in interaction.user.roles:
                await interaction.user.remove_roles(role)
                await interaction.response.send_message("Removed " + role.mention, ephemeral=True)
            else:
                await interaction.user.add_roles(role)
                await interaction.response.send_message("Added " + role.mention, ephemeral=True)
        return callback

@category_handler("Selfrole")
async def selfrole_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    roles = db.cfg(gid, "selfrole.roles", {}) or {}
    if name == "add" and args.get("role"):
        roles[str(args["role"].id)] = args.get("text") or args["role"].name
        db.set_cfg(gid, "selfrole.roles", roles)
        db.set_cfg(gid, "selfrole.enabled", True)
        await send_card(ctx, "🎭 Selfrole added", args["role"].mention)
        return True
    if name == "remove" and args.get("role"):
        roles.pop(str(args["role"].id), None)
        db.set_cfg(gid, "selfrole.roles", roles)
        await send_card(ctx, "✅ Removed", args["role"].mention)
        return True
    if name == "list":
        await send_card(ctx, "🎭 Selfroles", "\n".join("<@&" + rid + "> — " + label for rid, label in roles.items()) or "None")
        return True
    if name == "panel":
        ch = args.get("channel") or ctx.channel
        view = SelfroleView(ctx.bot, [(int(k), v) for k, v in roles.items()])
        customise_view(view)
        rows = []
        items = list(view.children)
        for i in range(0, len(items), 5):
            rows.append(ui.ActionRow(*items[i:i + 5]))
        await ch.send(view=Card("🎭 Pick your roles", "Click a button to toggle a role.", footer="Blight", extra_items=rows))
        await send_card(ctx, "✅ Panel sent", ch.mention)
        return True
    if name == "clear":
        db.set_cfg(gid, "selfrole.roles", {})
        await send_card(ctx, "🧹 Cleared", "Selfroles cleared.")
        return True
    if name == "max":
        db.set_cfg(gid, "selfrole.max", max(0, args.get("amount") or 0))
        await send_card(ctx, "🎭 Max selfroles", str(args.get("amount")))
        return True
    if name == "mode":
        db.set_cfg(gid, "selfrole.mode", args.get("text") or "button")
        await send_card(ctx, "🎭 Mode", args.get("text") or "button")
        return True
    return await _cfg_fallback(ctx, group, name, args)

# ---------------- Tracking / LiveLeaderboard ----------------
@category_handler("Tracking")
async def tracking_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    target = _member(ctx, args.get("user"))
    if group == "leaderboard" or name in ("leaderboard",):
        kind = name
        prefix = {"invites": "invites.", "messages": "messages.", "dailymessages": "messages_day.",
                  "weeklymessages": "messages_week.", "voice": "voice.", "dailyvoice": "voice_day.",
                  "weeklyvoice": "voice_week.", "votes": "votes."}.get(kind, "messages.")
        rows = _top_prefix(db, gid, prefix, 10)
        lines = []
        for i, (key, n) in enumerate(rows, 1):
            uid = key.split(".", 1)[1]
            val = humanize(n) if "voice" in prefix else str(int(n))
            lines.append(str(i) + ". <@" + uid + "> — " + val)
        await send_card(ctx, "🏆 " + kind.title() + " leaderboard", "\n".join(lines) or "No data yet.")
        return True
    if name == "invites":
        await send_card(ctx, "📊 Invites", target.mention + " has **" + str(int(db.count("guild", gid, "invites." + str(target.id)))) + "** invites.")
        return True
    if name == "inviter":
        inviter = db.cfg(gid, "invitedby." + str(target.id))
        await send_card(ctx, "📊 Inviter", target.mention + " was invited by " + ("<@" + str(inviter) + ">" if inviter else "unknown") + ".")
        return True
    if name == "invited":
        data = db.all_prefix("guild", gid, "invitedby.")
        members = [k.split(".", 1)[1] for k, v in data.items() if v == target.id]
        await send_card(ctx, "📊 Invited members", "\n".join("<@" + m + ">" for m in members[:30]) or "None")
        return True
    if name == "inviteinfo":
        code = (args.get("text") or "").strip().split("/")[-1]
        try:
            invite = await ctx.bot.fetch_invite(code)
            await send_card(ctx, "📊 Invite", "", [("Code", invite.code), ("Server", str(invite.guild)),
                                                   ("Uses", invite.uses), ("Inviter", str(invite.inviter))])
        except Exception:
            await send_card(ctx, "⚠️ Invite", "Invite not found.")
        return True
    if name in ("addinvites", "removeinvites", "addmessages", "removemessages", "addvoicetime", "reducevoicetime"):
        prefix = {"addinvites": "invites.", "removeinvites": "invites.", "addmessages": "messages.",
                  "removemessages": "messages.", "addvoicetime": "voice.", "reducevoicetime": "voice."}[name]
        amount = (args.get("amount") or 0) * (60 if "voice" in prefix else 1)
        if name.startswith(("remove", "reduce")):
            amount = -amount
        key = prefix + str(target.id)
        db.set_count("guild", gid, key, max(0, db.count("guild", gid, key) + amount))
        await send_card(ctx, "📊 Updated", target.mention + " " + prefix.rstrip(".") + ": " + str(int(db.count("guild", gid, key))))
        return True
    if name in ("clearinvites", "clearmessages", "clearvoicetime"):
        prefix = {"clearinvites": "invites.", "clearmessages": "messages.", "clearvoicetime": "voice."}[name]
        db.set_count("guild", gid, prefix + str(target.id), 0)
        await send_card(ctx, "🧹 Cleared", target.mention)
        return True
    if name in ("resetinvites", "resetmessages", "resetvoice"):
        prefix = {"resetinvites": "invites.", "resetmessages": "messages.", "resetvoice": "voice."}[name]
        _clear_prefix(db, gid, prefix)
        await send_card(ctx, "🧹 Reset", name + " done.")
        return True
    if name == "messages":
        await send_card(ctx, "💬 Messages", target.mention + " sent **" + str(int(db.count("guild", gid, "messages." + str(target.id)))) + "** messages.")
        return True
    if name == "vc":
        await send_card(ctx, "🔊 Voice time", target.mention + " spent **" + humanize(db.count("guild", gid, "voice." + str(target.id))) + "** in voice.")
        return True
    if name in ("dailyvoice", "weeklyvoice"):
        prefix = "voice_day." if name == "dailyvoice" else "voice_week."
        await send_card(ctx, "🔊 Voice time", target.mention + ": **" + humanize(db.count("guild", gid, prefix + str(target.id))) + "**")
        return True
    if name == "trackingsetup":
        db.set_cfg(gid, "tracking.enabled", True)
        await send_card(ctx, "📊 Tracking ready", "Invites, messages and voice time are being tracked.")
        return True
    if name == "trackingconfig":
        await send_card(ctx, "📊 Tracking", "Enabled: **" + str(bool(db.cfg(gid, "tracking.enabled", True))) + "**")
        return True
    if name == "setresettime":
        db.set_cfg(gid, "tracking.reset_time", args.get("text") or "00:00")
        await send_card(ctx, "⏰ Reset time", args.get("text") or "00:00")
        return True
    return False

@category_handler("LiveLeaderboard")
async def live_lb_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if name == "type":
        val = (args.get("text") or "messages").lower()
        if val not in ("messages", "voice", "invites"):
            await send_card(ctx, "⚠️ Type", "Choose messages, voice or invites.")
            return True
        db.set_cfg(gid, "liveleaderboard.type", val)
        await send_card(ctx, "🏆 Type set", val)
        return True
    if name == "refresh":
        await refresh_live_leaderboard(ctx.bot, ctx.guild)
        await send_card(ctx, "🏆 Refreshed", "Live leaderboard updated.")
        return True
    if name == "setup":
        ch = args.get("channel") or ctx.channel
        db.set_cfg(gid, "liveleaderboard.enabled", True)
        db.set_cfg(gid, "liveleaderboard.channel", ch.id)
        msg = await ch.send(view=Card("🏆 Live Leaderboard", "Updating...", footer="Blight"))
        db.set_cfg(gid, "liveleaderboard.message", msg.id)
        await refresh_live_leaderboard(ctx.bot, ctx.guild)
        await send_card(ctx, "🏆 Live leaderboard ready", ch.mention)
        return True
    return await _cfg_fallback(ctx, group, name, args)

async def refresh_live_leaderboard(bot, guild):
    if not guild:
        return
    db = bot.db
    if not db.cfg(guild.id, "liveleaderboard.enabled"):
        return
    ch = guild.get_channel(db.cfg(guild.id, "liveleaderboard.channel") or 0)
    if not ch:
        return
    kind = db.cfg(guild.id, "liveleaderboard.type", "messages")
    prefix = {"messages": "messages.", "voice": "voice.", "invites": "invites."}.get(kind, "messages.")
    rows = _top_prefix(db, guild.id, prefix, 10)
    lines = []
    for i, (key, n) in enumerate(rows, 1):
        uid = key.split(".", 1)[1]
        val = humanize(n) if kind == "voice" else str(int(n))
        lines.append(str(i) + ". <@" + uid + "> — " + val)
    card = Card("🏆 Live Leaderboard", "\n".join(lines) or "No data yet.",
                [("Type", kind), ("Updated", "<t:" + str(int(time.time())) + ":R>")], footer="Blight")
    msg_id = db.cfg(guild.id, "liveleaderboard.message")
    try:
        msg = await ch.fetch_message(msg_id) if msg_id else None
    except Exception:
        msg = None
    if msg:
        await msg.edit(view=card)
    else:
        msg = await ch.send(view=card)
        db.set_cfg(guild.id, "liveleaderboard.message", msg.id)
