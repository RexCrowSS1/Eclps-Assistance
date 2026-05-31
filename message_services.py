import discord

# Mengimport semua fungsi handle dari folder features
from features import pengumuman, panggil, kick, kata_kotor, apasih

class MessageService:
    @staticmethod
    async def handle_message(client: discord.Client, message: discord.Message):
        # Jalankan pengecekan pengumuman, jika COCOK, stop di sini.
        if await pengumuman.handle(client, message):
            return
            
        # Jika tidak cocok, lanjut cek fitur panggil
        if await panggil.handle(client, message):
            return
            
        # Jika tidak cocok, lanjut cek fitur kick
        if await kick.handle(client, message):
            return
            
        # Jika tidak cocok, terakhir cek fitur kata_kotor / sapaan
        if await kata_kotor.handle(client, message):
            return
        
        if await apasih.handle(client, message):
            return