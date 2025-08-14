# bot/config.py

from core.config import settings

# Токен бота (SecretStr -> str)
TELEGRAM_TOKEN = (
    settings.TELEGRAM_TOKEN.get_secret_value()
    if settings.TELEGRAM_TOKEN
    else None
)

# Админы/владельцы
PROTECTED_ADMINS = settings.ADMIN_IDS           # список int
PERSONAL_CHAT_ID = settings.OWNER_ID            # главный админ

# Филиалы и их чаты/каналы
BRANCHES = settings.BRANCHES                    # список названий
BRANCH_CHATS = settings.BRANCH_CHATS            # dict: name -> int

# Канал публикаций
POST_CHANNEL_ID = settings.BROADCAST_CHANNEL_ID

# VK
VK_ACCESS_TOKEN = (
    settings.VK_ACCESS_TOKEN.get_secret_value()
    if settings.VK_ACCESS_TOKEN
    else None
)
VK_API_VERSION = settings.VK_API_VERSION
VK_GROUP_ID = settings.VK_GROUP_ID

# База данных клиентов
DB_PATH = "clients.db"
