
import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
GUILD_ID = os.getenv("GUILD_ID")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN environment variable is missing!")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.moderation = True

class GoonNetworkBot(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )

    async def setup_hook(self):
        if GUILD_ID and GUILD_ID.isdigit():
            guild = discord.Object(id=int(GUILD_ID))
            synced = await self.tree.sync(guild=guild)
            print(f"Synced {len(synced)} server commands.")
        else:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} global commands.")

bot = GoonNetworkBot()


@bot.event
async def on_ready():
    print("=" * 40)
    print(f"Bot: {bot.user}")
    print(f"Bot ID: {bot.user.id}")
    print(f"Servers: {len(bot.guilds)}")
    print("Goon Network Bot is ONLINE!")
    print("=" * 40)


@bot.command()
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! `{latency}ms`")


@bot.tree.command(
    name="ping",
    description="Check bot response time"
)
async def slash_ping(interaction: discord.Interaction):
    latency = round(bot.latency * 1000)

    await interaction.response.send_message(
        f"🏓 Pong! `{latency}ms`"
    )


@bot.tree.command(
    name="serverinfo",
    description="View server information"
)
async def serverinfo(interaction: discord.Interaction):
    guild = interaction.guild

    if guild is None:
        await interaction.response.send_message(
            "This command only works inside a server.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"{guild.name}",
        color=discord.Color.from_str("#A855F7")
    )

    embed.add_field(
        name="Members",
        value=str(guild.member_count),
        inline=True
    )

    embed.add_field(
        name="Server ID",
        value=str(guild.id),
        inline=True
    )

    embed.add_field(
        name="Created",
        value=discord.utils.format_dt(
            guild.created_at, style="D"
        ),
        inline=False
    )

    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    await interaction.response.send_message(embed=embed)


@bot.tree.command(
    name="botinfo",
    description="View bot information"
)
async def botinfo(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Goon Network Bot",
        description="Your all-in-one Discord server assistant.",
        color=discord.Color.from_str("#A855F7")
    )

    embed.add_field(
        name="Status",
        value="🟢 Online",
        inline=True
    )

    embed.add_field(
        name="Latency",
        value=f"{round(bot.latency * 1000)}ms",
        inline=True
    )

    embed.set_footer(text="Goon Network")

    await interaction.response.send_message(embed=embed)


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return

    print(f"Command error: {error}")

    await ctx.send(
        "❌ Something went wrong while running this command."
    )


bot.run(TOKEN)
