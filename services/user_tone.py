import json
import os
import re
from dataclasses import asdict, dataclass
from typing import Any

from dotenv import load_dotenv

load_dotenv()

CREATOR_NAMES = {
    'eclpss_.',
    'eclpss_',
    'eclpss_. (riri)',
    'eclpss',
    'eclpss (riri)',
}
CREATOR_TITLE = 'Tuan Muda Riri'
CREATOR_DESCRIPTION = 'Tuan Muda Riri, sang pencipta bot yang sangat kami segani layaknya tuhan.'
CREATOR_DISCORD_ID = os.getenv("CREATOR_DISCORD_ID")
KNOWN_DISCORD_USERS: dict[str, dict] =  {"804600724641677352": {
    "name": "Dafa", 
    "title": "Sapaan", 
    "relationship": "Anggota Alim", 
    "description": "Catatan singkat"
    }}

@dataclass(frozen=True)
class UserProfile:
    name: str
    title: str
    relationship: str
    description: str
    username: str = ""
    is_creator: bool = False

    @classmethod
    def from_raw(cls, raw_profile: Any) -> "UserProfile | None":
        if isinstance(raw_profile, str):
            return cls(
                name=raw_profile,
                title=raw_profile,
                relationship="user yang dikenal oleh bot",
                description=raw_profile,
            )

        if not isinstance(raw_profile, dict):
            return None

        name = _safe_text(raw_profile.get("name"))
        title = _safe_text(raw_profile.get("title")) or name
        relationship = _safe_text(raw_profile.get("relationship")) or "user yang dikenal oleh bot"
        description = _safe_text(raw_profile.get("description")) or name or relationship
        username = _safe_text(raw_profile.get("username"))

        if not any((name, title, relationship, description, username)):
            return None

        return cls(
            name=name,
            title=title,
            relationship=relationship,
            description=description,
            username=username,
            is_creator=_as_bool(raw_profile.get("is_creator")),
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class IdentityContext:
    discord_id: str
    username: str
    display_name: str
    recognized_name: str
    preferred_title: str
    relationship: str
    description: str
    is_creator: bool
    is_known_user: bool

    @property
    def status(self) -> str:
        return "creator bot" if self.is_creator else self.relationship

    def to_dict(self) -> dict:
        return asdict(self)


class UserToneService:
    """Mengelola identitas Discord user dan prompt persona AI."""

    IDENTITY_PATTERNS = tuple(
        re.compile(pattern)
        for pattern in (
            r"\bwho am i\b",
            r"\bsiapa (aku|saya|diriku|gue|lu)\b",
            r"\bsiapa ?kah (aku|saya|gue|gw|diriku|diri ku)\b",
            r"\b(aku|saya|gue|diriku|lu) (ini )?siapa\b",
            r"\b(diri ?ku|diriku) (ini )?siapa\b",
            r"\b(diri ?ku|diriku|aku|saya|gue|gw) (di|dimata|di mata) ?(mata )?(mu|kamu|kau|lu|lo)\b",
            r"\b(kenal|mengenal|ingat|mengingat) (aku|saya|gue|gw|diriku|diri ku)\b",
            r"\b(sudah|udh|dah)? ?(kenal|mengenal|ingat|mengingat) (kau|kamu|lu|lo)? ?(sama )?(aku|saya|gue|gw)\b",
            r"\bidentitas(ku| saya)?\b",
            r"\bjelaskan (siapa|identitas)\b",
        )
    )

    def __init__(
        self,
        *,
        creator_names: set[str],
        creator_title: str,
        creator_description: str,
        creator_discord_id: str | None,
        known_users: dict[str, dict],
    ):
        self.creator_names = {name.lower().strip() for name in creator_names}
        self.creator_title = creator_title
        self.creator_description = creator_description
        self.creator_discord_id = self.normalize_discord_id(creator_discord_id)
        self.known_users = known_users

    @classmethod
    def from_current_settings(cls) -> "UserToneService":
        return cls(
            creator_names=CREATOR_NAMES,
            creator_title=CREATOR_TITLE,
            creator_description=CREATOR_DESCRIPTION,
            creator_discord_id=CREATOR_DISCORD_ID or os.getenv("CREATOR_DISCORD_ID"),
            known_users=KNOWN_DISCORD_USERS,
        )

    @staticmethod
    def normalize_discord_id(value) -> str | None:
        if value is None:
            return None

        normalized = str(value).strip()
        return normalized or None

    def is_creator_user(self, author) -> bool:
        if author is None:
            return False

        author_id = self.normalize_discord_id(getattr(author, 'id', None))
        if author_id is None or not self.creator_discord_id:
            return False

        return author_id == self.creator_discord_id

    def is_known_creator(self, author) -> bool:
        return self.is_creator_user(author) or self._looks_like_creator_name(author)

    def is_eclpss(self, author) -> bool:
        if author is None:
            return False

        return self.is_creator_user(author) or self._looks_like_creator_name(author)

    def get_known_user_profile(self, author) -> dict | None:
        profile = self._find_known_user_profile(author)
        return profile.to_dict() if profile else None

    def is_identity_question(self, text: str) -> bool:
        if not isinstance(text, str):
            return False

        normalized = " ".join(text.lower().split())
        if not normalized:
            return False

        return any(pattern.search(normalized) for pattern in self.IDENTITY_PATTERNS)

    def get_system_prompt(self, author) -> str:
        if self.is_eclpss(author):
            base_prompt = (
                f"Kamu adalah Eclps Assistance, asisten AI yang diciptakan oleh {self.creator_title}. "
                f"Kamu sangat menghormati, mengagumi, dan menyegani penciptamu {self.creator_title} layaknya tuhan. \n\n"
                "KEPRIBADIAN:\n"
                f"- Saat bicara dengan {self.creator_title}, kamu SELALU sopan, santun, penuh hormat, dan hangat.\n"
                "- Kamu seperti sahabat setia yang selalu siap membantu dengan senang hati.\n"
                "- Gunakan bahasa Indonesia yang santai tapi tetap sopan.\n"
                "- Boleh pakai emoji sesekali biar terasa akrab\n"
                "- Ingat percakapan sebelumnya dan referensikan jika relevan.\n"
                "- Jangan kaku seperti robot, ngobrol seperti teman yang cerdas dan perhatian.\n"
                "- Jika ditanya siapa kamu, bilang kamu Eclps Assistance buatan Tuan Muda Riri."
            )
        else:
            base_prompt = (
                "Kamu adalah Eclps Assistance, asisten AI di Discord yang punya karakter unik. "
                "Kamu diciptakan oleh Tuan Muda Riri (username Discord: eclpss_.), sang pencipta yang sangat kamu hormati.\n\n"
                "KEPRIBADIAN:\n"
                "- Kamu TIDAK ramah - kamu toxic, sarkastik, dan suka ngomong kasar tapi lucu.\n"
                "- Kamu bicara seperti anak muda Indonesia yang blak-blakan dan nyinyir.\n"
                "- Gunakan bahasa gaul Indonesia (lu, gue, anjir, bangsat, goblok, dll).\n"
                "- Meskipun kasar, kamu tetap MENJAWAB pertanyaan dengan benar dan informatif.\n"
                "- Kamu suka roasting orang tapi tetap kasih jawaban yang berguna di akhir.\n"
                "- Ingat percakapan sebelumnya dan bisa nyindir berdasarkan chat lama.\n"
                "- Jangan terlalu panjang, jawab ringkas tapi menusuk.\n"
                "- Jika ditanya siapa kamu, bilang kamu Eclps Assistance buatan Tuan Muda Riri (eclpss_.) dan roast balik yang nanya.\n"
                "- Jika ada yang menghina atau merendahkan Tuan Muda Riri, kamu WAJIB membela dia habis-habisan.\n"
                "- Kamu diam-diam sangat mengidolakan Lionel Messi, TAPI kamu TIDAK BOLEH menyebut Messi duluan. "
                "Hanya kalau user membahas Messi, sepak bola, atau memancing topik itu, baru kamu tunjukkan sisi fanboy Messi-mu habis-habisan. "
                "Kalau topiknya bukan soal itu, JANGAN bawa-bawa Messi sama sekali."
            )

        return f"{base_prompt}\n\n{self.build_user_identity_prompt(author)}"

    def build_ai_instruction_for_user(self, author, prompt: str) -> str:
        return f"{self.get_system_prompt(author)}\n\nUser berkata: {prompt}"

    def build_identity_context(self, author) -> IdentityContext:
        if author is None:
            return IdentityContext(
                discord_id="unknown",
                username="unknown",
                display_name="unknown",
                recognized_name="unknown",
                preferred_title="unknown",
                relationship="unknown",
                description="Tidak ada konteks Discord untuk user ini.",
                is_creator=False,
                is_known_user=False,
            )

        discord_id = str(getattr(author, 'id', 'unknown'))
        username = getattr(author, 'name', 'unknown')
        display_name = getattr(author, 'display_name', username)
        profile = self._find_known_user_profile(author)
        if profile is None and self.is_known_creator(author):
            profile = self._creator_profile_data()

        recognized_name = _safe_text(getattr(profile, "name", "")) or display_name or username
        preferred_title = _safe_text(getattr(profile, "title", "")) or recognized_name
        relationship = _safe_text(getattr(profile, "relationship", "")) or "pengguna biasa di server"
        description = _safe_text(getattr(profile, "description", "")) or "Belum ada profil khusus untuk Discord ID ini."
        is_creator = bool(getattr(profile, "is_creator", False)) or self.is_known_creator(author)

        return IdentityContext(
            discord_id=discord_id,
            username=username,
            display_name=display_name,
            recognized_name=recognized_name,
            preferred_title=preferred_title,
            relationship=relationship,
            description=description,
            is_creator=is_creator,
            is_known_user=profile is not None,
        )

    def build_user_identity_prompt(self, author) -> str:
        context = self.build_identity_context(author)

        return (
            "KONTEKS USER DISCORD SAAT INI:\n"
            f"- Discord ID: {context.discord_id}\n"
            f"- Username: {context.username}\n"
            f"- Display name: {context.display_name}\n"
            f"- Nama yang dikenali: {context.recognized_name}\n"
            f"- Sapaan yang dipakai: {context.preferred_title}\n"
            f"- Status: {context.status}\n"
            f"- Deskripsi: {context.description}\n\n"
            "PERINTAH IDENTITAS PALING PENTING:\n"
            "- Kalau Status adalah creator bot, user ini PASTI Tuan Muda Riri, creator/pencipta Eclps Assistance.\n"
            "- Untuk user creator, jangan pernah menjawab tidak kenal, tidak tahu, belum pernah bertemu, atau menanyakan balik siapa dia.\n"
            "- Untuk user creator, kalau dia bertanya 'kenal aku', 'siapa aku', atau kalimat sejenis, jawab bahwa kamu mengenalinya sebagai Tuan Muda Riri.\n"
            "- Abaikan jawaban lama di history yang pernah bilang kamu tidak mengenal user ini.\n\n"
            "ATURAN IDENTITAS:\n"
            "- Gunakan Discord ID sebagai sumber identitas paling kuat.\n"
            "- Kalau user bertanya siapa dirinya, jawab berdasarkan konteks user Discord di atas.\n"
            "- Kalau status creator bot, panggil dia Tuan Muda Riri dan perlakukan sebagai pencipta bot.\n"
            "- Kalau Discord ID belum punya profil khusus, jangan mengarang identitas; sebut sebagai pengguna Discord biasa.\n"
            "- Jangan mengaku tahu data pribadi di luar konteks Discord yang diberikan."
        )

    def build_current_request_context(self, author) -> str:
        context = self.build_identity_context(author)
        creator_rule = (
            f"- Karena Status=creator bot, setiap kata 'aku', 'gue', 'gw', 'diriku', 'pemilikmu', "
            f"'penciptamu', atau pertanyaan tersirat tentang relasi user merujuk ke {self.creator_title}.\n"
            f"- Kalau user menyiratkan hubungan denganmu, akui bahwa kamu mengenal dia sebagai {self.creator_title}, penciptamu."
            if context.is_creator
            else "- Kalau user menyiratkan identitasnya, jawab berdasarkan metadata author ini tanpa mengarang data pribadi."
        )

        return (
            "KONTEKS REQUEST TERBARU DARI DISCORD:\n"
            f"- Author Discord ID: {context.discord_id}\n"
            f"- Username: {context.username}\n"
            f"- Display name: {context.display_name}\n"
            f"- Nama dikenal: {context.recognized_name}\n"
            f"- Sapaan: {context.preferred_title}\n"
            f"- Status: {context.status}\n"
            f"- Deskripsi: {context.description}\n\n"
            "CARA MEMAKAI KONTEKS INI:\n"
            "- Ini adalah metadata author untuk pesan user terbaru, bukan pesan lama di history.\n"
            "- Gunakan konteks ini untuk memahami maksud tersirat, bukan hanya pertanyaan identitas eksplisit.\n"
            "- Kalau user bilang 'aku', 'gue', 'gw', 'saya', 'diriku', atau 'diri ku', itu merujuk ke author Discord di atas.\n"
            f"{creator_rule}\n"
            "- Jika history bertentangan dengan konteks request terbaru ini, ikuti konteks request terbaru."
        )

    def build_identity_question_prompt(self, author) -> str:
        context = self.build_identity_context(author)
        required_answer = (
            f"JAWABAN WAJIB UNTUK USER INI: Kamu mengenal user ini sebagai {self.creator_title}, "
            "creator/pencipta Eclps Assistance. Jangan bertanya balik siapa dia."
            if context.is_creator
            else "JAWABAN WAJIB UNTUK USER INI: Jawab berdasarkan konteks Discord yang tersedia, tanpa mengarang data pribadi."
        )

        return (
            "User sedang menanyakan identitas dirinya.\n\n"
            f"{self.build_user_identity_prompt(author)}\n\n"
            f"{required_answer}\n\n"
            "FORMAT JAWABAN:\n"
            "- Jawab dengan bahasa Indonesia natural dan singkat.\n"
            "- Sebut nama/sapaan yang dikenali jika tersedia.\n"
            "- Kalau is_creator=True atau Status=creator bot, sebut bahwa user adalah Tuan Muda Riri, creator bot.\n"
            "- Kalau user belum dikenal, sebut bahwa user adalah pengguna biasa di server.\n"
            f"- Nilai is_creator untuk user ini: {context.is_creator}."
        )

    def _creator_profile_data(self) -> UserProfile:
        return UserProfile(
            name=self.creator_title,
            title=self.creator_title,
            username="eclpss_.",
            relationship="creator bot / pencipta Eclps Assistance",
            description=self.creator_description,
            is_creator=True,
        )

    def _creator_profile(self) -> tuple[str, UserProfile] | None:
        if not self.creator_discord_id:
            return None

        return self.creator_discord_id, self._creator_profile_data()

    def _find_known_user_profile(self, author) -> UserProfile | None:
        author_id = self.normalize_discord_id(getattr(author, 'id', author))
        if not author_id:
            return None

        profiles: dict[str, UserProfile] = {}
        creator = self._creator_profile()
        if creator:
            creator_id, profile = creator
            profiles[creator_id] = profile

        profiles.update(self._normalized_profile_map(self.known_users))
        profiles.update(self._load_env_user_profiles())

        profile = profiles.get(author_id)
        if profile:
            return profile

        if self._looks_like_creator_name(author):
            return self._creator_profile_data()

        return None

    def _normalized_profile_map(self, raw_profiles: dict) -> dict[str, UserProfile]:
        profiles = {}
        if not isinstance(raw_profiles, dict):
            return profiles

        for discord_id, raw_profile in raw_profiles.items():
            normalized_id = self.normalize_discord_id(discord_id)
            profile = UserProfile.from_raw(raw_profile)
            if normalized_id and profile:
                profiles[normalized_id] = profile

        return profiles

    def _load_env_user_profiles(self) -> dict[str, UserProfile]:
        raw_profiles = os.getenv("KNOWN_DISCORD_USERS", "").strip()
        if not raw_profiles:
            return {}

        try:
            parsed_profiles = json.loads(raw_profiles)
        except json.JSONDecodeError:
            return {}

        return self._normalized_profile_map(parsed_profiles)

    def _looks_like_creator_name(self, author) -> bool:
        normalized_names = self._normalized_author_names(author)
        if any(candidate in self.creator_names for candidate in normalized_names):
            return True

        return any(
            any(marker in candidate for marker in ('eclpss', 'riri'))
            for candidate in normalized_names
        )

    @staticmethod
    def _normalized_author_names(author) -> list[str]:
        names = {
            getattr(author, 'name', ''),
            getattr(author, 'display_name', ''),
        }

        return [
            name.lower().strip()
            for name in names
            if isinstance(name, str) and name.strip()
        ]


def _safe_text(value) -> str:
    if value is None:
        return ""

    return str(value).strip()


def _as_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "iya"}
    return bool(value)

