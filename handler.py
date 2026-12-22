import os

BASE = os.path.dirname(os.path.abspath(__file__))

async def load_all(bot):
    loaded = []
    # core systems first
    await bot.load_extension("core.systems")
    loaded.append("core.systems")
    cogs_dir = os.path.join(BASE, "cogs")
    for filename in sorted(os.listdir(cogs_dir)):
        if filename.endswith(".py") and not filename.startswith("_"):
            ext = "cogs." + filename[:-3]
            await bot.load_extension(ext)
            loaded.append(ext)
    return loaded
