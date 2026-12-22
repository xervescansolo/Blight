# 🌑 Blight

**The void watches your server.**

> Blight by **nyxora_xd** — 789 commands · 25 categories · 400 custom emojis

Blight is an all-in-one Discord bot: security, moderation, music, tickets,
leveling, giveaways, voice channels, tracking and more — in a black & white
void theme. White accent, black badge, glowing white eyes.

- **789 commands** · 25 categories
- **400 custom emojis** (250 static + 150 animated) — flat pastel icons, transparent background, dark outline — uploaded automatically on first start
- Slash commands **and** prefix commands (default prefix `,`)
- Mention-as-prefix: `@Blight help`, `@Blight play <song>` — bare `@Blight` shows the prefix card
- User Install + Guild Install
- Components V2 container help menu with category dropdown
- Python 3.12 (also runs on 3.11)

## Categories

Security (Antinuke / Whitelist / Extraowner / Honeypot) · Moderation · Logging · Automod ·
Greet & Farewell · Leveling · Music · Giveaways · Voicemaster · Suggestions ·
Feedback · Staff · Tickets · Automation · Utility · Autopost · Selfrole ·
Tracking · Roleplay · LiveLeaderboard · Misc · Image & Meme Tools · Information ·
Economy & Social · Community

Full list: [COMMANDS.md](COMMANDS.md)

## Setup

1. Create an application in the Discord Developer Portal.
2. **Bot tab:** enable **Message Content**, **Server Members** and **Presence** intents. Copy the token.
3. **Installation tab:** enable **User Install** and **Guild Install**.
4. Copy `.env.example` to `.env` and fill in `DISCORD_TOKEN`, `CLIENT_ID`, `OWNER_IDS`.
5. Install and run:

```bash
pip install -r requirements.txt
python main.py
```

6. Invite the bot, drag its role above your staff roles, then run:
   - `,help` — help menu
   - `,antinuke enable` — server protection (owner / extra owners only)
   - `,automod setup` — automod + Discord AutoMod rules
   - `,logging setup` — log channels
   - `,ticket setup` then `,ticket panelsend` — support tickets
   - `,voicemaster setup` — join-to-create voice channels
   - `,honeypot setup` — honeypot trap channel for spam bots
   - `,economy daily` — coins, shop, jobs and games
   - `,confession setup` · `,birthday setup` · `,counter setup` · `,verify setup @role`
   - `,jail setup` · `,vanity setup @role <text>` · `,boost setup` · `,bump setup`

First start uploads the 400 custom emojis. Do not restart during that sync.

## Discord AutoMod badge

Blight uses Discord's real AutoMod API. Running `,automod setup` (or
`,automod enable`) in a server where the bot has **Manage Server** creates
actual Discord AutoMod rules — keyword preset (profanity / sexual content /
slurs), spam protection, and mention-spam protection — on top of Blight's
internal filters. `,automod disable` deletes those rules again.

This AutoMod API usage is what qualifies the app for Discord's
**"Uses AutoMod"** profile badge. The badge is granted by Discord
automatically and appears on the bot profile on its own; it may take some
time after the first rules are created. There is nothing extra to apply for —
just run `,automod setup` once in a server where the bot has Manage Server.

## Music

Music runs on a Lavalink node (a working default node is preconfigured in
`.env.example`). Commands: `,play`, `,queue`, `,skip`, `,pause`, `,loop`,
`,lyrics`, `,247` and more.

## Data

All settings live in `data/blight.db` (SQLite). Back up that file plus
`.env`, `emoji.py` and `emojis.json` when moving hosts. If emojis are already
uploaded, you can delete `assets/emojis/` and set `EMOJI_SYNC_ON_START=0`.

## Structure

```
main.py  config.py  emoji.py  handler.py  .env.example  requirements.txt
core/    database, help menu, systems, command actions, emoji sync
cogs/    one file per category + help + prefix aliases
data/    SQLite database (created on first run)
assets/  logo, banner, emojis (static + animated)
tools/   verify.py, make_emojis.py
```

Verify the build offline any time:

```bash
python tools/verify.py
```

## Honeypot trap

`,honeypot setup` creates a `#do-not-post-here` trap channel at the top of
the channel list with a pinned warning and two buttons: red **Ban Me** and
green **Hide Channel**. Real members press Hide Channel and the trap
disappears for them. Spam bots and hacked accounts post in every channel
they can reach, so they post in the trap too — and get caught instantly.

- Default catch action is **softban**: the account is DM'd an explanation
  plus a one-time rejoin invite, banned with the last 1 hour of messages
  deleted, then unbanned, so the real owner can secure the account and
  return. Change it with `,honeypot action ban|kick|timeout|logonly`
  (ban deletes up to 7 days of messages).
- The server owner, extra owners, admins, members with Manage
  Server/Messages, exempt roles (`,honeypot exempt add @role`) and bots
  never trip the trap.
- Catches are reported to `,honeypot logchannel`, else your logging
  channel, else the trap channel itself.
- `,honeypot channel #existing` uses your own channel as the trap,
  `,honeypot test` checks permissions/readiness, and
  `,honeypot enable|disable|reset` controls the system.
- Give the bot **Manage Channels**, **Manage Roles**, **Ban Members** and
  a role above the members it should catch.

## Information

Timezones (`,timezone set <city>`), keyword highlights with DM alerts (`,highlight add <word>`), name/avatar history with opt-out, seen, recent joins/leaves, boosters lost, join position, oldest/youngest accounts, urban/definition, bible/quran verses, hex colours, image compress, sysinfo and botinfo. All data is saved in `data/blight.db` (SQLite) and survives restarts; clear/opt-out commands delete your own records.

## Credits

Blight is made by **nyxora_xd**. Footer credit `Blight - nyxora_xd` appears
across the bot. If you use or share this code, keep the credit and the
licence notice — see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

## Licence

MIT — Copyright (c) 2026 Nyxora (nyxora_xd). See [LICENSE](LICENSE).
