"""Economy, family, social fun and animal commands."""
import random
import time
from urllib.parse import quote

import aiohttp
import discord
from discord.ext import commands

from core.utils import send_card

SHOP = {
    "cookie": (50, "A tasty cookie"), "coffee": (120, "Fresh coffee"),
    "sword": (500, "A shiny sword"), "shield": (450, "A sturdy shield"),
    "crown": (2000, "A royal crown"), "gem": (1500, "A rare gem"),
    "pet": (1000, "A loyal pet"), "car": (8000, "A fast car"),
    "house": (25000, "A cozy house"), "rocket": (100000, "A rocket ship"),
}
JOBS = ["coder", "chef", "driver", "teacher", "artist", "farmer", "guard", "singer"]
TRUTHS = ["What is your biggest fear?", "What is the last lie you told?",
          "Who is your secret crush?", "What is your most embarrassing moment?",
          "What would you do with a million coins?"]
DARES = ["Send a funny selfie description in chat.", "Type the alphabet backwards.",
         "Compliment three people in this server.", "Sing a song in voice chat.",
         "Change your nickname to a fruit for one hour."]
JOKES = ["Why did the scarecrow win an award? He was outstanding in his field.",
         "I told my computer I needed a break. It said no problem, it would go to sleep.",
         "Why do cows have hooves instead of feet? Because they lactose."]
FACTS = ["Honey never spoils.", "Octopuses have three hearts.",
         "Bananas are berries, but strawberries are not.",
         "The Eiffel Tower grows taller in summer."]
ANIMAL_API = {
    "cat": "https://api.thecatapi.com/v1/images/search",
    "dog": "https://dog.ceo/api/breeds/image/random",
    "fox": "https://randomfox.ca/floof/",
    "duck": "https://random-d.uk/api/v2/random",
}


async def fetch_json(url):
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            async with s.get(url, headers={"User-Agent": "BlightBot/1.0"}) as r:
                if r.status >= 400:
                    return None
                return await r.json(content_type=None)
    except Exception:
        return None


