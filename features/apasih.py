import discord
import difflib

status_percakapan = {}

async def handle(client: discord.Client, message: discord.Message) -> bool:
    if message.guild is None:
        return False

    user_id = message.author.id
    pesan = message.content.lower()
    kata_kata = pesan.split()

    if status_percakapan.get(user_id) == 'menunggu_jawaban':
        if 'gak ada' in pesan:
            await message.reply('Terimakasih tuan muda ')
            status_percakapan[user_id] = None
            return True
        else:
            status_percakapan[user_id] = None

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