import discord
import difflib
import config
from services.user_tone import is_eclpss


async def handle(client: discord.Client, message: discord.Message) -> bool:
    pesan = message.content.lower()
    kata_kata = pesan.split()

    # Logika Tag Kosong
    if client.user.mentioned_in(message) and len(kata_kata) == 1:
        if is_eclpss(message.author):
            await message.reply('Iya Tuan Muda Riri, Sang Pencipta bot. Aku sangat segan, ada yang bisa saya bantu?')
        else:
            await message.reply('Kenapa tag-tag?')
        return True

    # Logika Kata dan Sapaan
    for kata in kata_kata:
        mirip = difflib.get_close_matches(kata, config.semua_kata, n=1, cutoff=0.75)
        
        if mirip:
            kata_terdeteksi = mirip[0]

            if kata_terdeteksi in config.kata_kotor:
                await message.reply('*Muncung kau dasar biadab!*')
                return True
            
            elif kata_terdeteksi in config.panggilan:
                if client.user.mentioned_in(message):
                    if is_eclpss(message.author):
                        await message.reply('Ada apa, Tuan Muda Riri sang Pencipta? Aku sangat segan mendengar perintahmu.')
                    else:
                        await message.reply('Lau sape mpruy')
                elif is_eclpss(message.author):
                    await message.reply('Ada apa, Tuan Muda Riri sang Pencipta bot? Aku siap melayani.')
                else:
                    await message.reply('Apasih')
                return True
            
            elif kata_terdeteksi in config.sapaan:
                if is_eclpss(message.author):
                    await message.reply('Selamat datang, Tuan Muda Riri. Aku sungguh segan dan mengagumi sang pencipta.')
                else:
                    await message.reply('Ha')
                return True
    return False