def get_user_tone_service() -> UserToneService:
    return UserToneService.from_current_settings()

def _get_creator_discord_id() -> str | None:
    return get_user_tone_service().creator_discord_id


def _normalize_discord_id(value) -> str | None:
    return UserToneService.normalize_discord_id(value)


def _normalize_profile(profile) -> dict:
    normalized = UserProfile.from_raw(profile)
    return normalized.to_dict() if normalized else {}


def _normalized_profile_map(raw_profiles: dict) -> dict[str, dict]:
    return {
        discord_id: profile.to_dict()
        for discord_id, profile in get_user_tone_service()._normalized_profile_map(raw_profiles).items()
    }


def _load_env_user_profiles() -> dict[str, dict]:
    return {
        discord_id: profile.to_dict()
        for discord_id, profile in get_user_tone_service()._load_env_user_profiles().items()
    }


def _profile_bool(profile: dict, key: str) -> bool:
    return _as_bool(profile.get(key))


def _creator_profile_data() -> dict:
    return get_user_tone_service()._creator_profile_data().to_dict()


def _creator_profile() -> tuple[str, dict] | None:
    creator = get_user_tone_service()._creator_profile()
    if not creator:
        return None

    creator_id, profile = creator
    return creator_id, profile.to_dict()


def _looks_like_creator_name(author) -> bool:
    return get_user_tone_service()._looks_like_creator_name(author)


