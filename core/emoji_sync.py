import json, os
import config

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _load_mapping():
    path = os.path.join(BASE, "emojis.json")
    if os.path.exists(path):
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception:
            return {}
    return {}

def _save_mapping(mapping):
    with open(os.path.join(BASE, "emojis.json"), "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=1, sort_keys=True)
    lines = ['"""Custom emoji mapping. Updated automatically on startup sync."""', "EMOJIS = {"]
    for name in sorted(mapping):
        lines.append("    " + repr(name) + ": " + repr(mapping[name]) + ",")
    lines.append("}")
    lines.append("")
    with open(os.path.join(BASE, "emoji.py"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

async def sync_emojis(bot):
    """Upload missing application emojis and refresh emoji.py / emojis.json."""
    if not config.EMOJI_SYNC_ON_START:
        print("[emoji] sync disabled (EMOJI_SYNC_ON_START=0)")
        return
    mapping = _load_mapping()
    try:
        existing = {e.name: e for e in await bot.fetch_application_emojis()}
    except Exception as exc:
        print("[emoji] could not fetch application emojis:", exc)
        return
    for name, emoji in existing.items():
        mapping[name] = str(emoji)
    uploaded = 0
    for folder, animated in (("static", False), ("animated", True)):
        path = os.path.join(BASE, "assets", "emojis", folder)
        if not os.path.isdir(path):
            continue
        for filename in sorted(os.listdir(path)):
            name = os.path.splitext(filename)[0][:32]
            if name in existing:
                continue
            try:
                with open(os.path.join(path, filename), "rb") as f:
                    emoji = await bot.create_application_emoji(name=name, image=f.read())
                mapping[name] = str(emoji)
                uploaded += 1
                if uploaded % 50 == 0:
                    print("[emoji] uploaded", uploaded, "so far...", flush=True)
            except Exception as exc:
                print("[emoji] failed", name, exc)
    _save_mapping(mapping)
    # refresh in-memory map
    try:
        import emoji as emoji_module
        emoji_module.EMOJIS.clear()
        emoji_module.EMOJIS.update(mapping)
        from core import utils
        utils.EMOJIS.clear()
        utils.EMOJIS.update(mapping)
    except Exception:
        pass
    print("[emoji] sync done:", len(mapping), "mapped,", uploaded, "newly uploaded")
