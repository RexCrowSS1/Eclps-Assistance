# import os
# import discord
# from dotenv import load_dotenv
# from discord.ext import commands
# from message_services import MessageService
# from openai import OpenAI
# from services.ai_service import ask_ai

# # Load .env
# load_dotenv()
# TOKEN = os.getenv("DISCORD_TOKEN")

# # Intents
# intents = discord.Intents.default()
# intents.message_content = True

# # Bot
# bot = commands.Bot(
#     command_prefix="!",
#     intents=intents
# )

# # Event ketika bot online
# @bot.event
# async def on_ready():
#     print(f"{bot.user} BOT Is Online!")

#     try:
#         synced = await bot.tree.sync()
#         print(f"{len(synced)} slash command berhasil disinkronkan")
#     except Exception as e:
#         print(f"Sync Error: {e}")

# # Event pesan
# @bot.event
# async def on_message(message):
#     if message.author.bot:
#         return

#     await MessageService.handle_message(bot, message)

#     # Penting jika masih memakai prefix command
#     await bot.process_commands(message)

# # Slash Command
# @bot.tree.command(
#     name="ping",
#     description="Menampilkan latency bot"
# )
# async def ping(interaction: discord.Interaction):
#     await interaction.response.send_message(
#         f"Pong! {round(bot.latency * 1000)} ms"
#     )

# @bot.tree.command(
#     name="ai",
#     description="Tanya ECLPS AI"
# )
# async def ai(
#     interaction: discord.Interaction,
#     prompt: str
# ):

#     await interaction.response.defer()

#     answer = await ask_ai(prompt)

#     await interaction.followup.send(answer)
# # Jalankan bot
# if TOKEN:
#     bot.run(TOKEN)
# else:
#     print("Error: Token tidak ditemukan!")