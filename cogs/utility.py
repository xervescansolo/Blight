"""Utility commands."""
import discord
from discord.ext import commands
from core.actions import run

class UtilityCog(commands.Cog, name='Utility'):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_group(name='info', description='Utility commands')
    async def info_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Utility')

    @info_group.command(name='serverinfo', description='View server information')
    async def info_serverinfo(self, ctx):
        await run(ctx, 'Utility', 'info', 'serverinfo', {}, '')

    @info_group.command(name='userinfo', description='View user information')
    async def info_userinfo(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'userinfo', {'user': user}, '')

    @info_group.command(name='roleinfo', description='View role information')
    async def info_roleinfo(self, ctx, role: discord.Role = None):
        await run(ctx, 'Utility', 'info', 'roleinfo', {'role': role}, '')

    @info_group.command(name='channelinfo', description='View channel information')
    async def info_channelinfo(self, ctx, channel: discord.TextChannel = None):
        await run(ctx, 'Utility', 'info', 'channelinfo', {'channel': channel}, '')

    @info_group.command(name='vcinfo', description='View voice channel info')
    async def info_vcinfo(self, ctx):
        await run(ctx, 'Utility', 'info', 'vcinfo', {}, '')

    @info_group.command(name='accountage', description='View account age')
    async def info_accountage(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'accountage', {'user': user}, '')

    @info_group.command(name='lastseen', description='View last seen info')
    async def info_lastseen(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'lastseen', {'user': user}, '')

    @info_group.command(name='membercount', description='View member count')
    async def info_membercount(self, ctx):
        await run(ctx, 'Utility', 'info', 'membercount', {}, '')

    @info_group.command(name='boostcount', description='View boost count')
    async def info_boostcount(self, ctx):
        await run(ctx, 'Utility', 'info', 'boostcount', {}, '')

    @info_group.command(name='permissions', description='View member permissions')
    async def info_permissions(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'permissions', {'user': user}, '')

    @info_group.command(name='audit', description='View recent audit log')
    async def info_audit(self, ctx, amount: int = None):
        await run(ctx, 'Utility', 'info', 'audit', {'amount': amount}, 'mod')

    @info_group.command(name='avatar', description='View user avatar')
    async def info_avatar(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'avatar', {'user': user}, '')

    @info_group.command(name='banner', description='View user banner')
    async def info_banner(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'banner', {'user': user}, '')

    @info_group.command(name='guildbanner', description='View server banner')
    async def info_guildbanner(self, ctx):
        await run(ctx, 'Utility', 'info', 'guildbanner', {}, '')

    @info_group.command(name='profile', description='View profile card')
    async def info_profile(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'profile', {'user': user}, '')

    @info_group.command(name='pfp', description='Get profile picture')
    async def info_pfp(self, ctx, user: discord.Member = None):
        await run(ctx, 'Utility', 'info', 'pfp', {'user': user}, '')

    @info_group.command(name='support', description='Get support server link')
    async def info_support(self, ctx):
        await run(ctx, 'Utility', 'info', 'support', {}, '')

    @info_group.command(name='report', description='Report an issue to owners')
    async def info_report(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'info', 'report', {'text': text}, '')

    @info_group.command(name='invite', description='Get bot invite links')
    async def info_invite(self, ctx):
        await run(ctx, 'Utility', 'info', 'invite', {}, '')

    @info_group.command(name='stats', description='Bot statistics')
    async def info_stats(self, ctx):
        await run(ctx, 'Utility', 'info', 'stats', {}, '')

    @info_group.command(name='about', description='About Blight')
    async def info_about(self, ctx):
        await run(ctx, 'Utility', 'info', 'about', {}, '')

    @info_group.command(name='uptime', description='Bot uptime')
    async def info_uptime(self, ctx):
        await run(ctx, 'Utility', 'info', 'uptime', {}, '')

    @info_group.command(name='ping', description='Check bot latency')
    async def info_ping(self, ctx):
        await run(ctx, 'Utility', 'info', 'ping', {}, '')

    @info_group.command(name='customize', description='Customize bot profile fields')
    async def info_customize(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Utility', 'info', 'customize', {'text': text, 'text2': text2}, 'admin')

    @commands.hybrid_group(name='tools', description='Utility commands')
    async def tools_group(self, ctx):
        if ctx.invoked_subcommand is None:
            from core.help_ui import send_help
            await send_help(ctx, 'Utility')

    @tools_group.command(name='prefix', description='View or set prefix info')
    async def tools_prefix(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'prefix', {'text': text}, '')

    @tools_group.command(name='rolecreate', description='Create a role')
    async def tools_rolecreate(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'rolecreate', {'text': text}, 'manage_roles')

    @tools_group.command(name='roledelete', description='Delete a role')
    async def tools_roledelete(self, ctx, role: discord.Role = None):
        await run(ctx, 'Utility', 'tools', 'roledelete', {'role': role}, 'manage_roles')

    @tools_group.command(name='embed', description='Send an embed message')
    async def tools_embed(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Utility', 'tools', 'embed', {'text': text, 'text2': text2}, 'manage_messages')

    @tools_group.command(name='container', description='Send a container message')
    async def tools_container(self, ctx, text: str = "", text2: str = ""):
        await run(ctx, 'Utility', 'tools', 'container', {'text': text, 'text2': text2}, 'manage_messages')

    @tools_group.command(name='math', description='Calculate an expression')
    async def tools_math(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'math', {'text': text}, '')

    @tools_group.command(name='ip', description='Look up an IP address')
    async def tools_ip(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'ip', {'text': text}, '')

    @tools_group.command(name='lookup', description='Look up a host')
    async def tools_lookup(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'lookup', {'text': text}, '')

    @tools_group.command(name='whois', description='Domain whois lookup')
    async def tools_whois(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'whois', {'text': text}, '')

    @tools_group.command(name='abuse', description='IP abuse check')
    async def tools_abuse(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'abuse', {'text': text}, '')

    @tools_group.command(name='asn', description='ASN lookup')
    async def tools_asn(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'asn', {'text': text}, '')

    @tools_group.command(name='ptr', description='Reverse DNS lookup')
    async def tools_ptr(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'ptr', {'text': text}, '')

    @tools_group.command(name='subnet', description='Subnet calculator')
    async def tools_subnet(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'subnet', {'text': text}, '')

    @tools_group.command(name='pinghost', description='Ping a host')
    async def tools_pinghost(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'pinghost', {'text': text}, '')

    @tools_group.command(name='domain', description='Domain information')
    async def tools_domain(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'domain', {'text': text}, '')

    @tools_group.command(name='dns', description='DNS records lookup')
    async def tools_dns(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'dns', {'text': text}, '')

    @tools_group.command(name='ssl', description='SSL certificate check')
    async def tools_ssl(self, ctx, text: str = ""):
        await run(ctx, 'Utility', 'tools', 'ssl', {'text': text}, '')

async def setup(bot):
    await bot.add_cog(UtilityCog(bot))
