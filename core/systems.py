import asyncio, random, re, time
from collections import defaultdict, deque
import discord
from discord.ext import commands, tasks
from core.utils import swap, clean_template, is_extra_owner, humanize
from core.handlers_systems import level_from_xp, refresh_live_leaderboard, GiveawayView, TicketView, ApplyView

class Systems(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db
        self.spam = defaultdict(deque)
        self.xp_cooldown = {}
        self.voice_join = {}
        self.invite_cache = {}
        self.antinuke_hits = defaultdict(deque)
        self.join_times = defaultdict(deque)

    async def cog_load(self):
        self.background.start()
        # persistent views
        try:
            self.bot.add_view(TicketView(self.bot))
            self.bot.add_view(ApplyView(self.bot))
        except Exception:
            pass

    def cog_unload(self):
        self.background.cancel()

    def cfg(self, gid, key, default=None):
        return self.db.cfg(gid, key, default)

    async def log(self, guild, kind, text):
        if not guild or not self.cfg(guild.id, "logging.enabled"):
            return
        ch_id = self.cfg(guild.id, "logging." + kind) or self.cfg(guild.id, "logging.channel")
        ch = guild.get_channel(ch_id) if ch_id else None
        if ch:
            try:
                await ch.send(swap(text)[:1900], allowed_mentions=discord.AllowedMentions.none())
            except Exception:
                pass

    # ---------- background ----------
    @tasks.loop(seconds=30)
    async def background(self):
        now = time.time()
        # reminders / timers
        for iid, scope, sid, data, _t in self.db.all_items("reminder"):
            if data.get("at", 0) <= now:
                self.db.delete_item(iid)
                channel = self.bot.get_channel(data.get("channel") or 0)
                if channel:
                    try:
                        await channel.send(swap("⏰ <@" + str(sid) + "> " + data.get("text", "Reminder")),
                                           allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))
                    except Exception:
                        pass
                else:
                    user = self.bot.get_user(int(sid)) if str(sid).isdigit() else None
                    if user:
                        try:
                            await user.send(swap("⏰ " + data.get("text", "Reminder")))
                        except Exception:
                            pass
        # giveaways end
        for iid, scope, sid, data, _t in self.db.all_items("giveaway"):
            if not data.get("ended") and data.get("ends", 0) <= now:
                data["ended"] = True
                entries = data.get("entries", [])
                guild = self.bot.get_guild(int(sid)) if str(sid).isdigit() else None
                channel = guild.get_channel(data.get("channel")) if guild else None
                if entries:
                    winners = random.sample(entries, min(len(entries), data.get("winners", 1)))
                    data["winner_ids"] = winners
                    if channel:
                        await channel.send(swap("🎉 Congratulations " + " ".join("<@" + str(w) + ">" for w in winners) +
                                                " — you won **" + data.get("prize", "") + "**!"))
                elif channel:
                    await channel.send(swap("🎁 Giveaway ended with no entries: **" + data.get("prize", "") + "**"))
                self.db.update_item(iid, data)
        # tempbans
        for iid, scope, sid, data, _t in self.db.all_items("tempban"):
            if data.get("until", 0) <= now:
                self.db.delete_item(iid)
                guild = self.bot.get_guild(int(sid)) if str(sid).isdigit() else None
                if guild:
                    try:
                        await guild.unban(discord.Object(id=data["user_id"]), reason="tempban expired")
                    except Exception:
                        pass
        # autopost + live leaderboard per guild (cheap checks)
        for guild in self.bot.guilds:
            if self.cfg(guild.id, "autopost.enabled"):
                interval = self.cfg(guild.id, "autopost.interval", 3600)
                last = self.cfg(guild.id, "autopost.last", 0)
                images = self.cfg(guild.id, "autopost.images", []) or []
                if images and now - last >= interval:
                    ch = guild.get_channel(self.cfg(guild.id, "autopost.channel") or 0)
                    if ch:
                        idx = int(self.db.count("guild", guild.id, "autopost.idx")) % len(images)
                        self.db.incr("guild", guild.id, "autopost.idx", 1)
                        self.db.set_cfg(guild.id, "autopost.last", now)
                        try:
                            await ch.send(images[idx])
                        except Exception:
                            pass
            if self.cfg(guild.id, "liveleaderboard.enabled"):
                last = self.cfg(guild.id, "liveleaderboard.last", 0)
                if now - last >= 300:
                    self.db.set_cfg(guild.id, "liveleaderboard.last", now)
                    try:
                        await refresh_live_leaderboard(self.bot, guild)
                    except Exception:
                        pass

    @background.before_loop
    async def before_background(self):
        await self.bot.wait_until_ready()
        for guild in self.bot.guilds:
            try:
                invites = await guild.invites()
                self.invite_cache[guild.id] = {i.code: i.uses for i in invites}
            except Exception:
                pass

    # ---------- messages: automod, xp, tracking, automation, afk, sticky ----------
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return
        guild, gid = message.guild, message.guild.id
        self.db.set_cfg(gid, "lastseen." + str(message.author.id), time.time())
        self.db.incr("guild", gid, "messages." + str(message.author.id), 1)
        self.db.incr("guild", gid, "messages_day." + str(message.author.id), 1)
        self.db.incr("guild", gid, "messages_week." + str(message.author.id), 1)
        # AFK mention reply
        for user in message.mentions[:3]:
            afk = self.db.user(user.id, "afk")
            if afk:
                try:
                    await message.channel.send(swap("💤 " + user.display_name + " is AFK: " + afk.get("reason", "AFK") +
                                                    " (" + humanize(time.time() - afk.get("since", time.time())) + ")"),
                                               delete_after=10)
                except Exception:
                    pass
        if self.db.user(message.author.id, "afk"):
            self.db.delete("user", message.author.id, "afk")
            try:
                await message.channel.send(swap("👋 Welcome back " + message.author.mention), delete_after=8)
            except Exception:
                pass
        # automod
        if not message.author.guild_permissions.administrator:
            violated = await self._automod(message)
            if violated:
                return
        # automation
        content_lower = message.content.lower()
        if self.cfg(gid, "autorespond.enabled"):
            mapping = self.cfg(gid, "autorespond.map", {}) or {}
            for trigger, response in mapping.items():
                if trigger and trigger in content_lower:
                    try:
                        await message.channel.send(swap(str(response))[:1900],
                                                   allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))
                    except Exception:
                        pass
                    break
        if self.cfg(gid, "autoreact.enabled"):
            mapping = self.cfg(gid, "autoreact.map", {}) or {}
            for trigger, emoji in mapping.items():
                if trigger and trigger in content_lower:
                    try:
                        await message.add_reaction(str(emoji).strip())
                    except Exception:
                        pass
                    break
        # leveling
        if self.cfg(gid, "leveling.enabled"):
            ignored = self.cfg(gid, "leveling.ignored", []) or []
            cooldown = self.cfg(gid, "leveling.cooldown", 60)
            key = (gid, message.author.id)
            if message.channel.id not in ignored and time.time() - self.xp_cooldown.get(key, 0) >= cooldown:
                self.xp_cooldown[key] = time.time()
                gain = int(random.randint(15, 25) * (self.cfg(gid, "leveling.multiplier", 1) or 1))
                old = self.db.count("guild", gid, "xp." + str(message.author.id))
                new = self.db.incr("guild", gid, "xp." + str(message.author.id), gain)
                old_lvl, _c, _n = level_from_xp(old)
                new_lvl, _c2, _n2 = level_from_xp(new)
                if new_lvl > old_lvl:
                    rewards = self.cfg(gid, "leveling.rewards", {}) or {}
                    role_id = rewards.get(str(new_lvl))
                    if role_id:
                        role = guild.get_role(role_id)
                        if role:
                            try:
                                await message.author.add_roles(role)
                            except Exception:
                                pass
                    ch_id = self.cfg(gid, "leveling.channel")
                    ch = guild.get_channel(ch_id) if ch_id else message.channel
                    template = self.cfg(gid, "leveling.message") or "🎉 {user} reached level {level}!"
                    text = clean_template(template, message.author, guild).replace("{level}", str(new_lvl))
                    try:
                        await ch.send(swap(text), allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))
                    except Exception:
                        pass
        # sticky repost (throttled by message count)
        sticky = self.cfg(gid, "sticky." + str(message.channel.id))
        if sticky:
            count_key = "sticky.count." + str(message.channel.id)
            n = self.db.incr("guild", gid, count_key, 1)
            if n >= 5:
                self.db.set_count("guild", gid, count_key, 0)
                old_id = self.cfg(gid, "sticky.msg." + str(message.channel.id))
                if old_id:
                    try:
                        old = await message.channel.fetch_message(old_id)
                        await old.delete()
                    except Exception:
                        pass
                try:
                    msg = await message.channel.send(swap("📌 " + sticky))
                    self.db.set_cfg(gid, "sticky.msg." + str(message.channel.id), msg.id)
                except Exception:
                    pass

    async def _automod(self, message):
        guild, gid = message.guild, message.guild.id
        whitelist = self.cfg(gid, "automod.whitelist", []) or []
        if message.channel.id in whitelist:
            return False
        content = message.content
        reason = None
        if self.cfg(gid, "antispam.enabled"):
            limit = self.cfg(gid, "antispam.limit", 5)
            window = self.cfg(gid, "antispam.window", 5)
            dq = self.spam[(gid, message.author.id)]
            now = time.time()
            dq.append(now)
            while dq and now - dq[0] > window:
                dq.popleft()
            if len(dq) > limit:
                reason = "spam"
        if not reason and self.cfg(gid, "antilink.enabled"):
            urls = re.findall(r"https?://([^\s/]+)", content.lower())
            allowed = self.cfg(gid, "antilink.allowed", []) or []
            for host in urls:
                if not any(host == a or host.endswith("." + a) for a in allowed):
                    reason = "links are not allowed"
                    break
            if not reason and self.cfg(gid, "antilink.invites", True) and re.search(r"(discord\.gg/|discord\.com/invite/)", content.lower()):
                reason = "invite links are not allowed"
        if not reason and self.cfg(gid, "badwords.enabled"):
            words = self.cfg(gid, "badwords.list", []) or []
            lowered = content.lower()
            if any(re.search(r"\b" + re.escape(w) + r"\b", lowered) for w in words if w):
                reason = "bad word"
        if not reason and self.cfg(gid, "anticaps.enabled") and len(content) >= 10:
            letters = [c for c in content if c.isalpha()]
            if letters:
                pct = 100 * sum(1 for c in letters if c.isupper()) / len(letters)
                if pct >= self.cfg(gid, "anticaps.percent", 70):
                    reason = "too many caps"
        if not reason and self.cfg(gid, "antimention.enabled"):
            if len(message.mentions) + len(message.role_mentions) > self.cfg(gid, "antimention.limit", 5) or message.mention_everyone:
                reason = "mass mention"
        if not reason:
            return False
        try:
            await message.delete()
        except Exception:
            pass
        strikes = self.db.incr("guild", gid, "strikes." + str(message.author.id), 1)
        punishment = self.cfg(gid, "automod.punishment", "delete")
        try:
            await message.channel.send(swap("⚠️ " + message.author.mention + " — " + reason +
                                            " (strike " + str(int(strikes)) + ")"), delete_after=8)
        except Exception:
            pass
        try:
            if punishment == "timeout" or strikes >= 3:
                from datetime import timedelta
                await message.author.timeout(timedelta(minutes=10), reason="automod: " + reason)
            elif punishment == "kick":
                await message.author.kick(reason="automod: " + reason)
            elif punishment == "ban":
                await guild.ban(message.author, reason="automod: " + reason)
            elif punishment == "warn":
                self.db.add_item("guild", gid, "warning", {"user_id": message.author.id, "reason": "automod: " + reason, "mod": "Blight"})
        except Exception:
            pass
        log_id = self.cfg(gid, "automod.log_channel")
        if log_id:
            ch = guild.get_channel(log_id)
            if ch:
                try:
                    await ch.send(swap("🤖 Automod: " + str(message.author) + " — " + reason + " in " + message.channel.mention))
                except Exception:
                    pass
        return True

    # ---------- member join/leave ----------
    @commands.Cog.listener()
    async def on_member_join(self, member):
        guild, gid = member.guild, member.guild.id
        await self.log(guild, "member", "👋 " + str(member) + " joined (" + str(guild.member_count) + " members)")
        # antiraid
        if self.cfg(gid, "antiraid.enabled"):
            now = time.time()
            dq = self.join_times[gid]
            dq.append(now)
            while dq and now - dq[0] > 60:
                dq.popleft()
            min_age = self.cfg(gid, "antiraid.min_age_days", 0)
            age_days = (discord.utils.utcnow() - member.created_at).days
            raid = len(dq) > self.cfg(gid, "antiraid.join_limit", 10)
            young = min_age and age_days < min_age
            if raid or young:
                action = self.cfg(gid, "antiraid.action", "alert")
                try:
                    if action == "kick":
                        await member.kick(reason="antiraid")
                    elif action == "ban":
                        await guild.ban(member, reason="antiraid")
                except Exception:
                    pass
                await self.log(guild, "server", "🛡️ Antiraid: " + str(member) + " (" + ("raid" if raid else "young account") + ") action=" + action)
                if action in ("kick", "ban"):
                    return
        # invite tracking
        try:
            invites = await guild.invites()
            old = self.invite_cache.get(gid, {})
            for invite in invites:
                if invite.uses > old.get(invite.code, 0):
                    if invite.inviter:
                        self.db.incr("guild", gid, "invites." + str(invite.inviter.id), 1)
                        self.db.set_cfg(gid, "invitedby." + str(member.id), invite.inviter.id)
                    break
            self.invite_cache[gid] = {i.code: i.uses for i in invites}
        except Exception:
            pass
        # autoroles
        role_ids = list(self.cfg(gid, "autorole.roles", []) or [])
        greet_role = self.cfg(gid, "greet.autorole")
        if greet_role:
            role_ids.append(greet_role)
        roles = [guild.get_role(r) for r in role_ids]
        roles = [r for r in roles if r]
        if roles:
            try:
                await member.add_roles(*roles)
            except Exception:
                pass
        # greet
        if self.cfg(gid, "greet.enabled"):
            ch = guild.get_channel(self.cfg(gid, "greet.channel") or 0)
            if ch:
                template = self.cfg(gid, "greet.message") or "👋 Welcome {user} to {server}! You are member #{membercount}."
                try:
                    await ch.send(swap(clean_template(template, member, guild)),
                                  allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))
                except Exception:
                    pass
            if self.cfg(gid, "greet.dm"):
                try:
                    await member.send(swap(clean_template(self.cfg(gid, "greet.dm_message") or "Welcome to {server}!", member, guild)))
                except Exception:
                    pass

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        guild, gid = member.guild, member.guild.id
        await self.log(guild, "member", "👋 " + str(member) + " left")
        inviter = self.cfg(gid, "invitedby." + str(member.id))
        if inviter:
            key = "invites." + str(inviter)
            self.db.set_count("guild", gid, key, max(0, self.db.count("guild", gid, key) - 1))
        if self.cfg(gid, "farewell.enabled"):
            ch = guild.get_channel(self.cfg(gid, "farewell.channel") or 0)
            if ch:
                template = self.cfg(gid, "farewell.message") or "{username} left {server}."
                try:
                    await ch.send(swap(clean_template(template, member, guild)),
                                  allowed_mentions=discord.AllowedMentions(users=True, roles=False, everyone=False))
                except Exception:
                    pass

    # ---------- logging + snipe ----------
    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if not message.guild or message.author.bot:
            return
        self.db.set_cfg(message.guild.id, "snipe." + str(message.channel.id) + ".snipe",
                        {"author": str(message.author), "content": message.content[:500]})
        if message.mentions and not message.author.bot:
            self.db.set_cfg(message.guild.id, "snipe." + str(message.channel.id) + ".ghostping",
                            {"author": str(message.author), "content": message.content[:500]})
        if message.channel.id in (self.cfg(message.guild.id, "logging.ignored", []) or []):
            return
        await self.log(message.guild, "message", "🗑️ Deleted in " + message.channel.mention + " by " +
                       str(message.author) + ": " + message.content[:300])

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        if not before.guild or before.author.bot or before.content == after.content:
            return
        self.db.set_cfg(before.guild.id, "snipe." + str(before.channel.id) + ".editsnipe",
                        {"author": str(before.author), "content": before.content[:500]})
        await self.log(before.guild, "message", "✏️ Edited in " + before.channel.mention + " by " + str(before.author) +
                       "\nBefore: " + before.content[:200] + "\nAfter: " + after.content[:200])

    @commands.Cog.listener()
    async def on_member_ban(self, guild, user):
        await self.log(guild, "moderation", "🔨 Banned: " + str(user))

    @commands.Cog.listener()
    async def on_member_unban(self, guild, user):
        await self.log(guild, "moderation", "✅ Unbanned: " + str(user))

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        await self.log(channel.guild, "server", "📢 Channel created: " + channel.name)
        await self._antinuke_check(channel.guild, "channel create")

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        await self.log(channel.guild, "server", "🗑️ Channel deleted: " + channel.name)
        await self._antinuke_check(channel.guild, "channel delete")

    @commands.Cog.listener()
    async def on_guild_role_create(self, role):
        await self.log(role.guild, "server", "🎭 Role created: " + role.name)

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        await self.log(role.guild, "server", "🗑️ Role deleted: " + role.name)
        await self._antinuke_check(role.guild, "role delete")

    @commands.Cog.listener()
    async def on_webhooks_update(self, channel):
        await self.log(channel.guild, "server", "🔗 Webhooks updated in " + channel.mention)
        await self._antinuke_check(channel.guild, "webhook change")

    async def _antinuke_check(self, guild, action):
        if not self.cfg(guild.id, "antinuke.enabled"):
            return
        await asyncio.sleep(1)
        try:
            async for entry in guild.audit_logs(limit=5):
                actor = entry.user
                if not actor or actor.id == self.bot.user.id or actor.id == guild.owner_id:
                    return
                if is_extra_owner(self.bot, guild, actor.id):
                    return
                whitelist = self.cfg(guild.id, "whitelist.users", []) or []
                whitelist_roles = self.cfg(guild.id, "whitelist.roles", []) or []
                member = guild.get_member(actor.id)
                if actor.id in whitelist:
                    return
                if member and any(r.id in whitelist_roles for r in member.roles):
                    return
                now = time.time()
                dq = self.antinuke_hits[(guild.id, actor.id)]
                dq.append(now)
                while dq and now - dq[0] > 60:
                    dq.popleft()
                threshold = self.cfg(guild.id, "antinuke.threshold", 3)
                alert_id = self.cfg(guild.id, "antinuke.log_channel")
                alert = guild.get_channel(alert_id) if alert_id else None
                if alert:
                    try:
                        await alert.send(swap("🛡️ Antinuke: " + str(actor) + " did " + action +
                                              " (" + str(len(dq)) + "/" + str(threshold) + ")"))
                    except Exception:
                        pass
                if len(dq) >= threshold and member:
                    punishment = self.cfg(guild.id, "antinuke.punishment", "ban")
                    try:
                        if punishment == "ban":
                            await guild.ban(member, reason="antinuke: " + action)
                        elif punishment == "kick":
                            await member.kick(reason="antinuke: " + action)
                        elif punishment == "strip":
                            roles = [r for r in member.roles if r != guild.default_role and r < guild.me.top_role]
                            await member.remove_roles(*roles, reason="antinuke")
                    except Exception:
                        pass
                    dq.clear()
                return
        except Exception:
            pass

    # ---------- voice: tracking + voicemaster ----------
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if member.bot:
            return
        guild, gid = member.guild, member.guild.id
        now = time.time()
        if before.channel and not after.channel or (before.channel and after.channel and before.channel != after.channel):
            joined = self.voice_join.pop((gid, member.id), None)
            if joined:
                seconds = int(now - joined)
                self.db.incr("guild", gid, "voice." + str(member.id), seconds)
                self.db.incr("guild", gid, "voice_day." + str(member.id), seconds)
                self.db.incr("guild", gid, "voice_week." + str(member.id), seconds)
            await self.log(guild, "voice", "🔊 " + str(member) + " left " + before.channel.name)
            # delete empty temp channel
            owner = self.cfg(gid, "voicemaster.owner." + str(before.channel.id))
            if owner and len(before.channel.members) == 0:
                try:
                    await before.channel.delete(reason="temp voice empty")
                except Exception:
                    pass
                self.db.delete("guild", gid, "voicemaster.owner." + str(before.channel.id))
        if after.channel and (not before.channel or before.channel != after.channel):
            self.voice_join[(gid, member.id)] = now
            await self.log(guild, "voice", "🔊 " + str(member) + " joined " + after.channel.name)
            join_id = self.cfg(gid, "voicemaster.join_channel")
            if self.cfg(gid, "voicemaster.enabled") and join_id and after.channel.id == join_id:
                cat = guild.get_channel(self.cfg(gid, "voicemaster.category") or 0) or after.channel.category
                try:
                    temp = await guild.create_voice_channel(member.display_name + "'s Channel", category=cat)
                    self.db.set_cfg(gid, "voicemaster.owner." + str(temp.id), member.id)
                    await member.move_to(temp)
                except Exception:
                    pass

async def setup(bot):
    await bot.add_cog(Systems(bot))
