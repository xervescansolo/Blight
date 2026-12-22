import ast, asyncio, hashlib, ipaddress, json, math, operator, random, re, socket, ssl, string, time, uuid
from datetime import datetime, timezone
from urllib.parse import quote_plus, urlparse
import discord
import config
from core.actions import category_handler, http_json, http_text, _gid, _member
from core.utils import send_card, send_text, safe_url, humanize, swap, reaction_emoji

START = time.time()

@category_handler("Utility")
async def utility_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    guild = ctx.guild
    target = _member(ctx, args.get("user"))
    text = args.get("text") or ""
    if name == "help":
        from core.help_ui import send_help
        await send_help(ctx, text.strip() or None)
        return True
    if name == "ping":
        await send_card(ctx, "🏓 Pong", "Latency: **" + str(round(ctx.bot.latency * 1000)) + "ms**")
        return True
    if name == "uptime":
        await send_card(ctx, "⏰ Uptime", humanize(time.time() - START))
        return True
    if name == "about":
        await send_card(ctx, "🌑 Blight", "The void watches your server.\nSecurity, moderation, music, tickets, leveling and more in one bot.",
                        [("Servers", len(ctx.bot.guilds)), ("Commands", len(list(ctx.bot.walk_commands())) if hasattr(ctx.bot, "walk_commands") else "500+")])
        return True
    if name == "stats":
        await send_card(ctx, "📊 Bot statistics", "",
                        [("Servers", len(ctx.bot.guilds)), ("Users", sum(g.member_count or 0 for g in ctx.bot.guilds)),
                         ("Latency", str(round(ctx.bot.latency * 1000)) + "ms"), ("Uptime", humanize(time.time() - START))])
        return True
    if name == "invite":
        await send_card(ctx, "📨 Invite Blight", "",
                        [("Add to server", config.guild_invite_url()), ("User install", config.user_invite_url())])
        return True
    if name == "support":
        await send_card(ctx, "💬 Support", config.SUPPORT_URL or "No support server configured yet.")
        return True
    if name == "report":
        db.add_item("global", 0, "report", {"user": ctx.author.id, "guild": gid, "text": text})
        await send_card(ctx, "📨 Report sent", "Thank you. The owners will review it.", ephemeral=True)
        return True
    if name == "serverinfo" and guild:
        await send_card(ctx, "🌐 " + guild.name, "",
                        [("Owner", "<@" + str(guild.owner_id) + ">"), ("Members", guild.member_count),
                         ("Channels", len(guild.channels)), ("Roles", len(guild.roles)),
                         ("Boosts", guild.premium_subscription_count), ("Created", "<t:" + str(int(guild.created_at.timestamp())) + ":D>"),
                         ("ID", guild.id)], thumbnail=guild.icon.url if guild.icon else None)
        return True
    if name in ("userinfo", "profile", "accountage", "lastseen", "permissions"):
        member = target
        fields = [("ID", member.id), ("Bot", member.bot),
                  ("Account created", "<t:" + str(int(member.created_at.timestamp())) + ":D>")]
        if isinstance(member, discord.Member) and guild:
            fields += [("Joined", "<t:" + str(int(member.joined_at.timestamp())) + ":D>" if member.joined_at else "?"),
                       ("Top role", member.top_role.mention),
                       ("Roles", len(member.roles) - 1)]
            if name == "permissions":
                perms = [p.replace("_", " ").title() for p, v in member.guild_permissions if v]
                fields = [("Permissions", ", ".join(perms[:25]) or "None")]
            if name == "lastseen":
                last = db.cfg(gid, "lastseen." + str(member.id))
                fields = [("Last seen", "<t:" + str(int(last)) + ":R>" if last else "No record yet"),
                          ("Status", str(member.status))]
        await send_card(ctx, "👤 " + member.display_name, "", fields, thumbnail=member.display_avatar.url)
        return True
    if name == "roleinfo":
        role = args.get("role")
        if not role:
            await send_card(ctx, "🎭 Role", "Give a role.")
            return True
        await send_card(ctx, "🎭 " + role.name, "",
                        [("ID", role.id), ("Members", len(role.members)), ("Color", str(role.colour)),
                         ("Position", role.position), ("Mentionable", role.mentionable), ("Hoist", role.hoist)])
        return True
    if name in ("channelinfo", "vcinfo"):
        ch = args.get("channel") or ctx.channel
        if name == "vcinfo" and ctx.author.voice:
            ch = ctx.author.voice.channel
        await send_card(ctx, "📢 " + getattr(ch, "name", "channel"), "",
                        [("ID", ch.id), ("Type", str(ch.type)),
                         ("Members", len(getattr(ch, "members", []) or [])),
                         ("Created", "<t:" + str(int(ch.created_at.timestamp())) + ":D>")])
        return True
    if name == "membercount" and guild:
        humans = sum(1 for m in guild.members if not m.bot)
        await send_card(ctx, "👥 Member count", "", [("Total", guild.member_count), ("Humans", humans), ("Bots", guild.member_count - humans)])
        return True
    if name == "boostcount" and guild:
        await send_card(ctx, "💎 Boosts", str(guild.premium_subscription_count) + " boosts · Level " + str(guild.premium_tier))
        return True
    if name == "audit" and guild:
        rows = []
        async for entry in guild.audit_logs(limit=max(1, min(20, args.get("amount") or 10))):
            rows.append(str(entry.action).split(".")[-1] + " by " + str(entry.user))
        await send_card(ctx, "📝 Audit log", "\n".join(rows) or "No entries.")
        return True
    if name in ("avatar", "pfp"):
        await send_card(ctx, "🖼️ " + target.display_name, target.display_avatar.url, thumbnail=target.display_avatar.url)
        return True
    if name == "banner":
        user = await ctx.bot.fetch_user(target.id)
        if user.banner:
            await send_card(ctx, "🖼️ Banner", user.banner.url, thumbnail=user.banner.url)
        else:
            await send_card(ctx, "🖼️ Banner", target.display_name + " has no banner.")
        return True
    if name == "guildbanner" and guild:
        await send_card(ctx, "🖼️ Server banner", guild.banner.url if guild.banner else "This server has no banner.",
                        thumbnail=guild.banner.url if guild.banner else None)
        return True
    if name == "prefix":
        current = db.cfg(gid, "prefix", config.PREFIX) if guild else config.PREFIX
        if text and ctx.author.guild_permissions.administrator if guild and isinstance(ctx.author, discord.Member) else False:
            db.set_cfg(gid, "prefix", text[:5])
            await send_card(ctx, "⚙️ Prefix set", "New prefix: `" + text[:5] + "`")
        else:
            await send_card(ctx, "⚙️ Prefix", "Current prefix: `" + str(current) + "`\nAdmins can change it with the prefix command plus the new prefix.")
        return True
    if name == "customize":
        field = text.lower()
        value = args.get("text2") or ""
        if field in ("name", "bio", "status") and value:
            db.set_cfg(gid, "customize." + field, value[:200])
            await send_card(ctx, "🎨 Customized", field + " set for this server profile.")
        else:
            await send_card(ctx, "🎨 Customize", "Fields: name, bio, status. Example: customize bio The void watches.")
        return True
    if name in ("embed", "container"):
        title = text or "Blight"
        body = args.get("text2") or ""
        if name == "embed":
            embed = discord.Embed(title=title[:256], description=body[:2000], colour=0xFFFFFF)
            embed.set_footer(text="Blight - nyxora_xd")
            from core.utils import customise_embed
            await ctx.send(embed=customise_embed(embed))
        else:
            await send_card(ctx, title, body)
        return True
    if name == "math":
        result = safe_math(text)
        await send_card(ctx, "🧮 Math", "`" + text + "` = **" + str(result) + "**" if result is not None else "Could not calculate that.")
        return True
    if name in ("ip", "lookup", "whois", "abuse", "asn", "ptr", "subnet", "pinghost", "domain", "dns", "ssl"):
        await network_tool(ctx, name, text)
        return True
    if name == "rolecreate" and guild:
        role = await guild.create_role(name=(text or "new role")[:100])
        await send_card(ctx, "✅ Role created", role.mention)
        return True
    if name == "roledelete" and guild:
        role = args.get("role")
        if role:
            await role.delete()
            await send_card(ctx, "🧹 Role deleted", role.name)
            return True
    return False

