import discord
from services.user_tone import is_eclpss

async def handle(client: discord.Client, message: discord.Message) -> bool:
    if message.content.startswith('woi kick'):
        if message.guild is None:
            return True

        if is_eclpss(message.author):
            orang_yang_ditag = [member for member in message.mentions if member != client.user]
            if orang_yang_ditag:
                target = orang_yang_ditag[0]
                argumen = message.content.split(maxsplit=2)
                alasan_kick = argumen[2] if len(argumen) > 2 else "Tidak ada alasan."
                
                try:
                    await target.kick(reason=alasan_kick)
                    await message.channel.send(f'**MAMPUS!** {target.mention} di-kick oleh Tuan Muda Riri!\n**Alasan:** *{alasan_kick}*')
                except discord.Forbidden:
                    await message.reply('Gagal kick! Jabatan gua kalah tinggi atau kurang izin.')
            else:
                await message.reply('Siapa yang mau di-kick? Tolong tag orangnya.')
        else:
            await message.reply('Lu siapa berani nyuruh gua kick orang?')
        return True
    return False