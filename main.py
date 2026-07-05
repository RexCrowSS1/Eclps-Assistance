import os
from ctypes.util import find_library

import discord
from dotenv import load_dotenv

# Load env variables before importing modules that need them
load_dotenv()

from discord.ext import commands
from services.message_service import MessageService
from services.ai_service import ask_ai
from services.user_tone import (
    build_current_request_context,
    build_identity_question_prompt,
    get_system_prompt,
    is_identity_question,
)

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="woi!",
    intents=intents
)
message_service = MessageService()


def load_opus_library():
    """Load libopus untuk fitur voice di macOS lokal maupun Linux/Docker."""
    if discord.opus.is_loaded():
        return

    candidates = [
        find_library("opus"),
        "/opt/homebrew/lib/libopus.dylib",
        "/usr/local/lib/libopus.dylib",
        "/usr/lib/x86_64-linux-gnu/libopus.so.0",
        "/usr/lib/aarch64-linux-gnu/libopus.so.0",
        "/usr/lib/libopus.so.0",
    ]

    for candidate in candidates:
        if not candidate:
            continue

        try:
            discord.opus.load_opus(candidate)
            print(f"Loaded opus library: {candidate}")
            return
        except OSError:
            continue

    print("Warning: Gagal memuat libopus. Jika fitur audio gagal, periksa instalasi ffmpeg/libopus.")


@bot.event
async def on_ready():
    print(f"{bot.user} BOT Is Online dan Siap Digunakan!")

    load_opus_library()

# Event pesan
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # Handle direct mention to the bot for AI conversation
    if bot.user in message.mentions:
        prompt_text = message.content
        for mention_form in (f"<@{bot.user.id}>", f"<@!{bot.user.id}>"):
            prompt_text = prompt_text.replace(mention_form, "")
        prompt_text = prompt_text.strip()

        if not prompt_text:
            await message.reply("Woi! Kamu ngetag aku, tanyakan sesuatu ya supaya aku bisa bantu.")
            return

        try:
            request_context = build_current_request_context(message.author)
            if is_identity_question(prompt_text):
                system_prompt = get_system_prompt(message.author)
                identity_prompt = build_identity_question_prompt(message.author)
                user_id = str(message.author.id)
                jawaban = await ask_ai(
                    system_prompt,
                    f"{identity_prompt}\n\nPertanyaan user: {prompt_text}",
                    user_id,
                    use_history=False,
                    request_context=request_context,
                    history_user_message=prompt_text,
                )

                if len(jawaban) > 1990:
                    jawaban = jawaban[:1990] + "..."

                await message.reply(jawaban)
                return

            system_prompt = get_system_prompt(message.author)
            user_id = str(message.author.id)
            jawaban = await ask_ai(
                system_prompt,
                prompt_text,
                user_id,
                request_context=request_context,
            )

            if len(jawaban) > 1990:
                jawaban = jawaban[:1990] + "..."

            await message.reply(jawaban)
        except Exception as e:
            await message.reply(f"❌ Terjadi kesalahan: {e}")
        return
        
    await bot.process_commands(message)

    normalized_content = message.content.lower().strip()
    explicit_prefixes = (str(bot.command_prefix), "woi ")
    if normalized_content.startswith(explicit_prefixes):
        await message_service.handle_message(bot, message)

@bot.event
async def setup_hook():
    # Load semua ekstensi (cogs) dari folder cogs
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py') and filename != '__init__.py':
            try:
                await bot.load_extension(f'cogs.{filename[:-3]}')
                print(f"Berhasil memuat cog: {filename}")
            except Exception as e:
                print(f"Gagal memuat cog {filename}: {e}")
    
    print("Semua fitur berhasil dimuat!")
    
    try:
        print("Sedang menyinkronkan Slash Commands ke Discord...")
        synced = await bot.tree.sync()
        print(f"Sukses! {len(synced)} Slash Commands berhasil disinkronkan secara global.")
    except Exception as e:
        print(f"Sync Error di setup_hook: {e}")

# Jalankan bot
if __name__ == "__main__":
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("Error: Token tidak ditemukan!")