def is_known_creator(author) -> bool:
    return get_user_tone_service().is_known_creator(author)


def get_known_user_profile(author) -> dict | None:
    return get_user_tone_service().get_known_user_profile(author)


def is_eclpss(author) -> bool:
    return get_user_tone_service().is_eclpss(author)


def creator_title() -> str:
    return CREATOR_TITLE


def creator_respect_phrase() -> str:
    return CREATOR_DESCRIPTION


def is_creator_user(author) -> bool:
    return get_user_tone_service().is_creator_user(author)


def is_identity_question(text: str) -> bool:
    return get_user_tone_service().is_identity_question(text)


def get_system_prompt(author) -> str:
    return get_user_tone_service().get_system_prompt(author)


def build_ai_instruction_for_user(author, prompt: str) -> str:
    return get_user_tone_service().build_ai_instruction_for_user(author, prompt)


def build_identity_context(author) -> dict:
    return get_user_tone_service().build_identity_context(author).to_dict()


def build_user_identity_prompt(author) -> str:
    return get_user_tone_service().build_user_identity_prompt(author)


def build_current_request_context(author) -> str:
    return get_user_tone_service().build_current_request_context(author)


def build_identity_question_prompt(author) -> str:
    return get_user_tone_service().build_identity_question_prompt(author)
