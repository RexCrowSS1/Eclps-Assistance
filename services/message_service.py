import discord

# Mengimport semua fungsi handle dari folder features
from features import pengumuman, panggil, kick, kata_kotor, apasih


class MessageService:
    """Dispatcher fitur pesan berbasis urutan prioritas."""

    def __init__(self, handlers=None):
        self.handlers = handlers or [
            apasih,
            pengumuman,
            panggil,
            kick,
            kata_kotor,
        ]

    async def handle_message(self, client: discord.Client, message: discord.Message) -> bool:
        for handler in self.handlers:
            if await handler.handle(client, message):
                return True

        return False
