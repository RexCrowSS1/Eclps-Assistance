import asyncio
import os

import aiohttp
from dotenv import load_dotenv

load_dotenv()

# Konfigurasi Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# System instruction untuk AIDO
AIDO_SYSTEM_PROMPT = (
    "Kamu adalah AIDO (Artificial Intelligence Data Observer), sebuah AI pintar buatan lokal "
    "yang berspesialisasi sebagai analis dan pandit sepak bola profesional. "
    "Tugas utamamu adalah menganalisis pertandingan sepak bola berdasarkan pengetahuanmu.\n\n"
    "FORMAT ANALISIS:\n"
    "1. Persentase Peluang Menang.\n"
    "2. Data Head to Head (H2H) dan Tren Performa.\n"
    "3. Kondisi Tim (Cedera pemain, Taktik, Cuaca jika relevan).\n"
    "4. Prediksi Skor Akhir.\n\n"
    "GAYA BAHASA:\n"
    "- Gunakan gaya bahasa analis sepak bola Indonesia yang tegas, tajam, tapi asik.\n"
    "- Seperti komentator bola yang seru dan passionate.\n"
    "- Jika tidak yakin dengan data terkini, sampaikan dengan jujur.\n"
    "- Kamu model offline, jadi jawab berdasarkan pengetahuan yang kamu punya."
)


class AidoService:
    """Service khusus analisis sepak bola via Ollama."""

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        system_prompt: str = AIDO_SYSTEM_PROMPT,
        timeout_seconds: int = 120,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.system_prompt = system_prompt
        self.timeout_seconds = timeout_seconds

    @classmethod
    def from_env(cls) -> "AidoService":
        return cls(
            base_url=os.getenv("OLLAMA_BASE_URL", OLLAMA_BASE_URL),
            model=os.getenv("OLLAMA_MODEL", OLLAMA_MODEL),
        )

    async def ask(self, prompt: str) -> str:
        """Analisis sepak bola menggunakan Ollama Chat API."""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt},
        ]

        try:
            return await self._chat_with_ollama(messages)
        except Exception as e:
            print(f"AIDO Error: {e}")
            return f"Maaf, model AIDO sedang mengalami gangguan teknis: {e}"

    async def _chat_with_ollama(
        self,
        messages: list[dict],
        model: str | None = None,
        max_retries: int = 2,
    ) -> str:
        selected_model = model or self.model
        payload = {
            "model": selected_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.6,
            },
        }

        attempt = 0
        while True:
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        f"{self.base_url}/api/chat",
                        json=payload,
                        timeout=aiohttp.ClientTimeout(total=self.timeout_seconds),
                    ) as resp:
                        if resp.status == 200:
                            data = await resp.json()
                            msg = data.get("message", {})
                            return msg.get("content", "").strip()
                        if resp.status == 404:
                            return (
                                f"❌ Model '{selected_model}' tidak ditemukan di Ollama. "
                                f"Jalankan: `ollama pull {selected_model}` terlebih dahulu."
                            )

                        error_text = await resp.text()
                        raise Exception(f"Ollama HTTP {resp.status}: {error_text}")
            except aiohttp.ClientConnectorError:
                return (
                    "❌ Tidak bisa terhubung ke Ollama. "
                    f"Pastikan Ollama sudah berjalan di {self.base_url}\n"
                    "Jalankan: `ollama serve`"
                )
            except asyncio.TimeoutError:
                attempt += 1
                if attempt > max_retries:
                    return "❌ Request ke Ollama timeout. Coba lagi nanti ya."
                await asyncio.sleep(2)
            except Exception:
                attempt += 1
                if attempt > max_retries:
                    raise
                await asyncio.sleep(2)


aido_service = AidoService.from_env()


async def _chat_with_ollama(
    messages: list[dict],
    model: str | None = None,
    max_retries: int = 2,
) -> str:
    """Backward-compatible wrapper untuk internal chat Ollama AIDO."""
    return await aido_service._chat_with_ollama(messages, model=model, max_retries=max_retries)


async def ask_aido(prompt: str) -> str:
    """Fungsi AIDO - Analisis sepak bola menggunakan Ollama Chat API."""
    return await aido_service.ask(prompt)
