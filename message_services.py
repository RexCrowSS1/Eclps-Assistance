import discord

# Mengimport semua fungsi handle dari folder features
from features import pengumuman, panggil, kick, kata_kotor, apasih

class MessageService:
    @staticmethod
    async def handle_message(client: discord.Client, message: discord.Message):
        # 1. PRIORITAS UTAMA: Cek fitur yang punya status percakapan (apasih)
        if await apasih.handle(client, message):
            return
            
        # 2. Jika tidak ada percakapan aktif, lanjut cek pengumuman
        if await pengumuman.handle(client, message):
            return
            
        # 3. Lanjut cek fitur panggil
        if await panggil.handle(client, message):
            return
            
        # 4. Lanjut cek fitur kick
        if await kick.handle(client, message):
            return
            
        # 5. Terakhir cek fitur kata_kotor
        if await kata_kotor.handle(client, message):
            return