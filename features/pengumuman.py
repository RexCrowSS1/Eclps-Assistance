import discord

async def handle(client: discord.Client, message: discord.Message) -> bool:
    if message.content.startswith('woi pengumuman'):
        await message.channel.send('@everyone Ada pengumuman penting nih dari Tuan Muda Riri!')
        return True # Mengembalikan True artinya logika ini berhasil dijalankan
    return False