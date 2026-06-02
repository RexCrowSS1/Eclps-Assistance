from logging import config
import config
import discord
import difflib

# Menyimpan status percakapan tiap user
status_percakapan = {}

async def handle(client: discord.Client, message: discord.Message) -> bool:
    # Abaikan pesan dari DM (harus di dalam server)
    if message.guild is None:
        return False

    user_id = message.author.id
    pesan = message.content.lower()
    kata_kata = pesan.split()

    status_saat_ini = status_percakapan.get(user_id)

    for kata in kata_kata:
        mirip = difflib.get_close_matches(kata, config.semua_kata, n=1, cutoff=0.75)
        
        if mirip:
            kata_terdeteksi = mirip[0]

    # 1. State: Sedang meminta maaf terus menerus
            if status_saat_ini == 'minta_maaf':
                if kata_terdeteksi in config.persetujuan:
                    await message.reply('Terimakasih sudah memaafkan saya, Tuan Muda.')
                    status_percakapan[user_id] = None
                elif kata_terdeteksi in config.tidak_persetujuan:
                    await message.reply('MAAF KAN AKU TUAN MUDA')
                else:
                    await message.reply('MAAF KAN AKU TUAN MUDA KUMOHON')
                return True

    # 2. State: Menunggu jawaban pertama setelah ditegur
            if status_saat_ini == 'menunggu_jawaban':
                if kata_terdeteksi in config.tidak_persetujuan:
                    await message.reply('Terimakasih tuan muda')
                    status_percakapan[user_id] = None
                elif kata_terdeteksi in config.persetujuan:
                    await message.reply('MAAF KAN AKU TUAN MUDA')
                    status_percakapan[user_id] = 'minta_maaf' 
                else:
                    status_percakapan[user_id] = None
                return True
    
            target_kata = ['apasih']
            for kata in kata_kata:
                mirip = difflib.get_close_matches(kata, target_kata, n=1, cutoff=0.75)
        
                if mirip:
                    if message.author.name != 'eclpss_.':
                        await message.reply('apasih..')
                    else:
                        await message.reply('Ampun tuan muda, ada yang salah kah?')
                        status_percakapan[user_id] = 'menunggu_jawaban'
            
                    return True
            
            return False