import os

def _load_env():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

_load_env()

TOKEN = os.getenv("DISCORD_TOKEN", "")
CLIENT_ID = os.getenv("CLIENT_ID", "")
OWNER_IDS = {int(x) for x in os.getenv("OWNER_IDS", "").replace(",", " ").split() if x.isdigit()}
PREFIX = os.getenv("PREFIX", ",")
BOT_NAME = os.getenv("BOT_NAME", "Blight")
WEBSITE_URL = os.getenv("WEBSITE_URL", "")
SUPPORT_URL = os.getenv("SUPPORT_URL", "")
FOOTER = os.getenv("BOT_FOOTER", "Blight - nyxora_xd")
CREDIT = "nyxora_xd"  # Blight by nyxora_xd
EMOJI_SYNC_ON_START = os.getenv("EMOJI_SYNC_ON_START", "1") == "1"
SYNC_ON_START = os.getenv("SYNC_ON_START", "1") == "1"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
LAVALINK_HOST = os.getenv("LAVALINK_HOST", "lavalinkv4.serenetia.com")
LAVALINK_PORT = int(os.getenv("LAVALINK_PORT", "443") or 443)
LAVALINK_PASSWORD = os.getenv("LAVALINK_PASSWORD", "https://seretia.link/discord")
LAVALINK_SECURE = os.getenv("LAVALINK_SECURE", "1") == "1"

def guild_invite_url():
    cid = CLIENT_ID or "0"
    return ("https://discord.com/oauth2/authorize?client_id=" + cid +
            "&integration_type=0&scope=bot%20applications.commands&permissions=8")

def user_invite_url():
    cid = CLIENT_ID or "0"
    return ("https://discord.com/oauth2/authorize?client_id=" + cid +
            "&integration_type=1&scope=applications.commands")
