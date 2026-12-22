import discord
from core.actions import specific, category_handler, list_cfg, set_list_cfg, _gid, generic_config
from core.utils import send_card

ANTINUKE_EVENTS = ["channel create/delete/update", "role create/delete/update", "webhook create/delete",
                   "ban/kick/unban", "bot add", "mass mention", "member role grant", "prune",
                   "dangerous invite", "scheduled events", "integration changes", "emoji/sticker delete",
                   "server update", "vanity change", "permission escalation"]

@category_handler("Security")
async def security(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    if group == "antinuke":
        if name == "punishment":
            val = (args.get("text") or "ban").lower()
            if val not in ("ban", "kick", "strip"):
                await send_card(ctx, "⚠️ Punishment", "Choose ban, kick or strip.")
                return True
            db.set_cfg(gid, "antinuke.punishment", val)
            await send_card(ctx, "🛡️ Punishment set", "Breach punishment: **" + val + "**")
            return True
        if name == "logging":
            ch = args.get("channel") or ctx.channel
            db.set_cfg(gid, "antinuke.log_channel", ch.id)
            await send_card(ctx, "🛡️ Alert channel", "Antinuke alerts go to " + ch.mention)
            return True
        if name == "threshold":
            db.set_cfg(gid, "antinuke.threshold", max(1, args.get("amount") or 3))
            await send_card(ctx, "🛡️ Threshold", "Punish after **" + str(db.cfg(gid, "antinuke.threshold")) + "** destructive actions in 60s.")
            return True
        if name == "events":
            await send_card(ctx, "🛡️ Protected events", "\n".join("• " + e for e in ANTINUKE_EVENTS))
            return True
        if name == "status":
            on = db.cfg(gid, "antinuke.enabled", False)
            await send_card(ctx, "🛡️ Antinuke status", "Enabled: **" + str(bool(on)) + "**",
                            [("Punishment", db.cfg(gid, "antinuke.punishment", "ban")),
                             ("Threshold", db.cfg(gid, "antinuke.threshold", 3)),
                             ("Whitelisted users", len(list_cfg(ctx, "whitelist.users"))),
                             ("Extra owners", len(list_cfg(ctx, "extraowner.list")))])
            return True
        if name == "test":
            me = ctx.guild.me
            ok = me.guild_permissions.administrator
            await send_card(ctx, "🛡️ Readiness", "Administrator: **" + str(ok) + "**\nMy top role position: **" + str(me.top_role.position) +
                            "**\nDrag my role above staff roles for full protection.")
            return True
    if group == "whitelist":
        users, roles = list_cfg(ctx, "whitelist.users"), list_cfg(ctx, "whitelist.roles")
        if name == "add":
            u = args["user"]
            if u.id not in users:
                users.append(u.id); set_list_cfg(ctx, "whitelist.users", users)
            await send_card(ctx, "✅ Whitelisted", u.mention + " can bypass antinuke.")
            return True
        if name == "remove":
            u = args["user"]; users = [x for x in users if x != u.id]
            set_list_cfg(ctx, "whitelist.users", users)
            await send_card(ctx, "✅ Removed", u.mention + " removed from whitelist.")
            return True
        if name == "addrole":
            r = args["role"]
            if r.id not in roles:
                roles.append(r.id); set_list_cfg(ctx, "whitelist.roles", roles)
            await send_card(ctx, "✅ Role whitelisted", r.mention + " can bypass antinuke. Review who has this role.")
            return True
        if name == "removerole":
            r = args["role"]; roles = [x for x in roles if x != r.id]
            set_list_cfg(ctx, "whitelist.roles", roles)
            await send_card(ctx, "✅ Role removed", r.mention + " removed from whitelist.")
            return True
        if name == "list":
            await send_card(ctx, "🛡️ Whitelist", "", [("Users", "\n".join("<@" + str(x) + ">" for x in users) or "None"),
                                                       ("Roles", "\n".join("<@&" + str(x) + ">" for x in roles) or "None")])
            return True
        if name == "clear":
            set_list_cfg(ctx, "whitelist.users", []); set_list_cfg(ctx, "whitelist.roles", [])
            await send_card(ctx, "🧹 Cleared", "Whitelist cleared.")
            return True
        if name == "check":
            u = args.get("user") or ctx.author
            await send_card(ctx, "🛡️ Whitelist check", u.mention + " whitelisted: **" + str(u.id in users) + "**")
            return True
    if group == "extraowner":
        extras = list_cfg(ctx, "extraowner.list")
        if name == "add":
            u = args["user"]
            if u.id not in extras:
                extras.append(u.id); set_list_cfg(ctx, "extraowner.list", extras)
            await send_card(ctx, "👑 Extra owner", u.mention + " is now an extra owner.")
            return True
        if name == "remove":
            u = args["user"]; extras = [x for x in extras if x != u.id]
            set_list_cfg(ctx, "extraowner.list", extras)
            await send_card(ctx, "✅ Removed", u.mention + " is no longer an extra owner.")
            return True
        if name in ("list", "manage"):
            await send_card(ctx, "👑 Extra owners", "\n".join("<@" + str(x) + ">" for x in extras) or "None. The server owner can add extra owners.")
            return True
        if name == "reset":
            set_list_cfg(ctx, "extraowner.list", [])
            await send_card(ctx, "🧹 Reset", "All extra owners removed.")
            return True
        if name == "check":
            u = args.get("user") or ctx.author
            await send_card(ctx, "👑 Extra owner check", u.mention + ": **" + str(u.id in extras or u.id == ctx.guild.owner_id) + "**")
            return True
    if group == "antiraid":
        if name == "minage":
            db.set_cfg(gid, "antiraid.min_age_days", max(0, args.get("amount") or 0))
            await send_card(ctx, "🛡️ Minimum age", "Accounts younger than **" + str(args.get("amount")) + " days** are acted on.")
            return True
        if name == "joinlimit":
            db.set_cfg(gid, "antiraid.join_limit", max(1, args.get("amount") or 10))
            await send_card(ctx, "🛡️ Join limit", "Raid mode above **" + str(args.get("amount")) + " joins/minute**.")
            return True
        if name == "action":
            val = (args.get("text") or "alert").lower()
            if val not in ("kick", "ban", "alert"):
                await send_card(ctx, "⚠️ Action", "Choose kick, ban or alert.")
                return True
            db.set_cfg(gid, "antiraid.action", val)
            await send_card(ctx, "🛡️ Raid action", "Action: **" + val + "**")
            return True
    if group == "lockdown":
        everyone = ctx.guild.default_role
        if name == "start":
            db.set_cfg(gid, "lockdown.active", True)
            done = 0
            for ch in ctx.guild.text_channels:
                try:
                    await ch.set_permissions(everyone, send_messages=False, reason="Blight lockdown")
                    done += 1
                except Exception:
                    pass
            await send_card(ctx, "🔒 Lockdown", "Locked **" + str(done) + "** channels for @everyone.")
            return True
        if name == "end":
            db.set_cfg(gid, "lockdown.active", False)
            done = 0
            for ch in ctx.guild.text_channels:
                try:
                    await ch.set_permissions(everyone, send_messages=None, reason="Blight lockdown end")
                    done += 1
                except Exception:
                    pass
            await send_card(ctx, "🔓 Lockdown ended", "Unlocked **" + str(done) + "** channels.")
            return True
        if name == "status":
            await send_card(ctx, "🔒 Lockdown", "Active: **" + str(bool(db.cfg(gid, "lockdown.active", False))) + "**")
            return True
        if name in ("channel", "unlock"):
            ch = args.get("channel") or ctx.channel
            await ch.set_permissions(everyone, send_messages=False if name == "channel" else None, reason="Blight lockdown")
            await send_card(ctx, "🔒 Channel", ch.mention + (" locked." if name == "channel" else " unlocked."))
            return True
    if await generic_config(ctx, group, name, args):
        return True
    return False