def safe_math(expr):
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
           ast.Pow: operator.pow, ast.Mod: operator.mod, ast.USub: operator.neg, ast.FloorDiv: operator.floordiv}
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("sqrt", "abs", "round"):
            fn = {"sqrt": math.sqrt, "abs": abs, "round": round}[node.func.id]
            return fn(ev(node.args[0]))
        raise ValueError("bad expression")
    try:
        if len(expr) > 200:
            return None
        return ev(ast.parse(expr.replace("^", "**"), mode="eval"))
    except Exception:
        return None

async def network_tool(ctx, name, text):
    host = text.strip().split("/")[0].split(":")[0]
    if not host:
        await send_card(ctx, "🌐 Network", "Give a host or IP.")
        return
    if name == "subnet":
        try:
            net = ipaddress.ip_network(text.strip(), strict=False)
            await send_card(ctx, "🌐 Subnet", "", [("Network", str(net)), ("Hosts", net.num_addresses),
                                                   ("First", str(net.network_address)), ("Last", str(net.broadcast_address)),
                                                   ("Netmask", str(net.netmask))])
        except Exception:
            await send_card(ctx, "⚠️ Subnet", "Use CIDR like 192.168.1.0/24")
        return
    if name == "ptr":
        try:
            result = await asyncio.to_thread(socket.gethostbyaddr, host)
            await send_card(ctx, "🌐 PTR", host + " → " + result[0])
        except Exception:
            await send_card(ctx, "🌐 PTR", "No PTR record for " + host)
        return
    if name == "dns":
        lines = []
        for record in ("A", "AAAA", "MX", "TXT", "NS"):
            data = await http_json("https://dns.google/resolve?name=" + quote_plus(host) + "&type=" + record)
            answers = (data or {}).get("Answer") or []
            if answers:
                lines.append(record + ": " + ", ".join(a.get("data", "")[:60] for a in answers[:4]))
        await send_card(ctx, "🌐 DNS " + host, "\n".join(lines) or "No records found.")
        return
    if name == "ssl":
        def check():
            context = ssl.create_default_context()
            with socket.create_connection((host, 443), timeout=8) as sock:
                with context.wrap_socket(sock, server_hostname=host) as ssock:
                    return ssock.getpeercert()
        try:
            cert = await asyncio.to_thread(check)
            issuer = dict(x[0] for x in cert.get("issuer", []))
            await send_card(ctx, "🔒 SSL " + host, "", [("Issuer", issuer.get("organizationName", issuer.get("commonName", "?"))),
                                                        ("Expires", cert.get("notAfter", "?"))])
        except Exception as exc:
            await send_card(ctx, "🔒 SSL", "Could not check: " + str(exc)[:200])
        return
    if name == "pinghost":
        start = time.time()
        try:
            await asyncio.wait_for(asyncio.open_connection(host, 443), timeout=5)
            ms = round((time.time() - start) * 1000)
            await send_card(ctx, "🏓 Ping", host + " responded in **" + str(ms) + "ms**")
        except Exception:
            await send_card(ctx, "🏓 Ping", host + " did not respond on port 443.")
        return
    # ip / lookup / whois / abuse / asn / domain via ip-api + rdap
    data = await http_json("http://ip-api.com/json/" + quote_plus(host) + "?fields=status,country,regionName,city,isp,org,as,query,proxy,hosting")
    if name in ("whois", "domain"):
        rdap = await http_json("https://rdap.org/domain/" + quote_plus(host))
        if rdap:
            events = {e.get("eventAction"): e.get("eventDate", "")[:10] for e in rdap.get("events", [])}
            await send_card(ctx, "🌐 " + host, "", [("Status", ", ".join(rdap.get("status", []))[:120]),
                                                    ("Registered", events.get("registration", "?")),
                                                    ("Expires", events.get("expiration", "?"))])
            return
    if data and data.get("status") == "success":
        fields = [("IP", data.get("query")), ("Location", ", ".join(str(data.get(k, "")) for k in ("city", "regionName", "country"))),
                  ("ISP", data.get("isp")), ("ASN", data.get("as"))]
        if name == "abuse":
            fields += [("Proxy/VPN", data.get("proxy")), ("Hosting", data.get("hosting"))]
        await send_card(ctx, "🌐 " + host, "", fields)
    else:
        await send_card(ctx, "🌐 " + host, "No public information found.")

