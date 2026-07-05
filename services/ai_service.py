import asyncio
import os
from collections import defaultdict, deque

import aiohttp
from dotenv import load_dotenv

load_dotenv()

# Konfigurasi Ollama
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# Memory percakapan per user (simpan 20 pesan terakhir)
MAX_HISTORY = 20


class OllamaAIService:
    """Service untuk chat Ollama dan memory percakapan per user."""

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        max_history: int = MAX_HISTORY,
        timeout_seconds: int = 120,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self._conversation_history: dict[str, deque[dict]] = defaultdict(
            lambda: deque(maxlen=max_history)
        )

    @classmethod
    def from_env(cls) -> "OllamaAIService":
        return cls(
            base_url=os.getenv("OLLAMA_BASE_URL", OLLAMA_BASE_URL),
            model=os.getenv("OLLAMA_MODEL", OLLAMA_MODEL),
            max_history=MAX_HISTORY,
        )

    def get_history(self, user_id: str) -> list[dict]:
        return list(self._conversation_history[user_id])

    def add_to_history(self, user_id: str, role: str, content: str):
        self._conversation_history[user_id].append({
            "role": role,
            "content": content,
        })

    def clear_history(self, user_id: str):
        self._conversation_history[user_id].clear()

    async def ask(
        self,
        system_prompt: str,
        user_message: str,
        user_id: str = "default",
        use_history: bool = True,
        request_context: str | None = None,
        history_user_message: str | None = None,
    ) -> str:
        """
        Fungsi utama untuk chat dengan AI via Ollama.
        Menyimpan riwayat percakapan per user agar bot terasa manusiawi.
        """
        try:
            messages = [{"role": "system", "content": system_prompt}]

            if use_history:
                messages.extend(self.get_history(user_id))

            if request_context:
                messages.append({"role": "system", "content": request_context})

            messages.append({"role": "user", "content": user_message})
            response = await self._chat_with_ollama(messages)

            self.add_to_history(user_id, "user", history_user_message or user_message)
            self.add_to_history(user_id, "assistant", response)

            return response
        except Exception as e:
            print(f"AI Error: {e}")
            return f"Maaf, terjadi kesalahan saat menghubungi AI (Ollama): {e}"

    async def _chat_with_ollama(
        self,
        messages: list[dict],
        model: str | None = None,
        max_retries: int = 2,
    ) -> str:
        """Mengirim percakapan ke Ollama Chat API dan mengembalikan respons."""
        selected_model = model or self.model
        payload = {
            "model": selected_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.8,
                "top_p": 0.9,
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


ai_service = OllamaAIService.from_env()


def get_history(user_id: str) -> list[dict]:
    """Ambil riwayat percakapan user."""
    return ai_service.get_history(user_id)


def add_to_history(user_id: str, role: str, content: str):
    """Tambah pesan ke riwayat percakapan user."""
    ai_service.add_to_history(user_id, role, content)


def clear_history(user_id: str):
    """Hapus riwayat percakapan user."""
    ai_service.clear_history(user_id)


async def _chat_with_ollama(
    messages: list[dict],
    model: str | None = None,
    max_retries: int = 2,
) -> str:
    """Backward-compatible wrapper untuk internal chat Ollama."""
    return await ai_service._chat_with_ollama(messages, model=model, max_retries=max_retries)


async def ask_ai(
    system_prompt: str,
    user_message: str,
    user_id: str = "default",
    use_history: bool = True,
    request_context: str | None = None,
    history_user_message: str | None = None,
) -> str:
    return await ai_service.ask(
        system_prompt,
        user_message,
        user_id=user_id,
        use_history=use_history,
        request_context=request_context,
        history_user_message=history_user_message,
    )
