#!/usr/bin/env python3
"""
Verify bot.

Posts the verification panel and DMs new members the verify link.
Role granting happens in app.py after the OAuth callback.

Run:  python bot.py
"""
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:5000").rstrip("/")
TOKEN = os.getenv("DISCORD_BOT_TOKEN", "")
LINK_PATH = os.getenv("VERIFY_LINK_PATH", "/login")
if not LINK_PATH.startswith("/"):
    LINK_PATH = "/" + LINK_PATH
VERIFY_URL = f"{BASE_URL}{LINK_PATH}"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


class VerifyView(discord.ui.View):
    """One persistent blue Verify button that links to the web page."""

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(
            discord.ui.Button(
                label="Verify",
                emoji="\u2705",
                style=discord.ButtonStyle.link,
                url=VERIFY_URL,
            )
        )


@bot.event
async def on_ready():
    print(f"logged in as {bot.user} ({bot.user.id})")


@bot.event
async def on_member_join(member: discord.Member):
    try:
        await member.send(
            f"Welcome to **{member.guild.name}**!\n"
            f"To unlock the server, verify here: {VERIFY_URL}"
        )
    except discord.Forbidden:
        pass


@bot.command()
@commands.has_permissions(administrator=True)
async def panel(ctx: commands.Context):
    embed = discord.Embed(
        title="Server Verification",
        description=(
            "To gain access to the server, click **Verify** below.\n\n"
            "It only takes a few seconds."
        ),
        color=0x5865F2,
    )
    await ctx.send(embed=embed, view=VerifyView())


if __name__ == "__main__":
    bot.run(TOKEN)
