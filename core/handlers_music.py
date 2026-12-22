import asyncio, random, time
import discord
import config
from core.actions import category_handler, http_json, _gid
from core.utils import send_card, send_text, humanize, swap
from urllib.parse import quote_plus

async def _ensure_node(bot):
    try:
        import wavelink
    except ImportError:
        return None, "Music needs wavelink installed: pip install -r requirements.txt"
    if getattr(bot, "_wavelink_ready", False):
        return wavelink, None
    try:
        node = wavelink.Node(uri=("https://" if config.LAVALINK_SECURE else "http://") +
                             config.LAVALINK_HOST + ":" + str(config.LAVALINK_PORT),
                             password=config.LAVALINK_PASSWORD)
        await wavelink.Pool.connect(nodes=[node], client=bot, cache_capacity=100)
        bot._wavelink_ready = True
        return wavelink, None
    except Exception as exc:
        return None, "Could not connect to the music node: " + str(exc)[:200]

def _state(bot, gid):
    if not hasattr(bot, "music_state"):
        bot.music_state = {}
    return bot.music_state.setdefault(gid, {"queue": [], "history": [], "loop": "off", "autoplay": False,
                                            "fairplay": False, "247": False, "npstyle": "dark", "volume": 80})

async def _player(ctx, connect=True):
    wavelink, err = await _ensure_node(ctx.bot)
    if err:
        await send_card(ctx, "🎵 Music", err)
        return None, None
    if not ctx.author.voice or not ctx.author.voice.channel:
        await send_card(ctx, "🎵 Music", "Join a voice channel first.")
        return None, None
    player = ctx.guild.voice_client
    if player is None and connect:
        player = await ctx.author.voice.channel.connect(cls=wavelink.Player)
        player.autoplay = wavelink.AutoPlayMode.disabled
    return wavelink, player

async def _play_next(bot, guild):
    state = _state(bot, guild.id)
    player = guild.voice_client
    if not player:
        return
    if state["loop"] == "track" and getattr(player, "current", None):
        await player.play(player.current)
        return
    if not state["queue"]:
        if state.get("autoplay") and state["history"]:
            last = state["history"][-1]
            await _enqueue(bot, guild, last.get("title", ""), None, autoplay=True)
        return
    track = state["queue"].pop(0)
    if state["loop"] == "queue":
        state["queue"].append(track)
    state["history"].append(track)
    playable = track.get("_playable")
    if playable is not None:
        await player.play(playable)

async def _enqueue(bot, guild, query, ctx, autoplay=False):
    wavelink, err = await _ensure_node(bot)
    if err:
        if ctx:
            await send_card(ctx, "🎵 Music", err)
        return None
    search = query
    if not query.startswith("http"):
        search = "ytsearch:" + query
    tracks = await wavelink.Playable.search(search)
    if not tracks:
        if ctx:
            await send_card(ctx, "🎵 Music", "No results for **" + query + "**")
        return None
    if isinstance(tracks, wavelink.Playlist):
        chosen = list(tracks.tracks)
    else:
        chosen = [tracks[0]]
    state = _state(bot, guild.id)
    added = []
    for t in chosen[:50]:
        entry = {"title": t.title, "author": getattr(t, "author", ""), "uri": getattr(t, "uri", ""),
                 "length": int((getattr(t, "length", 0) or 0) / 1000), "_playable": t}
        state["queue"].append(entry)
        added.append(entry)
    return added