# ---------------- Misc ----------------
@category_handler("Misc")
async def misc_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    text = args.get("text") or ""
    if group == "ai":
        await ai_tool(ctx, name, text, args)
        return True
    if name == "afk":
        if text.lower() in ("off", "remove", "clear"):
            db.delete("user", ctx.author.id, "afk")
            await send_card(ctx, "✅ AFK removed", "Welcome back.")
        else:
            db.set_user(ctx.author.id, "afk", {"reason": text or "AFK", "since": time.time()})
            await send_card(ctx, "💤 AFK set", text or "AFK")
        return True
    if name == "todo":
        todos = db.user(ctx.author.id, "todos", []) or []
        action = text.lower()
        rest = args.get("text2") or ""
        if action == "add" and rest:
            todos.append(rest); db.set_user(ctx.author.id, "todos", todos)
            await send_card(ctx, "📝 Todo added", rest)
        elif action == "remove" and rest.isdigit():
            idx = int(rest) - 1
            if 0 <= idx < len(todos):
                todos.pop(idx); db.set_user(ctx.author.id, "todos", todos)
            await send_card(ctx, "✅ Todo removed", str(len(todos)) + " left.")
        elif action == "clear":
            db.set_user(ctx.author.id, "todos", [])
            await send_card(ctx, "🧹 Todos cleared", "All done.")
        else:
            await send_card(ctx, "📝 Your todos", "\n".join(str(i + 1) + ". " + t for i, t in enumerate(todos)) or "Empty. Add with: todo add <task>")
        return True
    if name == "timezone":
        if text:
            db.set_user(ctx.author.id, "timezone", text[:50])
            await send_card(ctx, "🌐 Timezone set", text)
        else:
            await send_card(ctx, "🌐 Timezone", db.user(ctx.author.id, "timezone", "Not set") or "Not set")
        return True
    if name == "timer":
        from core.utils import parse_duration
        seconds = parse_duration(text) or 60
        label = args.get("text2") or "Timer"
        db.add_item("user", ctx.author.id, "reminder", {"text": "⏰ " + label, "at": time.time() + seconds, "channel": ctx.channel.id})
        await send_card(ctx, "⏰ Timer set", label + " in " + humanize(seconds))
        return True
    if name == "remind":
        from core.utils import parse_duration
        seconds = parse_duration(text) or 3600
        db.add_item("user", ctx.author.id, "reminder", {"text": args.get("text2") or "Reminder", "at": time.time() + seconds, "channel": ctx.channel.id})
        await send_card(ctx, "⏰ Reminder set", "In " + humanize(seconds) + ": " + (args.get("text2") or "Reminder"))
        return True
    if name == "reminders":
        rows = db.items("user", ctx.author.id, "reminder", 20)
        await send_card(ctx, "⏰ Reminders", "\n".join("• <t:" + str(int(d.get("at", 0))) + ":R> " + d.get("text", "") for _i, d, _t in rows) or "None")
        return True
    if name == "poll":
        parts = [p.strip() for p in text.split("|") if p.strip()]
        question = parts[0] if parts else "Poll"
        options = parts[1:11] if len(parts) > 1 else ["Yes", "No"]
        emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]
        body = "\n".join(emojis[i] + " " + opt for i, opt in enumerate(options))
        msg = await ctx.channel.send(view=__import__("core.utils", fromlist=["Card"]).Card("🗳️ " + question, body, footer="Blight · Poll"))
        for i in range(len(options)):
            try:
                await msg.add_reaction(reaction_emoji(emojis[i]))
            except Exception:
                pass
        await send_card(ctx, "🗳️ Poll created", question)
        return True
    if name == "weather":
        geo = await http_json("https://geocoding-api.open-meteo.com/v1/search?name=" + quote_plus(text) + "&count=1")
        results = (geo or {}).get("results") or []
        if not results:
            await send_card(ctx, "🌤️ Weather", "Place not found.")
            return True
        place = results[0]
        data = await http_json("https://api.open-meteo.com/v1/forecast?latitude=" + str(place["latitude"]) +
                               "&longitude=" + str(place["longitude"]) + "&current=temperature_2m,relative_humidity_2m,wind_speed_10m")
        cur = (data or {}).get("current", {})
        await send_card(ctx, "🌤️ " + place.get("name", text), "",
                        [("Temperature", str(cur.get("temperature_2m")) + "°C"), ("Humidity", str(cur.get("relative_humidity_2m")) + "%"),
                         ("Wind", str(cur.get("wind_speed_10m")) + " km/h"), ("Country", place.get("country", ""))])
        return True
    if name == "github":
        if "/" in text:
            data = await http_json("https://api.github.com/repos/" + text)
            if data:
                await send_card(ctx, "🐙 " + data.get("full_name", text), data.get("description") or "",
                                [("Stars", data.get("stargazers_count")), ("Forks", data.get("forks_count")),
                                 ("Language", data.get("language"))])
                return True
        data = await http_json("https://api.github.com/users/" + quote_plus(text))
        if data:
            await send_card(ctx, "🐙 " + data.get("login", text), data.get("bio") or "",
                            [("Repos", data.get("public_repos")), ("Followers", data.get("followers"))],
                            thumbnail=data.get("avatar_url"))
        else:
            await send_card(ctx, "🐙 GitHub", "Not found.")
        return True
    if name == "define":
        data = await http_json("https://api.dictionaryapi.dev/api/v2/entries/en/" + quote_plus(text))
        if data and isinstance(data, list):
            meaning = data[0]["meanings"][0]
            await send_card(ctx, "📚 " + text, meaning["definitions"][0]["definition"],
                            [("Part of speech", meaning.get("partOfSpeech", ""))])
        else:
            await send_card(ctx, "📚 Define", "No definition found.")
        return True
    if name in ("search", "youtube", "pinterest", "images", "wallpaper", "imdb", "news", "sherlock", "lens", "screenshot", "fix"):
        await search_tool(ctx, name, text)
        return True
    if name == "coinflip":
        await send_card(ctx, "🪙 Coin flip", random.choice(["Heads", "Tails"]))
        return True
    if name == "dice":
        match = re.match(r"(\d*)d(\d+)", text.lower() or "1d6")
        count = min(20, int(match.group(1) or 1)) if match else 1
        sides = min(1000, int(match.group(2))) if match else 6
        rolls = [random.randint(1, sides) for _ in range(count)]
        await send_card(ctx, "🎲 Dice", ", ".join(map(str, rolls)) + " — total **" + str(sum(rolls)) + "**")
        return True
    if name == "8ball":
        answers = ["Yes.", "No.", "Maybe.", "Ask again later.", "Definitely.", "Unlikely.", "The void says yes.", "The void is silent."]
        await send_card(ctx, "🔮 8-ball", random.choice(answers))
        return True
    if name == "choose":
        options = [o.strip() for o in re.split(r"[|,]", text) if o.strip()]
        await send_card(ctx, "🎲 Choice", random.choice(options) if options else "Give options separated by |")
        return True
    if name == "password":
        length = max(8, min(64, args.get("amount") or 16))
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        pwd = "".join(random.SystemRandom().choice(alphabet) for _ in range(length))
        await send_card(ctx, "🔒 Password", "`" + pwd + "`", ephemeral=True)
        return True
    if name == "uuid":
        await send_card(ctx, "🆔 UUID", "`" + str(uuid.uuid4()) + "`")
        return True
    if name == "color":
        hexval = text.lstrip("#") or "111116"
        try:
            r, g, b = (int(hexval[i:i + 2], 16) for i in (0, 2, 4))
            await send_card(ctx, "🎨 #" + hexval.upper(), "", [("RGB", str(r) + ", " + str(g) + ", " + str(b))])
        except Exception:
            await send_card(ctx, "🎨 Color", "Give a hex like #ff0000")
        return True
    if name == "qr":
        await send_card(ctx, "📷 QR code", "https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=" + quote_plus(text),
                        thumbnail="https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=" + quote_plus(text))
        return True
    if name == "shorten":
        if not safe_url(text):
            await send_card(ctx, "🔗 Shorten", "Give a public http(s) URL.")
            return True
        result = await http_text("https://is.gd/create.php?format=simple&url=" + quote_plus(text))
        await send_card(ctx, "🔗 Shortened", result.strip() if result else "Could not shorten.")
        return True
    return False

