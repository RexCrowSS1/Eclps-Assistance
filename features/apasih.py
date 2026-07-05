import config
import discord
import difflib
from services.user_tone import is_eclpss

status_percakapan = {}

async def handle(client: discord.Client, message: discord.Message) -> bool:
    if message.guild is None:
        return False

    user_id = message.author.id
    pesan = message.content.lower()
    kata_kata = pesan.split()
    status_saat_ini = status_percakapan.get(user_id)

    # 1. & 2. State: Cek apakah user sedang dalam state tertentu terlebih dahulu
    if status_saat_ini in ['minta_maaf', 'menunggu_jawaban']:
        for kata in kata_kata:
            mirip = difflib.get_close_matches(kata, config.semua_kata, n=1, cutoff=0.75)
            if mirip:
                kata_terdeteksi = mirip[0]
                
                # Handling state 'minta_maaf'
                if status_saat_ini == 'minta_maaf':
                    if kata_terdeteksi in config.persetujuan:
                        await message.reply('Terimakasih sudah memaafkan saya, Tuan Muda.')
                        status_percakapan[user_id] = None
                    elif kata_terdeteksi in config.tidak_persetujuan:
                        await message.reply('MAAF KAN AKU TUAN MUDA')
                    else:
                        await message.reply('MAAF KAN AKU TUAN MUDA KUMOHON')
                    return True
                
                # Handling state 'menunggu_jawaban'
                elif status_saat_ini == 'menunggu_jawaban':
                    if kata_terdeteksi in config.tidak_persetujuan:
                        await message.reply('Terimakasih tuan muda')
                        status_percakapan[user_id] = None
                    elif kata_terdeteksi in config.persetujuan:
                        await message.reply('MAAF KAN AKU TUAN MUDA')
                        status_percakapan[user_id] = 'minta_maaf'
                    else:
                        status_percakapan[user_id] = None
                    return True

    # 3. Pengecekan independen untuk kata "apasih"
    # Diletakkan di luar pengecekan state agar bisa merespons kapan saja
    target_kata = ['apasih']
    for kata in kata_kata:
        mirip_apasih = difflib.get_close_matches(kata, target_kata, n=1, cutoff=0.75)
        
        if mirip_apasih:
            if is_eclpss(message.author):
                await message.reply('Ampun Tuan Muda Riri, Sang Pencipta bot. Apa yang bisa aku perbaiki untukmu?')
                status_percakapan[user_id] = 'menunggu_jawaban'
            else:
                await message.reply('apasih..')
            
            return True

    # Jika tidak ada kondisi yang terpenuhi, kembalikan False
    return False