@category_handler("Music")
async def music_h(ctx, group, name, args):
    db, gid = ctx.bot.db, _gid(ctx)
    state = _state(ctx.bot, gid)
    text = args.get("text") or ""
    amount = args.get("amount")

    if name in ("like", "dislike", "showliked", "clearliked", "playliked"):
        liked = db.user(ctx.author.id, "liked_tracks", []) or []
        player = ctx.guild.voice_client if ctx.guild else None
        current = getattr(player, "current", None) if player else None
        if name == "like":
            if not current:
                await send_card(ctx, "🎵 Music", "Nothing is playing.")
                return True
            entry = {"title": current.title, "uri": getattr(current, "uri", "")}
            if entry not in liked:
                liked.append(entry); db.set_user(ctx.author.id, "liked_tracks", liked)
            await send_card(ctx, "❤️ Liked", current.title)
            return True
        if name == "dislike":
            if current:
                liked = [x for x in liked if x.get("title") != current.title]
                db.set_user(ctx.author.id, "liked_tracks", liked)
            await send_card(ctx, "💔 Disliked", current.title if current else "Nothing playing.")
            return True
        if name == "showliked":
            await send_card(ctx, "❤️ Liked tracks", "\n".join(str(i + 1) + ". " + x.get("title", "") for i, x in enumerate(liked[:20])) or "None")
            return True
        if name == "clearliked":
            db.set_user(ctx.author.id, "liked_tracks", [])
            await send_card(ctx, "🧹 Cleared", "Liked tracks cleared.")
            return True
        if name == "playliked":
            if not liked:
                await send_card(ctx, "🎵 Music", "No liked tracks yet.")
                return True
            wavelink, player = await _player(ctx)
            if not player:
                return True
            for entry in liked[:20]:
                await _enqueue(ctx.bot, ctx.guild, entry.get("uri") or entry.get("title", ""), None)
            if not player.playing:
                await _play_next(ctx.bot, ctx.guild)
            await send_card(ctx, "🎵 Playing liked", str(len(liked)) + " tracks queued.")
            return True

    if name == "lyrics":
        query = text
        player = ctx.guild.voice_client if ctx.guild else None
        if not query and player and getattr(player, "current", None):
            query = player.current.title
        if not query:
            await send_card(ctx, "🎵 Lyrics", "Give a song name.")
            return True
        data = await http_json("https://lrclib.net/api/search?q=" + quote_plus(query))
        if data:
            lyrics = data[0].get("plainLyrics") or ""
            if lyrics:
                await send_card(ctx, "🎵 " + data[0].get("trackName", query), lyrics[:1800])
                return True
        await send_card(ctx, "🎵 Lyrics", "No lyrics found for **" + query + "**")
        return True

    if name == "musicconfig":
        await send_card(ctx, "🎵 Music configuration", "",
                        [("Node", config.LAVALINK_HOST), ("24/7", state["247"]), ("Autoplay", state["autoplay"]),
                         ("Fairplay", state["fairplay"]), ("Loop", state["loop"]), ("Volume", state["volume"])])
        return True
    if name == "npstyle":
        state["npstyle"] = text or "dark"
        await send_card(ctx, "🎨 Now-playing style", state["npstyle"])
        return True
    if name in ("loop", "autoplay", "fairplay"):
        if name == "loop":
            val = (text or "off").lower()
            if val not in ("off", "track", "queue"):
                val = "track" if state["loop"] == "off" else "off"
            state["loop"] = val
            await send_card(ctx, "🔁 Loop", val)
        else:
            on = (text or "on").lower() in ("on", "true", "yes", "enable")
            state[name] = on
            await send_card(ctx, "🎵 " + name.title(), str(on))
        return True
    if name == "247":
        state["247"] = not state["247"]
        db.set_cfg(gid, "music.247", state["247"])
        if ctx.author.voice and ctx.author.voice.channel:
            db.set_cfg(gid, "music.channel", ctx.author.voice.channel.id)
        await send_card(ctx, "🎵 24/7 mode", str(state["247"]))
        return True
    if name == "queue":
        page = max(1, amount or 1)
        items = state["queue"][(page - 1) * 10:page * 10]
        await send_card(ctx, "🎵 Queue", "\n".join(str((page - 1) * 10 + i + 1) + ". " + t["title"] + " (" + humanize(t["length"]) + ")" for i, t in enumerate(items)) or "Queue is empty.",
                        [("Total", len(state["queue"])), ("Page", page)])
        return True
    if name == "clear":
        state["queue"] = []
        await send_card(ctx, "🧹 Queue cleared", "All queued tracks removed.")
        return True
    if name == "shuffle":
        random.shuffle(state["queue"])
        await send_card(ctx, "🔀 Shuffled", str(len(state["queue"])) + " tracks.")
        return True
    if name == "remove":
        idx = (amount or 1) - 1
        if 0 <= idx < len(state["queue"]):
            removed = state["queue"].pop(idx)
            await send_card(ctx, "✅ Removed", removed["title"])
        else:
            await send_card(ctx, "🎵 Queue", "Invalid position.")
        return True
    if name == "move":
        src = (args.get("amount") or 1) - 1
        dst = (args.get("amount2") or 1) - 1
        if 0 <= src < len(state["queue"]) and 0 <= dst < len(state["queue"]):
            track = state["queue"].pop(src)
            state["queue"].insert(dst, track)
            await send_card(ctx, "✅ Moved", track["title"] + " to position " + str(dst + 1))
        else:
            await send_card(ctx, "🎵 Queue", "Invalid positions.")
        return True

    # playback commands need a player
    wavelink, player = await _player(ctx, connect=name in ("play", "search", "spotify", "join", "rejoin", "similar", "previous"))
    if player is None and name not in ("nowplaying", "grab"):
        return True
    if name in ("play", "spotify"):
        added = await _enqueue(ctx.bot, ctx.guild, text, ctx)
        if added:
            if not player.playing and not player.paused:
                await _play_next(ctx.bot, ctx.guild)
                await send_card(ctx, "🎵 Now playing", added[0]["title"])
            else:
                await send_card(ctx, "🎵 Queued", added[0]["title"] + " (position " + str(len(state["queue"])) + ")")
        return True
    if name == "search":
        wavelink2, err = await _ensure_node(ctx.bot)
        if err:
            await send_card(ctx, "🎵 Music", err)
            return True
        tracks = await wavelink2.Playable.search("ytsearch:" + text)
        if not tracks:
            await send_card(ctx, "🎵 Search", "No results.")
            return True
        top = list(tracks)[:5]
        state["search_results"] = [{"title": t.title, "uri": getattr(t, "uri", ""), "_playable": t,
                                     "author": getattr(t, "author", ""), "length": int((getattr(t, "length", 0) or 0) / 1000)} for t in top]
        await send_card(ctx, "🔍 Search results", "\n".join(str(i + 1) + ". " + t.title for i, t in enumerate(top)) +
                        "\nUse play with the title to queue one.")
        return True
    if name == "similar":
        if not state["history"]:
            await send_card(ctx, "🎵 Similar", "Play something first.")
            return True
        added = await _enqueue(ctx.bot, ctx.guild, state["history"][-1]["title"] + " similar", ctx)
        if added and not player.playing:
            await _play_next(ctx.bot, ctx.guild)
        await send_card(ctx, "🎵 Similar queued", added[0]["title"] if added else "Nothing found.")
        return True
    if name in ("nowplaying", "grab"):
        current = getattr(player, "current", None) if player else None
        if not current:
            await send_card(ctx, "🎵 Music", "Nothing is playing.")
            return True
        pos = int((getattr(player, "position", 0) or 0) / 1000)
        length = int((getattr(current, "length", 0) or 0) / 1000)
        bar_len = 16
        filled = int(bar_len * pos / max(1, length))
        bar = "█" * filled + "░" * (bar_len - filled)
        if name == "grab":
            try:
                await ctx.author.send(swap("🎵 " + current.title + " — " + str(getattr(current, "uri", ""))))
                await send_card(ctx, "📨 Grabbed", "Sent to your DMs.")
            except Exception:
                await send_card(ctx, "🎵 Track", current.title + "\n" + str(getattr(current, "uri", "")))
            return True
        await send_card(ctx, "🎵 Now playing", "**" + current.title + "**\n" + bar + " " + humanize(pos) + "/" + humanize(length),
                        [("Queue", len(state["queue"])), ("Loop", state["loop"]), ("Volume", state["volume"])])
        return True
    if name == "skip":
        await player.stop()
        await send_card(ctx, "⏭️ Skipped", "Playing next track.")
        return True
    if name == "skipto":
        idx = max(1, amount or 1)
        state["queue"] = state["queue"][idx - 1:]
        await player.stop()
        await send_card(ctx, "⏭️ Skipped to", "Position " + str(idx))
        return True
    if name == "previous":
        if len(state["history"]) < 2:
            await send_card(ctx, "🎵 Previous", "No previous track.")
            return True
        prev = state["history"][-2]
        state["queue"].insert(0, prev)
        await player.stop()
        await send_card(ctx, "⏮️ Previous", prev["title"])
        return True
    if name == "pause":
        await player.pause(True)
        await send_card(ctx, "⏸️ Paused", "Playback paused.")
        return True
    if name == "resume":
        await player.pause(False)
        await send_card(ctx, "▶️ Resumed", "Playback resumed.")
        return True
    if name == "stop":
        state["queue"] = []
        await player.stop()
        await send_card(ctx, "⏹️ Stopped", "Queue cleared.")
        return True
    if name == "volume":
        if amount is None:
            await send_card(ctx, "🔈 Volume", str(state["volume"]))
        else:
            state["volume"] = max(0, min(150, amount))
            await player.set_volume(state["volume"])
            await send_card(ctx, "🔈 Volume", str(state["volume"]))
        return True
    if name == "seek":
        from core.utils import parse_duration
        seconds = parse_duration(text) or 0
        await player.seek(seconds * 1000)
        await send_card(ctx, "⏩ Seek", humanize(seconds))
        return True
    if name in ("join", "rejoin"):
        await send_card(ctx, "🔊 Joined", ctx.author.voice.channel.name)
        return True
    if name == "leave":
        await player.disconnect()
        await send_card(ctx, "👋 Left", "Disconnected from voice.")
        return True
    if name == "forcefix":
        channel = player.channel if player else (ctx.author.voice.channel if ctx.author.voice else None)
        if player:
            await player.disconnect()
        if channel:
            wavelink2, _err = await _ensure_node(ctx.bot)
            new_player = await channel.connect(cls=wavelink2.Player)
            new_player.autoplay = wavelink2.AutoPlayMode.disabled
            if state["queue"]:
                await _play_next(ctx.bot, ctx.guild)
        await send_card(ctx, "🛠️ Force-fixed", "Player reconnected.")
        return True
    return False