async def search_tool(ctx, name, text):
    if name == "news":
        query = text or "world"
        feed = await http_text("https://news.google.com/rss/search?q=" + quote_plus(query) + "&hl=en-US&gl=US&ceid=US:en")
        titles = re.findall(r"<item>.*?<title>(.*?)</title>", feed or "", re.S)[:6]
        await send_card(ctx, "📰 News: " + query, "\n".join("• " + re.sub("<[^>]+>", "", t)[:140] for t in titles) or "No headlines found.")
        return
    if name == "sherlock":
        username = text.strip().strip("@")
        sites = {"GitHub": "https://github.com/", "Reddit": "https://www.reddit.com/user/",
                 "Twitch": "https://www.twitch.tv/", "YouTube": "https://www.youtube.com/@",
                 "Instagram": "https://www.instagram.com/", "X": "https://x.com/"}
        lines = [site + ": " + url + username for site, url in sites.items()]
        await send_card(ctx, "🔍 Username check", "\n".join(lines))
        return
    links = {
        "search": "https://duckduckgo.com/?q=", "youtube": "https://www.youtube.com/results?search_query=",
        "pinterest": "https://www.pinterest.com/search/pins/?q=", "images": "https://duckduckgo.com/?iax=images&ia=images&q=",
        "wallpaper": "https://wallhaven.cc/search?q=", "imdb": "https://www.imdb.com/find/?q=",
        "lens": "https://lens.google.com/uploadbyurl?url=",
    }
    if name == "screenshot":
        if not safe_url(text):
            await send_card(ctx, "📷 Screenshot", "Give a public http(s) URL.")
            return
        await send_card(ctx, "📷 Screenshot", "https://image.thum.io/get/" + text,
                        thumbnail="https://image.thum.io/get/" + text)
        return
    if name == "fix":
        fixed = text.replace("twitter.com", "fxtwitter.com").replace("x.com", "fixupx.com").replace("instagram.com", "ddinstagram.com")
        await send_card(ctx, "🔗 Fixed link", fixed or "Give a social media link.")
        return
    await send_card(ctx, "🔍 " + name.title(), links.get(name, links["search"]) + quote_plus(text))

