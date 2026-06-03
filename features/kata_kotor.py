import discord
import difflib
import config


async def handle(client: discord.Client, message: discord.Message) -> bool:
    pesan = message.content.lower()
    kata_kata = pesan.split()

    # Logika Tag Kosong
    if client.user.mentioned_in(message) and len(kata_kata) == 1:
        if message.author.name == 'eclpss_.':
            await message.reply('Iya tuan muda, ada yang bisa saya bantu?')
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
                    if message.author.name == 'eclpss_.':
                        await message.reply('Ada apa tuan muda saya akan terus membantu, apa yang kamu butuh kan sayang?')
                    else:
                        await message.reply('Lau sape mpruy')
                elif message.author.name == 'eclpss_.':
                    await message.reply('Ada apa tuan muda')
                else:
                    await message.reply('Apasih')
                return True
            
            elif kata_terdeteksi in config.sapaan:
                if message.author.name == 'eclpss_.':
                    await message.reply('Haii abangkyuuu')
                else:
                    await message.reply('Ha')
                return True
    return False