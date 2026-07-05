import discord
from discord.ext import commands
import yt_dlp
import asyncio

ydl_opts = {
    'format': 'bestaudio/best',
    'noplaylist': 'True',
    'quiet': True,
}

ffmpeg_options = {
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
    'options': '-vn',
}

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queues = {}
        self.loop = {}
        self.current_song = {}

    def check_queue(self, ctx):
        if self.loop.get(ctx.guild.id, False):
            if ctx.guild.id in self.current_song:
                if ctx.guild.id not in self.queues:
                    self.queues[ctx.guild.id] = []
                self.queues[ctx.guild.id].append(self.current_song[ctx.guild.id])

        if ctx.guild.id in self.queues and len(self.queues[ctx.guild.id]) > 0:
            next_song = self.queues[ctx.guild.id].pop(0)
            self.current_song[ctx.guild.id] = next_song
            voice_client = ctx.guild.voice_client

            if voice_client and voice_client.is_connected():
                voice_client.play(
                    discord.FFmpegPCMAudio(next_song['url'], **ffmpeg_options),
                    after=lambda e: self.bot.loop.call_soon_threadsafe(self.check_queue, ctx)
                )
                
                embed = discord.Embed(
                    title="⏭️ Memutar Lagu Selanjutnya",
                    description=f"[{next_song['title']}]({next_song.get('webpage', next_song['url'])})",
                    color=discord.Color.from_str("#1DB954")
                )
                
                coro = ctx.channel.send(embed=embed)
                asyncio.run_coroutine_threadsafe(coro, self.bot.loop)
        else:
            if ctx.guild.id in self.current_song:
                del self.current_song[ctx.guild.id]

    @commands.hybrid_command(name="play", description="Memutar musik dari YouTube")
    async def play(self, ctx, *, pencarian: str):
        await ctx.defer()


        if not ctx.author.voice:
            embed_err = discord.Embed(description="❌ Kamu harus masuk ke Voice Channel terlebih dahulu!", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed_err)
            return

        channel = ctx.author.voice.channel
        voice_client = ctx.voice_client

        if not voice_client:
            voice_client = await channel.connect()
        elif voice_client.channel != channel:
            await voice_client.move_to(channel)

        if not pencarian.startswith('http'):
            pencarian = f"ytsearch:{pencarian}"

        try:
            loop = self.bot.loop
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = await loop.run_in_executor(None, lambda: ydl.extract_info(pencarian, download=False))
                
                if 'entries' in info and len(info['entries']) > 0:
                    audio_url = info['entries'][0]['url']
                    title = info['entries'][0]['title']
                    webpage_url = info['entries'][0].get('webpage_url', audio_url)
                elif 'url' in info:
                    audio_url = info['url']
                    title = info['title']
                    webpage_url = info.get('webpage_url', audio_url)
                else:
                    raise Exception("Video atau URL tidak valid/tidak ditemukan")
                    
            song_info = {'url': audio_url, 'title': title, 'webpage': webpage_url}
            
        except Exception as e:
            print(f"Error musik: {e}")
            embed_err = discord.Embed(description="❌ Gagal menemukan atau memproses video YouTube.", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed_err)
            return

        embed = discord.Embed(color=discord.Color.from_str("#1DB954"))
        if self.bot.user.avatar:
            embed.set_author(name="Music Player", icon_url=self.bot.user.avatar.url)

        if voice_client.is_playing() or voice_client.is_paused():
            if ctx.guild.id not in self.queues:
                self.queues[ctx.guild.id] = []
            
            self.queues[ctx.guild.id].append(song_info)
            
            embed.description = f"📥 **Added to queue:**\n[{title}]({webpage_url})"
            embed.add_field(name="Posisi Antrean", value=f"Ke-{len(self.queues[ctx.guild.id])}", inline=True)
            embed.add_field(name="Diminta oleh", value=ctx.author.mention, inline=True)
            
            await ctx.send(embed=embed)
            
        else:
            if ctx.guild.id not in self.queues:
                self.queues[ctx.guild.id] = []
                
            self.current_song[ctx.guild.id] = song_info
                
            embed.description = f"🎶 **Sedang memutar:**\n[{title}]({webpage_url})"
            embed.add_field(name="Status", value="▶️ Playing", inline=True)
            embed.add_field(name="Diminta oleh", value=ctx.author.mention, inline=True)
            
            voice_client.play(
                discord.FFmpegPCMAudio(audio_url, **ffmpeg_options),
                after=lambda e: self.bot.loop.call_soon_threadsafe(self.check_queue, ctx)
            )
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="loop", description="Mengaktifkan/menonaktifkan loop antrean")
    async def loop(self, ctx):
        if ctx.guild.id not in self.loop:
            self.loop[ctx.guild.id] = False
            
        self.loop[ctx.guild.id] = not self.loop[ctx.guild.id]
        
        status = "aktif 🔁" if self.loop[ctx.guild.id] else "dinonaktifkan ➡️"
        embed = discord.Embed(
            description=f"**Loop Antrean** berhasil di**{status}**.",
            color=discord.Color.from_str("#1DB954") if self.loop[ctx.guild.id] else discord.Color.from_str("#ED4245")
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="queue", description="Melihat daftar antrean lagu")
    async def queue(self, ctx):
        embed = discord.Embed(title="🎶 Daftar Antrean Lagu", color=discord.Color.from_str("#5865F2"))
        
        description = ""
        if self.loop.get(ctx.guild.id, False):
            description += "🔁 **Loop Antrean Aktif**\n\n"
            
        if ctx.guild.id in self.queues and len(self.queues[ctx.guild.id]) > 0:
            queue_list = "\n".join([f"**{i+1}.** [{song['title']}]({song['webpage']})" for i, song in enumerate(self.queues[ctx.guild.id])])
            description += queue_list
            embed.description = description
        else:
            description += "📭 Antrean saat ini kosong."
            embed.description = description
            
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="skip", description="Melewati lagu yang sedang diputar")
    async def skip(self, ctx):
        voice_client = ctx.voice_client
        if voice_client and voice_client.is_playing():
            voice_client.stop() 
            embed = discord.Embed(description="⏭️ **Lagu berhasil dilewati!** Memutar antrean selanjutnya...", color=discord.Color.from_str("#5865F2"))
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(description="❌ Tidak ada musik yang sedang diputar.", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed)

    @commands.hybrid_command(name="stop", description="Menghentikan musik dan menghapus antrean")
    async def stop(self, ctx):
        voice_client = ctx.voice_client
        if voice_client and voice_client.is_playing():
            if ctx.guild.id in self.queues:
                self.queues[ctx.guild.id].clear()
            if ctx.guild.id in self.loop:
                self.loop[ctx.guild.id] = False
            if ctx.guild.id in self.current_song:
                del self.current_song[ctx.guild.id]
            voice_client.stop()
            embed = discord.Embed(description="⏹️ **Musik dihentikan** dan seluruh antrean telah dibersihkan.", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(description="❌ Tidak ada musik yang sedang diputar.", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed)
            
    @commands.hybrid_command(name="leave", description="Mengeluarkan bot dari Voice Channel")
    async def leave(self, ctx):
        voice_client = ctx.voice_client
        if voice_client:
            if ctx.guild.id in self.queues:
                self.queues[ctx.guild.id].clear()
            if ctx.guild.id in self.loop:
                self.loop[ctx.guild.id] = False
            if ctx.guild.id in self.current_song:
                del self.current_song[ctx.guild.id]
            await voice_client.disconnect()
            embed = discord.Embed(description="👋 **Berhasil keluar dari Voice Channel.** Sampai jumpa!", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(description="❌ Bot sedang tidak berada di Voice Channel.", color=discord.Color.from_str("#ED4245"))
            await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Music(bot))