class EconomySocial(commands.Cog, name="EconomySocial"):
    def __init__(self, bot):
        self.bot = bot

    @property
    def db(self):
        return self.bot.db

    # ---------- economy helpers ----------
    def bal(self, uid):
        return int(self.db.count("user", uid, "eco.wallet")), int(self.db.count("user", uid, "eco.bank"))

    def add(self, uid, amount, where="eco.wallet"):
        return int(self.db.incr("user", uid, where, amount))

    def cooldown(self, uid, key, seconds):
        last = self.db.user(uid, "eco.cd." + key, 0) or 0
        left = seconds - (time.time() - last)
        if left > 0:
            return int(left)
        self.db.set_user(uid, "eco.cd." + key, time.time())
        return 0

    async def need(self, ctx, amount):
        wallet, _bank = self.bal(ctx.author.id)
        if amount <= 0 or wallet < amount:
            await send_card(ctx, "🪙 Economy", "You need **" + str(amount) +
                            "** coins in your wallet. Balance: **" + str(wallet) + "**.")
            return False
        return True

    @commands.hybrid_group(name="economy", description="Coins, shop, jobs and games")
    async def eco(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.eco_balance(ctx)

    @eco.command(name="balance", description="View wallet and bank balance")
    async def eco_balance(self, ctx, user: discord.User = None):
        user = user or ctx.author
        wallet, bank = self.bal(user.id)
        await send_card(ctx, "🪙 Balance", "**" + str(user) + "**\nWallet: **" +
                        str(wallet) + "** coins\nBank: **" + str(bank) + "** coins")

    @eco.command(name="daily", description="Claim daily coins")
    async def eco_daily(self, ctx):
        left = self.cooldown(ctx.author.id, "daily", 86400)
        if left:
            await send_card(ctx, "🪙 Daily", "Come back in **" + str(left // 3600) + "h " +
                            str(left % 3600 // 60) + "m**.")
            return
        amount = random.randint(200, 500)
        self.add(ctx.author.id, amount)
        await send_card(ctx, "🪙 Daily", "You claimed **" + str(amount) + "** coins.")

    @eco.command(name="weekly", description="Claim weekly coins")
    async def eco_weekly(self, ctx):
        left = self.cooldown(ctx.author.id, "weekly", 604800)
        if left:
            await send_card(ctx, "🪙 Weekly", "Come back in **" + str(left // 86400) + "d " +
                            str(left % 86400 // 3600) + "h**.")
            return
        amount = random.randint(1000, 2500)
        self.add(ctx.author.id, amount)
        await send_card(ctx, "🪙 Weekly", "You claimed **" + str(amount) + "** coins.")

    @eco.command(name="work", description="Work your job for coins")
    async def eco_work(self, ctx):
        left = self.cooldown(ctx.author.id, "work", 3600)
        if left:
            await send_card(ctx, "🪙 Work", "Rest for **" + str(left // 60) + "m** more.")
            return
        job = self.db.user(ctx.author.id, "eco.job") or "coder"
        amount = random.randint(80, 300)
        self.add(ctx.author.id, amount)
        await send_card(ctx, "🪙 Work", "You worked as a **" + job + "** and earned **" +
                        str(amount) + "** coins.")

    @eco.command(name="job", description="Choose or view your job")
    async def eco_job(self, ctx, *, name: str = ""):
        if not name:
            await send_card(ctx, "🪙 Job", "Your job: **" +
                            (self.db.user(ctx.author.id, "eco.job") or "coder") +
                            "**\nJobs: " + ", ".join(JOBS))
            return
        if name.lower() not in JOBS:
            await send_card(ctx, "🪙 Job", "Pick one: " + ", ".join(JOBS), ephemeral=True)
            return
        self.db.set_user(ctx.author.id, "eco.job", name.lower())
        await send_card(ctx, "🪙 Job", "You are now a **" + name.lower() + "**.")

    @eco.command(name="beg", description="Beg for a few coins")
    async def eco_beg(self, ctx):
        left = self.cooldown(ctx.author.id, "beg", 600)
        if left:
            await send_card(ctx, "🪙 Beg", "Wait **" + str(left // 60) + "m**.")
            return
        amount = random.choice([0, 0, 10, 25, 50, 100])
        self.add(ctx.author.id, amount)
        await send_card(ctx, "🪙 Beg", "Someone gave you **" + str(amount) + "** coins." if amount
                        else "Nobody gave you anything.")

    @eco.command(name="crime", description="Risky crime for coins")
    async def eco_crime(self, ctx):
        left = self.cooldown(ctx.author.id, "crime", 7200)
        if left:
            await send_card(ctx, "🪙 Crime", "Lay low for **" + str(left // 60) + "m**.")
            return
        if random.random() < 0.55:
            amount = random.randint(150, 600)
            self.add(ctx.author.id, amount)
            await send_card(ctx, "🪙 Crime", "It worked. You got **" + str(amount) + "** coins.")
        else:
            fine = min(self.bal(ctx.author.id)[0], random.randint(50, 300))
            self.add(ctx.author.id, -fine)
            await send_card(ctx, "🪙 Crime", "You got caught and paid **" + str(fine) + "** coins.")

    @eco.command(name="rob", description="Try to rob another member wallet")
    async def eco_rob(self, ctx, user: discord.User):
        if user.id == ctx.author.id or user.bot:
            await send_card(ctx, "🪙 Rob", "Pick a real other member.", ephemeral=True)
            return
        left = self.cooldown(ctx.author.id, "rob", 7200)
        if left:
            await send_card(ctx, "🪙 Rob", "Wait **" + str(left // 60) + "m**.")
            return
        wallet, _b = self.bal(user.id)
        if wallet < 100:
            await send_card(ctx, "🪙 Rob", str(user) + " has too little in their wallet.")
            return
        if random.random() < 0.45:
            amount = random.randint(50, max(51, wallet // 3))
            self.add(user.id, -amount)
            self.add(ctx.author.id, amount)
            await send_card(ctx, "🪙 Rob", "You stole **" + str(amount) + "** coins from " + str(user) + ".")
        else:
            fine = min(self.bal(ctx.author.id)[0], 150)
            self.add(ctx.author.id, -fine)
            await send_card(ctx, "🪙 Rob", "Caught. You paid **" + str(fine) + "** coins fine.")

    @eco.command(name="pay", description="Pay coins to another member")
    async def eco_pay(self, ctx, user: discord.User, amount: int):
        if user.bot or user.id == ctx.author.id or not await self.need(ctx, amount):
            if user.bot or user.id == ctx.author.id:
                await send_card(ctx, "🪙 Pay", "Pick a real other member.", ephemeral=True)
            return
        self.add(ctx.author.id, -amount)
        self.add(user.id, amount)
        await send_card(ctx, "🪙 Pay", "Paid **" + str(amount) + "** coins to " + str(user) + ".")

    @eco.command(name="deposit", description="Deposit coins into your bank")
    async def eco_deposit(self, ctx, amount: int):
        if not await self.need(ctx, amount):
            return
        self.add(ctx.author.id, -amount)
        self.add(ctx.author.id, amount, "eco.bank")
        await send_card(ctx, "🪙 Deposit", "Deposited **" + str(amount) + "** coins.")

    @eco.command(name="withdraw", description="Withdraw coins from your bank")
    async def eco_withdraw(self, ctx, amount: int):
        _w, bank = self.bal(ctx.author.id)
        if amount <= 0 or bank < amount:
            await send_card(ctx, "🪙 Withdraw", "Bank balance: **" + str(bank) + "**.")
            return
        self.add(ctx.author.id, -amount, "eco.bank")
        self.add(ctx.author.id, amount)
        await send_card(ctx, "🪙 Withdraw", "Withdrew **" + str(amount) + "** coins.")

    @eco.command(name="shop", description="View the coin shop")
    async def eco_shop(self, ctx):
        lines = ["**" + k + "** — " + str(v[0]) + " coins · " + v[1] for k, v in SHOP.items()]
        await send_card(ctx, "🪙 Shop", "\n".join(lines))

    @eco.command(name="buy", description="Buy an item from the shop")
    async def eco_buy(self, ctx, *, item: str):
        item = item.lower().strip()
        if item not in SHOP:
            await send_card(ctx, "🪙 Buy", "Unknown item. See `,economy shop`.", ephemeral=True)
            return
        price = SHOP[item][0]
        if not await self.need(ctx, price):
            return
        self.add(ctx.author.id, -price)
        inv = self.db.user(ctx.author.id, "eco.inv", {}) or {}
        inv[item] = inv.get(item, 0) + 1
        self.db.set_user(ctx.author.id, "eco.inv", inv)
        await send_card(ctx, "🪙 Buy", "You bought **" + item + "** for " + str(price) + " coins.")

    @eco.command(name="sell", description="Sell an item for half price")
    async def eco_sell(self, ctx, *, item: str):
        item = item.lower().strip()
        inv = self.db.user(ctx.author.id, "eco.inv", {}) or {}
        if item not in SHOP or not inv.get(item):
            await send_card(ctx, "🪙 Sell", "You do not own that item.", ephemeral=True)
            return
        price = SHOP[item][0] // 2
        inv[item] -= 1
        if inv[item] <= 0:
            del inv[item]
        self.db.set_user(ctx.author.id, "eco.inv", inv)
        self.add(ctx.author.id, price)
        await send_card(ctx, "🪙 Sell", "Sold **" + item + "** for " + str(price) + " coins.")

    @eco.command(name="inventory", description="View your items")
    async def eco_inventory(self, ctx, user: discord.User = None):
        user = user or ctx.author
        inv = self.db.user(user.id, "eco.inv", {}) or {}
        text = "\n".join("**" + k + "** x" + str(v) for k, v in inv.items()) or "Empty."
        await send_card(ctx, "🪙 Inventory", "**" + str(user) + "**\n" + text)

    @eco.command(name="use", description="Use an item from your inventory")
    async def eco_use(self, ctx, *, item: str):
        item = item.lower().strip()
        inv = self.db.user(ctx.author.id, "eco.inv", {}) or {}
        if not inv.get(item):
            await send_card(ctx, "🪙 Use", "You do not own that item.", ephemeral=True)
            return
        if item in ("cookie", "coffee"):
            inv[item] -= 1
            if inv[item] <= 0:
                del inv[item]
            self.db.set_user(ctx.author.id, "eco.inv", inv)
            await send_card(ctx, "🪙 Use", "You enjoyed the **" + item + "**. Tasty.")
        else:
            await send_card(ctx, "🪙 Use", "You show off your **" + item + "**. Nice flex.")

    @eco.command(name="fish", description="Go fishing for coins")
    async def eco_fish(self, ctx):
        left = self.cooldown(ctx.author.id, "fish", 1800)
        if left:
            await send_card(ctx, "🎣 Fish", "Wait **" + str(left // 60) + "m**.")
            return
        catch = random.choice([("old boot", 5), ("small fish", 40), ("big fish", 120),
                               ("golden fish", 500), ("treasure chest", 1000)])
        self.add(ctx.author.id, catch[1])
        await send_card(ctx, "🎣 Fish", "You caught a **" + catch[0] + "** worth " + str(catch[1]) + " coins.")

    @eco.command(name="mine", description="Mine for coins and gems")
    async def eco_mine(self, ctx):
        left = self.cooldown(ctx.author.id, "mine", 1800)
        if left:
            await send_card(ctx, "⛏️ Mine", "Wait **" + str(left // 60) + "m**.")
            return
        ore = random.choice([("stone", 20), ("iron", 80), ("gold", 250), ("diamond", 800)])
        self.add(ctx.author.id, ore[1])
        await send_card(ctx, "⛏️ Mine", "You mined **" + ore[0] + "** worth " + str(ore[1]) + " coins.")

    @eco.command(name="slots", description="Play the slot machine")
    async def eco_slots(self, ctx, amount: int = 50):
        if not await self.need(ctx, amount):
            return
        icons = ["🍒", "🍋", "⭐", "💎", "7️⃣"]
        roll = [random.choice(icons) for _ in range(3)]
        if roll[0] == roll[1] == roll[2]:
            win = amount * 10
        elif len(set(roll)) == 2:
            win = amount * 2
        else:
            win = 0
        self.add(ctx.author.id, win - amount)
        await send_card(ctx, "🎰 Slots", " ".join(roll) + "\n" +
                        ("You won **" + str(win) + "** coins." if win else "You lost **" + str(amount) + "** coins."))

    @eco.command(name="blackjack", description="Play blackjack against the bot")
    async def eco_blackjack(self, ctx, amount: int = 50):
        if not await self.need(ctx, amount):
            return
        def hand():
            cards = [random.randint(2, 11), random.randint(2, 11)]
            while sum(cards) < 15:
                cards.append(random.randint(2, 11))
            return cards
        player, dealer = hand(), hand()
        p, d = sum(player), sum(dealer)
        if p > 21 or (d <= 21 and d > p):
            result, delta = "You lose.", -amount
        elif p == d:
            result, delta = "Draw, bet returned.", 0
        else:
            result, delta = "You win.", amount
        self.add(ctx.author.id, delta)
        await send_card(ctx, "🃏 Blackjack", "Your hand: " + str(player) + " = **" + str(p) +
                        "**\nDealer: " + str(dealer) + " = **" + str(d) + "**\n" + result)

    @eco.command(name="roulette", description="Bet on red, black or green")
    async def eco_roulette(self, ctx, color: str, amount: int = 50):
        color = color.lower()
        if color not in ("red", "black", "green"):
            await send_card(ctx, "🎡 Roulette", "Pick red, black or green.", ephemeral=True)
            return
        if not await self.need(ctx, amount):
            return
        landed = random.choices(["red", "black", "green"], weights=[18, 18, 1])[0]
        win = amount * (14 if color == "green" else 2) if landed == color else 0
        self.add(ctx.author.id, win - amount)
        await send_card(ctx, "🎡 Roulette", "Landed on **" + landed + "**. " +
                        ("You won **" + str(win) + "** coins." if win else "You lost **" + str(amount) + "** coins."))

    @eco.command(name="gamble", description="Gamble coins on a coin flip")
    async def eco_gamble(self, ctx, amount: int = 50):
        if not await self.need(ctx, amount):
            return
        win = random.random() < 0.48
        self.add(ctx.author.id, amount if win else -amount)
        await send_card(ctx, "🪙 Gamble", "You **won " + str(amount * 2) + "** coins." if win
                        else "You lost **" + str(amount) + "** coins.")

    @eco.command(name="richest", description="Richest members leaderboard")
    async def eco_richest(self, ctx):
        rows = self.db.top("user", "eco.wallet", 10)
        lines = []
        for i, (uid, n) in enumerate(rows, 1):
            user = self.bot.get_user(int(uid))
            lines.append(str(i) + ". **" + (str(user) if user else uid) + "** — " + str(int(n)) + " coins")
        await send_card(ctx, "🪙 Richest", "\n".join(lines) or "No economy data yet.")

    @eco.command(name="portfolio", description="View your stock portfolio")
    async def eco_portfolio(self, ctx):
        stocks = self.db.user(ctx.author.id, "eco.stocks", {}) or {}
        if not stocks:
            await send_card(ctx, "📈 Portfolio", "No stocks yet. Use `,economy stocks buy <symbol> <amount>`.")
            return
        lines = []
        for sym, data in stocks.items():
            price = self.stock_price(sym)
            lines.append("**" + sym + "** x" + str(data["shares"]) + " · now " +
                         str(price) + " coins/share · value " + str(price * data["shares"]))
        await send_card(ctx, "📈 Portfolio", "\n".join(lines))

    def stock_price(self, symbol):
        seed = int(time.time() // 3600) + sum(ord(c) for c in symbol.upper()) * 7919
        return 50 + (seed * 2654435761 % 950)

    @eco.command(name="stocks", description="Buy or sell pretend stocks")
    async def eco_stocks(self, ctx, action: str, symbol: str, shares: int = 1):
        symbol = symbol.upper()[:6]
        price = self.stock_price(symbol)
        stocks = self.db.user(ctx.author.id, "eco.stocks", {}) or {}
        if action.lower() == "buy":
            cost = price * shares
            if shares <= 0 or not await self.need(ctx, cost):
                return
            self.add(ctx.author.id, -cost)
            cur = stocks.get(symbol, {"shares": 0})
            cur["shares"] += shares
            stocks[symbol] = cur
            self.db.set_user(ctx.author.id, "eco.stocks", stocks)
            await send_card(ctx, "📈 Stocks", "Bought **" + str(shares) + " " + symbol +
                            "** at " + str(price) + " coins each.")
        elif action.lower() == "sell":
            cur = stocks.get(symbol, {"shares": 0})
            if shares <= 0 or cur["shares"] < shares:
                await send_card(ctx, "📈 Stocks", "You do not own that many shares.", ephemeral=True)
                return
            cur["shares"] -= shares
            if cur["shares"] <= 0:
                stocks.pop(symbol, None)
            else:
                stocks[symbol] = cur
            self.db.set_user(ctx.author.id, "eco.stocks", stocks)
            self.add(ctx.author.id, price * shares)
            await send_card(ctx, "📈 Stocks", "Sold **" + str(shares) + " " + symbol +
                            "** at " + str(price) + " coins each.")
        else:
            await send_card(ctx, "📈 Stocks", "**" + symbol + "** price: **" + str(price) +
                            "** coins/share. Use buy or sell.")

    # ---------- family ----------
    @commands.hybrid_group(name="family", description="Marriage and family system")
    async def fam(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.fam_tree(ctx)

    @fam.command(name="marry", description="Propose marriage to a member")
    async def fam_marry(self, ctx, user: discord.User):
        if user.bot or user.id == ctx.author.id:
            await send_card(ctx, "💍 Family", "Pick a real other member.", ephemeral=True)
            return
        if self.db.user(ctx.author.id, "fam.partner") or self.db.user(user.id, "fam.partner"):
            await send_card(ctx, "💍 Family", "One of you is already married.")
            return
        self.db.set_user(user.id, "fam.proposal", ctx.author.id)
        await send_card(ctx, "💍 Proposal", str(ctx.author.mention) + " proposed to " +
                        str(user.mention) + ". They can accept with `,family accept`.")

    @fam.command(name="accept", description="Accept a marriage proposal")
    async def fam_accept(self, ctx):
        proposer = self.db.user(ctx.author.id, "fam.proposal")
        if not proposer:
            await send_card(ctx, "💍 Family", "No proposal waiting for you.")
            return
        self.db.set_user(ctx.author.id, "fam.partner", proposer)
        self.db.set_user(proposer, "fam.partner", ctx.author.id)
        self.db.delete("user", ctx.author.id, "fam.proposal")
        await send_card(ctx, "💍 Married", "<@" + str(proposer) + "> and " +
                        str(ctx.author.mention) + " are now married.")

    @fam.command(name="decline", description="Decline a marriage proposal")
    async def fam_decline(self, ctx):
        self.db.delete("user", ctx.author.id, "fam.proposal")
        await send_card(ctx, "💍 Family", "Proposal declined.")

    @fam.command(name="divorce", description="Divorce your partner")
    async def fam_divorce(self, ctx):
        partner = self.db.user(ctx.author.id, "fam.partner")
        if not partner:
            await send_card(ctx, "💍 Family", "You are not married.")
            return
        self.db.delete("user", ctx.author.id, "fam.partner")
        self.db.delete("user", partner, "fam.partner")
        await send_card(ctx, "💍 Divorce", "You divorced <@" + str(partner) + ">.")

    @fam.command(name="partner", description="View your partner")
    async def fam_partner(self, ctx, user: discord.User = None):
        user = user or ctx.author
        partner = self.db.user(user.id, "fam.partner")
        await send_card(ctx, "💍 Partner", "**" + str(user) + "** is married to <@" +
                        str(partner) + ">." if partner else "**" + str(user) + "** is single.")

    @fam.command(name="adopt", description="Adopt a member as your child")
    async def fam_adopt(self, ctx, user: discord.User):
        if user.bot or user.id == ctx.author.id:
            await send_card(ctx, "👨‍👩‍👧 Family", "Pick a real other member.", ephemeral=True)
            return
        parents = self.db.user(user.id, "fam.parents", []) or []
        if ctx.author.id in parents or len(parents) >= 2:
            await send_card(ctx, "👨‍👩‍👧 Family", "They already have two parents or you are one.")
            return
        parents.append(ctx.author.id)
        self.db.set_user(user.id, "fam.parents", parents)
        kids = self.db.user(ctx.author.id, "fam.children", []) or []
        if user.id not in kids:
            kids.append(user.id)
            self.db.set_user(ctx.author.id, "fam.children", kids)
        await send_card(ctx, "👨‍👩‍👧 Adopted", str(ctx.author.mention) + " adopted " + str(user.mention) + ".")

    @fam.command(name="disown", description="Disown an adopted child")
    async def fam_disown(self, ctx, user: discord.User):
        kids = self.db.user(ctx.author.id, "fam.children", []) or []
        if user.id not in kids:
            await send_card(ctx, "👨‍👩‍👧 Family", "They are not your child.")
            return
        kids.remove(user.id)
        self.db.set_user(ctx.author.id, "fam.children", kids)
        parents = self.db.user(user.id, "fam.parents", []) or []
        if ctx.author.id in parents:
            parents.remove(ctx.author.id)
            self.db.set_user(user.id, "fam.parents", parents)
        await send_card(ctx, "👨‍👩‍👧 Family", "You disowned " + str(user.mention) + ".")

    @fam.command(name="children", description="List adopted children")
    async def fam_children(self, ctx, user: discord.User = None):
        user = user or ctx.author
        kids = self.db.user(user.id, "fam.children", []) or []
        await send_card(ctx, "👨‍👩‍👧 Children", "\n".join("<@" + str(k) + ">" for k in kids) or "No children.")

    @fam.command(name="parents", description="List parents")
    async def fam_parents(self, ctx, user: discord.User = None):
        user = user or ctx.author
        parents = self.db.user(user.id, "fam.parents", []) or []
        await send_card(ctx, "👨‍👩‍👧 Parents", "\n".join("<@" + str(p) + ">" for p in parents) or "No parents set.")

    @fam.command(name="tree", description="View your family tree")
    async def fam_tree(self, ctx, user: discord.User = None):
        user = user or ctx.author
        partner = self.db.user(user.id, "fam.partner")
        parents = self.db.user(user.id, "fam.parents", []) or []
        kids = self.db.user(user.id, "fam.children", []) or []
        await send_card(ctx, "👨‍👩‍👧 Family tree", "**" + str(user) + "**\nPartner: " +
                        ("<@" + str(partner) + ">" if partner else "single") +
                        "\nParents: " + (", ".join("<@" + str(p) + ">" for p in parents) or "none") +
                        "\nChildren: " + (", ".join("<@" + str(k) + ">" for k in kids) or "none"))

    # ---------- social fun ----------
    @commands.hybrid_group(name="social", description="Fun social commands and reputation")
    async def soc(self, ctx):
        if ctx.invoked_subcommand is None:
            await send_card(ctx, "✨ Social", "Try `,social ship`, `,social truth`, `,social meme`.")

    @soc.command(name="ship", description="Ship two members together")
    async def soc_ship(self, ctx, user: discord.User, other: discord.User = None):
        other = other or ctx.author
        score = (user.id + other.id) % 101
        await send_card(ctx, "💘 Ship", str(other.mention) + " + " + str(user.mention) +
                        " = **" + str(score) + "%** compatible.")

    @soc.command(name="truth", description="Get a truth question")
    async def soc_truth(self, ctx):
        await send_card(ctx, "🤔 Truth", random.choice(TRUTHS))

    @soc.command(name="dare", description="Get a dare")
    async def soc_dare(self, ctx):
        await send_card(ctx, "🔥 Dare", random.choice(DARES))

    @soc.command(name="meme", description="Get a random meme")
    async def soc_meme(self, ctx):
        data = await fetch_json("https://meme-api.com/gimme")
        if data and data.get("url"):
            await send_card(ctx, "😂 " + str(data.get("title", "Meme"))[:80],
                            str(data["url"]), thumbnail=data["url"])
        else:
            await send_card(ctx, "😂 Meme", "Meme service is unavailable right now.")

    @soc.command(name="rizz", description="Get a smooth pickup line")
    async def soc_rizz(self, ctx, user: discord.User = None):
        lines = ["Are you a magician? Whenever I look at you, everyone else disappears.",
                 "Do you have a map? I keep getting lost in your eyes.",
                 "Is your name Wi-Fi? Because I am really feeling the connection."]
        target = (str(user.mention) + " ") if user else ""
        await send_card(ctx, "😎 Rizz", target + random.choice(lines))

    @soc.command(name="pickup", description="Get a pickup line")
    async def soc_pickup(self, ctx):
        await self.soc_rizz(ctx)

    @soc.command(name="joke", description="Get a joke")
    async def soc_joke(self, ctx):
        data = await fetch_json("https://official-joke-api.appspot.com/random_joke")
        if data and data.get("setup"):
            await send_card(ctx, "😂 Joke", data["setup"] + "\n||" + data.get("punchline", "") + "||")
        else:
            await send_card(ctx, "😂 Joke", random.choice(JOKES))

    @soc.command(name="fact", description="Get a random fact")
    async def soc_fact(self, ctx):
        data = await fetch_json("https://uselessfacts.jsph.pl/api/v2/facts/random?language=en")
        await send_card(ctx, "💡 Fact", (data or {}).get("text") or random.choice(FACTS))

    @soc.command(name="advice", description="Get random advice")
    async def soc_advice(self, ctx):
        data = await fetch_json("https://api.adviceslip.com/advice")
        text = ((data or {}).get("slip") or {}).get("advice") or "Take a deep breath and keep going."
        await send_card(ctx, "💡 Advice", text)

    @soc.command(name="hack", description="Fake hack a member for fun")
    async def soc_hack(self, ctx, user: discord.User):
        await send_card(ctx, "💻 Hack", "Hacking " + str(user.mention) + "...\n" +
                        "IP: 127.0.0.1 · Password: hunter2 · Status: **just a joke, nothing real**.")

    @soc.command(name="howgay", description="Fun percentage meter")
    async def soc_howgay(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "🌈 Meter", str(user.mention) + " is **" +
                        str(user.id % 101) + "%** fabulous today. (joke meter)")

    @soc.command(name="howdumb", description="Fun percentage meter")
    async def soc_howdumb(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "🧠 Meter", str(user.mention) + " scored **" +
                        str((user.id // 7) % 101) + "%** on the silly meter. (joke meter)")

    @soc.command(name="rep", description="Give reputation to a member")
    async def soc_rep(self, ctx, user: discord.User):
        if user.bot or user.id == ctx.author.id:
            await send_card(ctx, "⭐ Rep", "Pick a real other member.", ephemeral=True)
            return
        left = self.cooldown(ctx.author.id, "rep", 86400)
        if left:
            await send_card(ctx, "⭐ Rep", "You can give rep again in **" + str(left // 3600) + "h**.")
            return
        total = int(self.db.incr("user", user.id, "social.rep", 1))
        await send_card(ctx, "⭐ Rep", str(user.mention) + " now has **" + str(total) + "** reputation.")

    @soc.command(name="profilebio", description="Set or view your profile bio")
    async def soc_bio(self, ctx, *, text: str = ""):
        if text:
            self.db.set_user(ctx.author.id, "social.bio", text[:200])
            await send_card(ctx, "✨ Profile", "Bio saved.")
        else:
            await send_card(ctx, "✨ Profile", self.db.user(ctx.author.id, "social.bio") or "No bio set.")

    @soc.command(name="like", description="Like a member profile")
    async def soc_like(self, ctx, user: discord.User):
        if user.bot or user.id == ctx.author.id:
            await send_card(ctx, "♥ Like", "Pick a real other member.", ephemeral=True)
            return
        total = int(self.db.incr("user", user.id, "social.likes", 1))
        await send_card(ctx, "♥ Like", str(user.mention) + " has **" + str(total) + "** profile likes.")

    @soc.command(name="likes", description="View profile likes and rep")
    async def soc_likes(self, ctx, user: discord.User = None):
        user = user or ctx.author
        await send_card(ctx, "♥ Profile", "**" + str(user) + "**\nLikes: **" +
                        str(int(self.db.count("user", user.id, "social.likes"))) +
                        "**\nRep: **" + str(int(self.db.count("user", user.id, "social.rep"))) +
                        "**\nBio: " + (self.db.user(user.id, "social.bio") or "none"))

    # ---------- animals ----------
    @commands.hybrid_group(name="animal", description="Cute animal pictures and facts")
    async def ani(self, ctx):
        if ctx.invoked_subcommand is None:
            await self.ani_cat(ctx)

    async def _animal(self, ctx, name):
        url = None
        if name in ANIMAL_API:
            data = await fetch_json(ANIMAL_API[name])
            if isinstance(data, list) and data:
                url = data[0].get("url")
            elif isinstance(data, dict):
                url = data.get("message") or data.get("image") or data.get("url")
        if not url:
            data = await fetch_json("https://some-random-api.com/animal/" + quote(name))
            if data:
                url = data.get("image")
        if url:
            await send_card(ctx, "🐾 " + name.title(), url, thumbnail=url)
        else:
            await send_card(ctx, "🐾 " + name.title(), "Animal service is unavailable right now.")

    @ani.command(name="cat", description="Random cat picture")
    async def ani_cat(self, ctx):
        await self._animal(ctx, "cat")

    @ani.command(name="dog", description="Random dog picture")
    async def ani_dog(self, ctx):
        await self._animal(ctx, "dog")

    @ani.command(name="fox", description="Random fox picture")
    async def ani_fox(self, ctx):
        await self._animal(ctx, "fox")

    @ani.command(name="panda", description="Random panda picture")
    async def ani_panda(self, ctx):
        await self._animal(ctx, "panda")

    @ani.command(name="bird", description="Random bird picture")
    async def ani_bird(self, ctx):
        await self._animal(ctx, "bird")

    @ani.command(name="bunny", description="Random bunny picture")
    async def ani_bunny(self, ctx):
        await self._animal(ctx, "bunny")

    @ani.command(name="duck", description="Random duck picture")
    async def ani_duck(self, ctx):
        await self._animal(ctx, "duck")

    @ani.command(name="bear", description="Random bear picture")
    async def ani_bear(self, ctx):
        await self._animal(ctx, "bear")

    @ani.command(name="pig", description="Random pig picture")
    async def ani_pig(self, ctx):
        await self._animal(ctx, "pig")

    @ani.command(name="sheep", description="Random sheep picture")
    async def ani_sheep(self, ctx):
        await self._animal(ctx, "sheep")

    @ani.command(name="snake", description="Random snake picture")
    async def ani_snake(self, ctx):
        await self._animal(ctx, "snake")

    @ani.command(name="squirrel", description="Random squirrel picture")
    async def ani_squirrel(self, ctx):
        await self._animal(ctx, "squirrel")

    @ani.command(name="redpanda", description="Random red panda picture")
    async def ani_redpanda(self, ctx):
        await self._animal(ctx, "red_panda")

    @ani.command(name="possum", description="Random possum picture")
    async def ani_possum(self, ctx):
        await self._animal(ctx, "possum")

    @ani.command(name="fact", description="Random animal fact")
    async def ani_fact(self, ctx, name: str = "cat"):
        data = await fetch_json("https://some-random-api.com/animal/" + quote(name.lower()))
        fact = (data or {}).get("fact") or random.choice(FACTS)
        await send_card(ctx, "🐾 Animal fact", fact)

    @ani.command(name="pfp", description="Random anime profile picture")
    async def ani_pfp(self, ctx, kind: str = "anime"):
        data = await fetch_json("https://api.waifu.pics/sfw/waifu")
        url = (data or {}).get("url")
        if url:
            await send_card(ctx, "🖼️ Random pfp", url, thumbnail=url)
        else:
            await send_card(ctx, "🖼️ Random pfp", "Picture service is unavailable right now.")


async def setup(bot):
    await bot.add_cog(EconomySocial(bot))
