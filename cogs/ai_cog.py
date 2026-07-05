import discord
from discord.ext import commands
from services.ai_service import ask_ai, clear_history
from services.aido_service import ask_aido
from services.user_tone import (
    build_current_request_context,
    build_identity_question_prompt,
    get_system_prompt,
    is_identity_question,
)

class AICog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @discord.app_commands.command(name="ai", description="Tanya AI pintar tentang topik apa saja")
    async def ai(self, interaction: discord.Interaction, prompt: str):
        await interaction.response.defer()
        
        system_prompt = get_system_prompt(interaction.user)
        user_id = str(interaction.user.id)
        request_context = build_current_request_context(interaction.user)
        prompt_for_ai = prompt
        use_history = True
        if is_identity_question(prompt):
            identity_prompt = build_identity_question_prompt(interaction.user)
            prompt_for_ai = f"{identity_prompt}\n\nPertanyaan user: {prompt}"
            use_history = False
        
        try:
            jawaban = await ask_ai(
                system_prompt,
                prompt_for_ai,
                user_id,
                use_history=use_history,
                request_context=request_context,
                history_user_message=prompt,
            )
            if len(jawaban) > 1990:
                jawaban = jawaban[:1990] + "..."
            await interaction.followup.send(jawaban)
        except Exception as e:
            await interaction.followup.send(f"❌ Terjadi kesalahan: {e}")

    @discord.app_commands.command(name="aido", description="Analisis sepak bola dengan AIDO")
    async def aido(self, interaction: discord.Interaction, prompt: str):
        await interaction.response.defer()
        
        try:
            jawaban = await ask_aido(prompt)
            if len(jawaban) > 1990:
                jawaban = jawaban[:1990] + "..."
            await interaction.followup.send(jawaban)
        except Exception as e:
            await interaction.followup.send(f"❌ AIDO Error: {e}")

    @discord.app_commands.command(name="reset", description="Hapus memory percakapan AI (mulai obrolan baru)")
    async def reset(self, interaction: discord.Interaction):
        user_id = str(interaction.user.id)
        clear_history(user_id)
        await interaction.response.send_message("🧹 Memory percakapan kamu sudah dihapus. Kita mulai dari awal!")

async def setup(bot):
    await bot.add_cog(AICog(bot))
