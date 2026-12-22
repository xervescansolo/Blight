"""Offline verification for Blight: counts, Discord limits, emojis, syntax, DB, pure functions."""
import asyncio, json, os, re, sys, tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
os.chdir(BASE)

FAIL = []

def check(cond, label):
    print(("OK  " if cond else "FAIL") + " " + label)
    if not cond:
        FAIL.append(label)

async def main():
    import discord
    from discord.ext import commands
    import config
    from core.db import DB
    from handler import load_all

    # f-string backslash scan (Python 3.11 compatibility)
    bad = []
    for root, _dirs, files in os.walk(BASE):
        if "__pycache__" in root or "assets" in root:
            continue
        for fn in files:
            if fn.endswith(".py"):
                text = open(os.path.join(root, fn), encoding="utf-8").read()
                for m in re.finditer(r'f"[^"\n]*\{[^}\n]*\\|f\'[^\'\n]*\{[^}\n]*\\', text):
                    bad.append(os.path.join(root, fn))
    check(not bad, "no f-string backslashes " + str(bad[:3]))

    # compile all
    import compileall
    check(compileall.compile_dir(BASE, quiet=1, maxlevels=4), "compileall")

    # emojis
    from PIL import Image
    for folder, expected, ext in (("static", 250, ".png"), ("animated", 150, ".gif")):
        path = os.path.join(BASE, "assets", "emojis", folder)
        files = [f for f in os.listdir(path) if f.endswith(ext)]
        check(len(files) == expected, folder + " emojis = " + str(len(files)))
        ok = True
        for fn in files:
            full = os.path.join(path, fn)
            if os.path.getsize(full) >= 256 * 1024 or len(os.path.splitext(fn)[0]) > 32:
                ok = False
            with Image.open(full) as img:
                if img.size != (128, 128):
                    ok = False
        check(ok, folder + " emoji size/dims/names")

    # DB roundtrip
    tmp = tempfile.mkdtemp()
    db = DB(os.path.join(tmp, "test.db"))
    db.set_cfg(1, "automod.enabled", True)
    check(db.cfg(1, "automod.enabled") is True, "db config roundtrip")
    check(db.incr("guild", 1, "xp.2", 50) == 50, "db counter")
    iid = db.add_item("guild", 1, "giveaway", {"prize": "x", "entries": []})
    check(db.items("guild", 1, "giveaway")[0][0] == iid, "db items")

    # pure functions
    from core.utils import parse_duration, humanize, safe_url, swap
    from core.handlers_utility import safe_math
    from core.handlers_systems import level_from_xp
    check(parse_duration("1h30m") == 5400, "parse_duration")
    check(humanize(3661) == "1h 1m 1s", "humanize")
    check(safe_url("http://127.0.0.1/admin") is None, "ssrf loopback blocked")
    check(safe_math("2+3*4") == 14 and safe_math("__import__('os')") is None, "safe_math")
    check(level_from_xp(0)[0] == 0 and level_from_xp(100)[0] == 1, "level_from_xp")

    # load bot offline
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True
    bot = commands.Bot(command_prefix=",", intents=intents, help_command=None)
    bot.db = DB(os.path.join(tmp, "bot.db"))
    loaded = await load_all(bot)
    print("extensions:", len(loaded))

    tops = bot.tree.get_commands()
    print("top-level slash:", len(tops))
    check(len(tops) <= 100, "top-level <= 100")

    leaf_box = [0]
    max_size = 0
    max_name = ""
    for top in tops:
        data = top.to_dict(bot.tree)
        size = len(json.dumps(data, separators=(",", ":")))
        if size > max_size:
            max_size, max_name = size, top.name
        check(size <= 7800, "top /" + top.name + " size " + str(size))
        def walk(cmd, prefix):
            
            check(len(cmd.description or "") <= 100, "desc /" + prefix + cmd.name)
            if isinstance(cmd, discord.app_commands.Group):
                check(len(cmd.commands) <= 25, "group /" + prefix + cmd.name + " subcommands " + str(len(cmd.commands)))
                for sub in cmd.commands:
                    walk(sub, prefix + cmd.name + " ")
            else:
                leaf_box[0] += 1
        walk(top, "")
    leaf = leaf_box[0]
    print("leaf commands:", leaf)
    print("max top size:", max_size, "(" + max_name + ")")
    check(leaf >= 500, "leaf >= 500")

    # help catalog consistency
    from core.catalog import CATEGORIES
    check(len(CATEGORIES) == 25, "help categories = 25")
    check(all(len(c[3]) and sum(len(n) for _g, n in c[3]) > 0 for c in CATEGORIES), "help categories non-empty")
    catalog_leaf = sum(len(names) for _c, _i, _d, groups in CATEGORIES for _g, names in groups)
    print("catalog leaf:", catalog_leaf)
    check(catalog_leaf == leaf, "catalog matches slash leaf count")

    # branding / cleanliness scan
    banned = ["hed" + "wig", "cloned", "clone of", "inspired by", "stolen"]
    hits = []
    for root, _dirs, files in os.walk(BASE):
        if "__pycache__" in root or "assets" in root or "preview" in root:
            continue
        for fn in files:
            if fn.endswith((".py", ".md", ".txt", ".example")) and fn != "verify.py":
                text = open(os.path.join(root, fn), encoding="utf-8", errors="ignore").read().lower()
                for word in banned:
                    if word in text:
                        hits.append(fn + ":" + word)
    check(not hits, "no banned branding strings " + str(hits[:5]))
    check(os.path.exists(os.path.join(BASE, "LICENSE")), "licence file present (nyxora_xd)")

    # white accent
    from core.utils import ACCENT
    check(ACCENT == 0xFFFFFF, "white accent 0xFFFFFF")

    await bot.close()
    print("VERIFY " + ("FAILED: " + ", ".join(FAIL) if FAIL else "OK"))
    return 1 if FAIL else 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
