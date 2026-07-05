import discord
from services.user_tone import is_eclpss

async def handle(client: discord.Client, message: discord.Message) -> bool:
    if message.content.startswith('woi panggil'):
        if is_eclpss(message.author):
            orang_yang_ditag = [member for member in message.mentions if member != client.user]
            if orang_yang_ditag:
                target = orang_yang_ditag[0]
                await message.channel.send(f'Woi {target.mention}, lu dipanggil Tuan Muda Riri nih! Sini merapat!')
            else:
                await message.reply('Siapa yang mau dipanggil tuan muda? Tolong tag orangnya.')
        else:
            await message.reply('Lau sape nyuruh-nyuruh? Cuma Tuan Muda Riri yang bisa!')
        return True
    return False