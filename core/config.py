# core/config.py
# Единая конфигурация: секреты/пароли и ID берём из окружения (.env).
# Никаких токенов/паролей/ID в коде.

from pydantic import BaseSettings, SecretStr, EmailStr, AnyUrl, validator
from typing import Optional, List
import json


def _parse_int_list(val: Optional[str]) -> List[int]:
    if not val:
        return []
    items = [x.strip() for x in val.split(",") if x.strip()]
    out: List[int] = []
    for it in items:
        try:
            out.append(int(it))
        except ValueError:
            continue
    return out


def _parse_branch_chats(val: Optional[str]) -> dict:
    """
    Ждём JSON-словарь: {"Филиал №1": -100111, "Филиал №2": -100222}
    """
    if not val:
        return {}
    try:
        data = json.loads(val)
        # фильтр по int
        return {k: int(v) for k, v in data.items()}
    except Exception:
        return {}


class Settings(BaseSettings):
    # ▶ Общие
    ENV: str = "development"
    DEBUG: bool = False

    # ▶ БД (если используешь)
    DATABASE_URL: Optional[AnyUrl] = None

    # ▶ Безопасность / JWT
    JWT_SECRET: SecretStr
    JWT_ALGO: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    # ▶ Telegram Bot
    # Из .env лучше хранить TELEGRAM_TOKEN, а тут маппим его в SecretStr
    TELEGRAM_TOKEN: Optional[SecretStr] = None

    # ▶ SMTP (почта)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: Optional[int] = 587
    SMTP_USE_TLS: bool = True
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[SecretStr] = None
    EMAIL_FROM: Optional[EmailStr] = None

    # ▶ CORS
    CORS_ALLOW_ORIGINS: List[str] = []

    # ▶ ID/доступы
    OWNER_ID: Optional[int] = None                 # главный админ
    ADMIN_IDS_RAW: Optional[str] = None            # "123,456"
    @property
    def ADMIN_IDS(self) -> List[int]:
        return _parse_int_list(self.ADMIN_IDS_RAW)

    LOG_CHAT_ID: Optional[int] = None
    ALERT_CHAT_ID: Optional[int] = None
    BROADCAST_CHANNEL_ID: Optional[int] = None

    # ▶ ВК (если используешь)
    VK_ACCESS_TOKEN: Optional[SecretStr] = None
    VK_API_VERSION: str = "5.199"
    VK_GROUP_ID: Optional[int] = None

    # ▶ Филиалы
    BRANCHES_RAW: Optional[str] = None             # "Филиал №1,Филиал №2"
    BRANCH_CHATS_JSON: Optional[str] = None        # JSON-словарь
    @property
    def BRANCHES(self) -> List[str]:
        return [x.strip() for x in (self.BRANCHES_RAW or "").split(",") if x.strip()]

    @property
    def BRANCH_CHATS(self) -> dict:
        return _parse_branch_chats(self.BRANCH_CHATS_JSON)

    # ▶ Интеграция Moyklass (analytics)
    MK_EMAIL: Optional[EmailStr] = None
    MK_PASSWORD: Optional[SecretStr] = None
    MK_API_KEY: Optional[SecretStr] = None

    @validator("JWT_SECRET")
    def _jwt_secret_strength(cls, v: SecretStr):
        if len(v.get_secret_value()) < 24:
            raise ValueError("JWT_SECRET слишком короткий (минимум 24 символа).")
        return v

    @validator("EMAIL_FROM")
    def _email_required_if_smtp(cls, v, values):
        if (values.get("SMTP_USERNAME") and values.get("SMTP_PASSWORD")) and not v:
            raise ValueError("EMAIL_FROM обязателен при использовании SMTP.")
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
