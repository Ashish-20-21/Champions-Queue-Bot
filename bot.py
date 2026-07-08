import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
import os

from db_handler import register_player, get_player, get_player_stats, get_leaderboard, store_match

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="/", intents=intents)


@bot.event
async def on_ready():
    print(f"Bot is online: {bot.user}")
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print(f"Sync error: {e}")


# ========== SLASH COMMANDS ==========

@bot.tree.command(name="register", description="Register for Champion's Queue")
@app_commands.describe(uid="Your COD Mobile UID", ign="Your in-game name", region="Your region (NA/EU/ASIA/etc)")
async def register(interaction: discord.Interaction, uid: str, ign: str, region: str):
    discord_id = str(interaction.user.id)
    
    # Check if already registered
    existing = get_player(discord_id)
    if existing:
        await interaction.response.send_message(
            f"You're already registered as **{existing['ign']}** (UID: {existing['uid']})",
            ephemeral=True
        )
        return
    
    # Register new player
    success = register_player(discord_id, uid, ign, region)
    
    if success:
        await interaction.response.send_message(
            f"✅ **Registered successfully!**\n"
            f"IGN: `{ign}`\n"
            f"UID: `{uid}`\n"
            f"Region: `{region}`\n"
            f"Starting MMR: `1000` | Rank: `Recruit III`",
            ephemeral=True
        )
    else:
        await interaction.response.send_message(
            "❌ Registration failed. UID might already be in use.",
            ephemeral=True
        )


@bot.tree.command(name="stats", description="View your career statistics")
async def stats(interaction: discord.Interaction):
    discord_id = str(interaction.user.id)
    stats = get_player_stats(discord_id)
    
    if not stats:
        await interaction.response.send_message(
            "❌ You are not registered. Use `/register` first.",
            ephemeral=True
        )
        return
    
    # Build embed
    embed = discord.Embed(
        title=f"📊 {stats['ign']} - Career Stats",
        color=discord.Color.blue()
    )
    embed.add_field(name="Rank", value=stats['rank'], inline=True)
    embed.add_field(name="MMR", value=f"{stats['mmr']} (Peak: {stats['peak_mmr']})", inline=True)
    embed.add_field(name="Matches", value=f"{stats['total_matches']} (W{stats['wins']}/L{stats['losses']})", inline=True)
    embed.add_field(name="Win Rate", value=f"{stats['win_rate']}%", inline=True)
    embed.add_field(name="MVP Count", value=stats['mvp_count'], inline=True)
    embed.add_field(name="Reputation", value=stats['reputation'], inline=True)
    embed.add_field(name="Avg K/D", value=f"{stats['avg_kills']}/{stats['avg_deaths']} ({stats['avg_kd']})", inline=False)
    embed.add_field(name="Avg Damage", value=f"{stats['avg_damage']}", inline=True)
    embed.add_field(name="Avg Hill Time", value=f"{stats['avg_hill_time']}s", inline=True)
    
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="leaderboard", description="Top players by MMR")
async def leaderboard(interaction: discord.Interaction):
    players = get_leaderboard(10)
    
    if not players:
        await interaction.response.send_message("No players registered yet.", ephemeral=True)
        return
    
    embed = discord.Embed(
        title="🏆 Champion's Queue Leaderboard",
        description="Top players by MMR",
        color=discord.Color.gold()
    )
    
    for i, p in enumerate(players, 1):
        total = p['wins'] + p['losses']
        win_rate = round((p['wins'] / total * 100), 1) if total > 0 else 0
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"#{i}")
        embed.add_field(
            name=f"{medal} {p['ign']} | {p['rank']}",
            value=f"MMR: `{p['mmr']}` | W/L: {p['wins']}/{p['losses']} | MVP: {p['mvp_count']}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)


# ========== IMAGE DETECTION (for #results channel) ==========

@bot.event
async def on_message(message: discord.Message):
    # Ignore bot's own messages
    if message.author == bot.user:
        return
    
    # Check if message is in #results channel and has attachments
    if message.channel.name == "results" and message.attachments:
        for attachment in message.attachments:
            # Check if it's an image
            if attachment.content_type and attachment.content_type.startswith("image/"):
                print(f"📸 Image received from {message.author}: {attachment.filename}")
                await message.channel.send(
                    "📸 Scoreboard image received! Vision AI processing coming soon...",
                    reference=message
                )
                # TODO: Send to Vision AI → validate → store_match()
    
    # Process commands too
    await bot.process_commands(message)


# Run the bot
bot.run(os.getenv("DISCORD_BOT_TOKEN"))