async def ai_tool(ctx, name, text, args):
    if name == "tts":
        await send_card(ctx, "🔊 Text to speech", "https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&q=" + quote_plus(text[:200]) + "&tl=en")
        return
    if name == "ocr":
        if not safe_url(text):
            await send_card(ctx, "👁️ OCR", "Give a public image URL.")
            return
        data = await http_json("https://api.ocr.space/parse/imageurl?apikey=helloworld&url=" + quote_plus(text))
        parsed = ((data or {}).get("ParsedResults") or [{}])[0].get("ParsedText", "")
        await send_card(ctx, "👁️ OCR result", parsed[:1800] or "No text found.")
        return
    if name == "recap":
        limit = max(5, min(100, args.get("amount") or 30))
        lines = []
        async for msg in ctx.channel.history(limit=limit):
            if not msg.author.bot and msg.content:
                lines.append(msg.author.display_name + ": " + msg.content[:120])
        lines.reverse()
        await send_card(ctx, "📝 Recap", "\n".join(lines[-15:]) or "Nothing to recap.")
        return
    if name == "translate":
        lang = text or "en"
        body = args.get("text2") or ""
        data = await http_json("https://api.mymemory.translated.net/get?q=" + quote_plus(body) + "&langpair=autodetect|" + quote_plus(lang))
        translated = ((data or {}).get("responseData") or {}).get("translatedText", "")
        await send_card(ctx, "🌐 Translation", translated or "Could not translate.")
        return
    if name == "image":
        lowered = text.lower()
        if any(w in lowered for w in ("nsfw", "nude", "explicit", "child", "minor")):
            await send_card(ctx, "🚫 Image", "That prompt is not allowed.")
            return
        url = "https://image.pollinations.ai/prompt/" + quote_plus(text) + "?width=1024&height=1024&nologo=true"
        await send_card(ctx, "🎨 AI image", text[:200], thumbnail=url)
        return
    # chat-like AI
    if not config.OPENAI_API_KEY:
        await send_card(ctx, "🤖 AI", "AI is not configured yet. The bot owner can set OPENAI_API_KEY in .env to enable it.")
        return
    import aiohttp
    system = "You are Blight, a helpful Discord assistant. Be concise."
    if name == "reason":
        system += " Think step by step."
    if name == "grammar":
        system = "Fix the grammar and return only the corrected text."
    if name == "summarize":
        system = "Summarize the text concisely."
    payload = {"model": config.OPENAI_MODEL, "messages": [{"role": "system", "content": system},
                                                          {"role": "user", "content": text[:4000]}]}
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
            async with session.post("https://api.openai.com/v1/chat/completions", json=payload,
                                    headers={"Authorization": "Bearer " + config.OPENAI_API_KEY}) as resp:
                data = await resp.json()
        answer = data["choices"][0]["message"]["content"]
        await send_card(ctx, "🤖 Blight AI", answer[:1900])
    except Exception as exc:
        await send_card(ctx, "🤖 AI", "AI request failed: " + str(exc)[:200])
