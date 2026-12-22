import asyncio
from datetime import timedelta, timezone, datetime
import discord
from core.actions import category_handler, log_case, mod_log, _gid, _member, list_cfg, set_list_cfg
from core.utils import send_card, parse_duration, humanize

async def _dm(user, text):
    try:
        await user.send(text[:1900])
    except Exception:
        pass

@category_handler("Moderation")
async def moderation(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    guild = ctx.guild
    user = args.get("user")
    member = _member(ctx, user) if user else None
    reason = args.get("text") or "No reason provided"
    ch = args.get("channel") or ctx.channel
    role = args.get("role")
    amount = args.get("amount")

    if group == "role" or name in ("rolecreate", "roledelete"):
        if name in ("add",):
            await member.add_roles(role, reason=reason)
            await send_card(ctx, "✅ Role added", role.mention + " added to " + member.mention)
            return True
        if name == "remove":
            await member.remove_roles(role, reason=reason)
            await send_card(ctx, "✅ Role removed", role.mention + " removed from " + member.mention)
            return True
        if name in ("create", "rolecreate"):
            r = await guild.create_role(name=(args.get("text") or "new role")[:100])
            await send_card(ctx, "✅ Role created", r.mention)
            return True
        if name in ("delete", "roledelete"):
            await role.delete()
            await send_card(ctx, "🧹 Role deleted", role.name)
            return True
        if name == "rename":
            await role.edit(name=(args.get("text") or role.name)[:100])
            await send_card(ctx, "✅ Renamed", role.mention)
            return True
        if name == "color":
            hexval = (args.get("text") or "#ffffff").lstrip("#")
            await role.edit(colour=discord.Colour(int(hexval, 16)))
            await send_card(ctx, "🎨 Color set", role.mention + " is now #" + hexval)
            return True
        if name == "hoist":
            await role.edit(hoist=not role.hoist)
            await send_card(ctx, "✅ Hoist", role.mention + " hoist: " + str(role.hoist))
            return True
        if name == "mentionable":
            await role.edit(mentionable=not role.mentionable)
            await send_card(ctx, "✅ Mentionable", role.mention + ": " + str(role.mentionable))
            return True
        if name in ("giveall", "removeall"):
            done = 0
            for m in guild.members:
                if m.bot:
                    continue
                try:
                    if name == "giveall" and role not in m.roles:
                        await m.add_roles(role); done += 1
                    elif name == "removeall" and role in m.roles:
                        await m.remove_roles(role); done += 1
                except Exception:
                    pass
            await send_card(ctx, "✅ Done", "Updated **" + str(done) + "** members.")
            return True
    if group == "channel":
        if name == "create":
            c = await guild.create_text_channel((args.get("text") or "new-channel")[:100])
            await send_card(ctx, "✅ Channel created", c.mention)
            return True
        if name == "delete":
            await ch.delete()
            await send_card(ctx, "🧹 Channel deleted", ch.name)
            return True
        if name == "rename":
            await ch.edit(name=(args.get("text") or ch.name)[:100])
            await send_card(ctx, "✅ Renamed", ch.mention)
            return True
        if name == "topic":
            await ch.edit(topic=(args.get("text") or "")[:1024])
            await send_card(ctx, "✅ Topic set", ch.mention)
            return True
        if name == "clone":
            c = await ch.clone()
            await send_card(ctx, "✅ Channel copied", c.mention)
            return True
        if name == "move":
            await ch.edit(position=max(0, amount or 0))
            await send_card(ctx, "✅ Moved", ch.mention + " to position " + str(amount))
            return True
        if name == "category":
            c = await guild.create_category((args.get("text") or "Category")[:100])
            await send_card(ctx, "✅ Category created", c.name)
            return True
        if name == "nsfw":
            await ch.edit(nsfw=not getattr(ch, "nsfw", False))
            await send_card(ctx, "✅ NSFW", ch.mention + " nsfw: " + str(ch.nsfw))
            return True
        if name == "clear":
            deleted = await ch.purge(limit=100)
            await send_card(ctx, "🧹 Cleared", "Deleted **" + str(len(deleted)) + "** messages in " + ch.mention)
            return True
        if name == "slowmode":
            await ch.edit(slowmode_delay=max(0, min(21600, amount or 0)))
            await send_card(ctx, "🐌 Slowmode", ch.mention + " slowmode " + str(amount) + "s")
            return True
    if group == "list":
        if name == "boosters":
            items = [m.mention for m in guild.premium_subscribers]
        elif name == "bots":
            items = [m.mention for m in guild.members if m.bot]
        elif name == "bans":
            items = [str(b.user) + " (" + str(b.user.id) + ")" async for b in guild.bans(limit=50)]
        elif name == "roles":
            items = [r.mention + " — " + str(len(r.members)) for r in reversed(guild.roles[1:])]
        elif name == "inrole":
            items = [m.mention for m in role.members] if role else []
        elif name == "admins":
            items = [m.mention for m in guild.members if m.guild_permissions.administrator and not m.bot]
        elif name == "mods":
            items = [m.mention for m in guild.members if (m.guild_permissions.manage_messages or m.guild_permissions.kick_members) and not m.bot]
        elif name == "emojis":
            items = [str(e) + " " + e.name for e in guild.emojis]
        else:
            items = []
        await send_card(ctx, "📝 " + name.title(), "\n".join(items[:40]) or "None", [("Total", len(items))])
        return True
    if group == "autorole":
        roles = list_cfg(ctx, "autorole.roles")
        if name == "add" and role:
            if role.id not in roles:
                roles.append(role.id); set_list_cfg(ctx, "autorole.roles", roles)
            await send_card(ctx, "✅ Autorole", role.mention + " will be given on join.")
            return True
        if name == "remove" and role:
            roles = [x for x in roles if x != role.id]; set_list_cfg(ctx, "autorole.roles", roles)
            await send_card(ctx, "✅ Removed", role.mention)
            return True
        if name in ("list", "show"):
            await send_card(ctx, "🎭 Autoroles", "\n".join("<@&" + str(x) + ">" for x in roles) or "None")
            return True
        if name == "clear":
            set_list_cfg(ctx, "autorole.roles", [])
            await send_card(ctx, "🧹 Cleared", "Autoroles cleared.")
            return True

    # member actions
    if name == "kick":
        await _dm(member, "You were kicked from " + guild.name + ": " + reason)
        await member.kick(reason=reason)
        cid = log_case(ctx, "kick", member, reason)
        await mod_log(ctx, "👢 Kicked " + str(member) + " by " + str(ctx.author) + " — " + reason)
        await send_card(ctx, "👢 Kicked", member.mention + " kicked. Case #" + str(cid))
        return True
    if name in ("ban", "tempban", "softban"):
        days = amount if name == "tempban" else None
        await _dm(member, "You were banned from " + guild.name + ": " + reason)
        await guild.ban(member, reason=reason, delete_message_seconds=86400 if name == "softban" else 0)
        if name == "softban":
            await guild.unban(member, reason="softban")
        if days:
            db.add_item("guild", gid, "tempban", {"user_id": member.id, "until": datetime.now(timezone.utc).timestamp() + days * 86400})
        cid = log_case(ctx, name, member, reason)
        await mod_log(ctx, "🔨 " + name.title() + " " + str(member) + " by " + str(ctx.author) + " — " + reason)
        await send_card(ctx, "🔨 " + name.title(), member.mention + " done. Case #" + str(cid))
        return True
    if name == "unban":
        uid = int(re.sub(r"\D", "", args.get("text") or "0") or 0)
        user_obj = await ctx.bot.fetch_user(uid)
        await guild.unban(user_obj, reason=reason)
        await send_card(ctx, "✅ Unbanned", str(user_obj))
        return True
    if name == "massban":
        ids = [int(x) for x in re.findall(r"\d{15,20}", args.get("text") or "")]
        done = 0
        for uid in ids[:50]:
            try:
                await guild.ban(discord.Object(id=uid), reason="massban")
                done += 1
            except Exception:
                pass
        await send_card(ctx, "🔨 Massban", "Banned **" + str(done) + "** users.")
        return True
    if name == "mute":
        seconds = parse_duration(args.get("text")) or 600
        await member.timeout(timedelta(seconds=min(seconds, 2419200)), reason=reason)
        cid = log_case(ctx, "mute", member, humanize(seconds))
        await send_card(ctx, "🔇 Muted", member.mention + " timed out for " + humanize(seconds) + ". Case #" + str(cid))
        return True
    if name == "unmute":
        await member.timeout(None)
        await send_card(ctx, "🔊 Unmuted", member.mention)
        return True
    if name == "warn":
        cid = db.add_item("guild", gid, "warning", {"user_id": member.id, "reason": reason, "mod": str(ctx.author)})
        await _dm(member, "Warning in " + guild.name + ": " + reason)
        await send_card(ctx, "⚠️ Warned", member.mention + " — " + reason + " (warning #" + str(cid) + ")")
        return True
    if name == "warnings":
        target = member or ctx.author
        rows = [d for _i, d, _t in db.items("guild", gid, "warning", 200) if d.get("user_id") == target.id]
        await send_card(ctx, "⚠️ Warnings", target.mention + " has **" + str(len(rows)) + "** warnings",
                        [("Reasons", "\n".join("• " + r.get("reason", "") for r in rows[:10]) or "None")])
        return True
    if name == "clearwarns":
        for iid, d, _t in db.items("guild", gid, "warning", 500):
            if d.get("user_id") == member.id:
                db.delete_item(iid)
        await send_card(ctx, "🧹 Cleared", "Warnings cleared for " + member.mention)
        return True
    if name == "purge":
        deleted = await ctx.channel.purge(limit=max(1, min(500, amount or 10)))
        await send_card(ctx, "🧹 Purged", "Deleted **" + str(len(deleted)) + "** messages.")
        return True
    if name == "slowmode":
        await ch.edit(slowmode_delay=max(0, min(21600, amount or 0)))
        await send_card(ctx, "🐌 Slowmode", ch.mention + " " + str(amount) + "s")
        return True
    if name in ("lock", "unlock", "hide", "unhide"):
        everyone = guild.default_role
        if name == "lock":
            await ch.set_permissions(everyone, send_messages=False)
        elif name == "unlock":
            await ch.set_permissions(everyone, send_messages=None)
        elif name == "hide":
            await ch.set_permissions(everyone, view_channel=False)
        else:
            await ch.set_permissions(everyone, view_channel=None)
        await send_card(ctx, "🔒 Channel", ch.mention + " " + name + " done.")
        return True
    if name == "nickname":
        await member.edit(nick=(args.get("text") or "")[:32] or None)
        await send_card(ctx, "✅ Nickname", member.mention)
        return True
    if name in ("snipe", "editsnipe", "ghostping"):
        data = db.cfg(gid, "snipe." + str(ctx.channel.id) + "." + name)
        if not data:
            await send_card(ctx, "👁️ " + name.title(), "Nothing sniped in this channel yet.")
        else:
            await send_card(ctx, "👁️ " + name.title(), "", [("Author", data.get("author", "?")), ("Message", data.get("content", "")[:500])])
        return True
    if name == "strip":
        roles = [r for r in member.roles if r != guild.default_role and r < guild.me.top_role]
        await member.remove_roles(*roles, reason="strip")
        await send_card(ctx, "🧹 Stripped", "Removed **" + str(len(roles)) + "** roles from " + member.mention)
        return True
    if name in ("quarantine", "unquarantine"):
        qrole = discord.utils.get(guild.roles, name="Quarantined")
        if qrole is None and name == "quarantine":
            qrole = await guild.create_role(name="Quarantined")
            for c in guild.text_channels:
                try:
                    await c.set_permissions(qrole, send_messages=False, add_reactions=False)
                except Exception:
                    pass
        if name == "quarantine":
            saved = [r.id for r in member.roles if r != guild.default_role]
            db.set("guild", gid, "quarantine." + str(member.id), saved)
            await member.remove_roles(*[r for r in member.roles if r != guild.default_role and r < guild.me.top_role])
            await member.add_roles(qrole)
            await send_card(ctx, "🔒 Quarantined", member.mention)
        else:
            if qrole:
                await member.remove_roles(qrole)
            saved = db.get("guild", gid, "quarantine." + str(member.id), []) or []
            roles = [guild.get_role(x) for x in saved]
            await member.add_roles(*[r for r in roles if r])
            await send_card(ctx, "🔓 Released", member.mention)
        return True
    if name == "modlogs":
        target = member or ctx.author
        rows = [d for _i, d, _t in db.items("guild", gid, "modcase", 300) if d.get("target_id") == target.id]
        await send_card(ctx, "📝 Mod logs", target.mention,
                        [("Cases", "\n".join("• " + r["action"] + " — " + r.get("reason", "") for r in rows[:10]) or "None")])
        return True
    if name == "case":
        rows = db.items("guild", gid, "modcase", 500)
        found = [d for i, d, _t in rows if i == amount]
        await send_card(ctx, "📝 Case #" + str(amount), str(found[0])[:800] if found else "Case not found.")
        return True
    if name == "reason":
        rows = db.items("guild", gid, "modcase", 500)
        for i, d, _t in rows:
            if i == amount:
                d["reason"] = args.get("text") or ""
                db.update_item(i, d)
                await send_card(ctx, "✅ Reason updated", "Case #" + str(amount))
                return True
        await send_card(ctx, "⚠️ Case", "Case not found.")
        return True
    if name == "notes":
        db.add_item("guild", gid, "note", {"user_id": member.id, "note": args.get("text") or "", "mod": str(ctx.author)})
        await send_card(ctx, "📝 Note added", member.mention)
        return True
    if name == "seenotes":
        target = member or ctx.author
        rows = [d for _i, d, _t in db.items("guild", gid, "note", 300) if d.get("user_id") == target.id]
        await send_card(ctx, "📝 Notes", target.mention,
                        [("Notes", "\n".join("• " + r.get("note", "") for r in rows[:10]) or "None")])
        return True
    return False

import re  # noqa: E402
