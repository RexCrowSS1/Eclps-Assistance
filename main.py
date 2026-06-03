import os
import discord
from dotenv import load_dotenv
from discord.ext import commands
from message_services import MessageService

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="woi!",
    intents=intents
)

@bot.event
async def on_ready():
    print(f"{bot.user} BOT Is Online dan Siap Digunakan!")

# Event pesan
@bot.event
async def on_message(message):
    if message.author.bot:
        return
        
    await bot.process_commands(message)
    
    await MessageService.handle_message(bot, message)

# Slash Command Statis
@bot.tree.command(
    name="ping",
    description="Menampilkan latency bot"
)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"Pong! {round(bot.latency * 1000)} ms"
    )

@bot.tree.command(
    name="ai",
    description="Tanya AI"
)
async def ai(interaction: discord.Interaction, prompt: str):
    await interaction.response.send_message(
        f"Kamu bertanya: {prompt}"
    )


@bot.event
async def setup_hook():
    await bot.load_extension('features.youtubemus')
    print("Semua fitur berhasil dimuat!")
    
    try:
        print("Sedang menyinkronkan Slash Commands ke Discord...")
        synced = await bot.tree.sync()
        print(f"Sukses! {len(synced)} Slash Commands berhasil disinkronkan secara global.")
    except Exception as e:
        print(f"Sync Error di setup_hook: {e}")

# Jalankan bot
if TOKEN:
    bot.run(TOKEN)
else:
    print("Error: Token tidak ditemukan!")