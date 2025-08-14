# 🎉 BirthdayCCI

**BirthdayCCI** — Telegram-бот и аналитическая система для работы с клиентами, поздравления с днями рождения, напоминания и интеграция с CRM Moyklass.

---

## 📌 Возможности

- 📅 Автоматическое поздравление клиентов с днём рождения.
- 🔔 Напоминания (одноразовые и повторяющиеся).
- 📊 Интеграция с **Moyklass API** для получения статистики:
  - посещаемость
  - абонементы
  - финансовые отчёты
- 📤 Публикация постов в Telegram и ВКонтакте.
- 👥 Поддержка нескольких филиалов и распределение сообщений по чатам.
- 🛡️ Безопасное хранение токенов, паролей и ID в `.env`.

---

## 🗂 Структура проекта

```
BirthdayCCI/
├── analytics/        # Модуль аналитики и интеграции с Moyklass
├── bot/              # Логика Telegram-бота
├── core/             # Конфигурация (core/config.py)
├── photos/           # Медиа-файлы (по необходимости)
├── post_photos/      # Фото для постинга
├── .env.template     # Шаблон переменных окружения
├── requirements.txt  # Зависимости проекта
└── README.md         # Этот файл
```

---

## ⚙️ Установка и запуск

1. **Клонируйте репозиторий** (или скачайте архив):
   ```bash
   git clone https://github.com/username/BirthdayCCI.git
   cd BirthdayCCI
   ```

2. **Создайте виртуальное окружение**:
   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Linux/Mac
   .venv\Scripts\activate         # Windows
   ```

3. **Установите зависимости**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Создайте `.env`** на основе `.env.template` и заполните реальные значения:
   ```bash
   cp .env.template .env
   ```

5. **Запустите проект**:
   ```bash
   python main.py
   ```

---

## 🔐 Безопасность

- Все чувствительные данные (токены, пароли, ID) хранятся только в `.env`.
- Файл `.env` внесён в `.gitignore` и не загружается в репозиторий.
- Перед публикацией убедитесь, что в коде нет хардкода секретов.

---

## 📄 Пример `.env` с пояснениями

```env
# Общие настройки
ENV=development             # Режим: development / production
DEBUG=false                 # Включить отладочный режим (true/false)

# База данных
DATABASE_URL=               # URL подключения, например: postgresql://user:pass@host/db

# JWT
JWT_SECRET=случайная_строка_≥24_символа
JWT_ALGO=HS256
JWT_EXPIRE_MINUTES=60

# Telegram Bot
TELEGRAM_TOKEN=123456:ABCDEF...

# SMTP (почта)
SMTP_HOST=smtp.yandex.ru
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USERNAME=bot@example.com
SMTP_PASSWORD=пароль_приложения
EMAIL_FROM=bot@example.com

# CORS (если используешь веб-сервер)
CORS_ALLOW_ORIGINS=https://example.com

# ВКонтакте
VK_ACCESS_TOKEN=токен_группы
VK_API_VERSION=5.199
VK_GROUP_ID=123456789

# ID и доступы
OWNER_ID=111111111               # Главный админ
ADMIN_IDS_RAW=111111111,222222222

LOG_CHAT_ID=-1001111111111       # Лог-чат
ALERT_CHAT_ID=-1002222222222     # Чат для алертов
BROADCAST_CHANNEL_ID=-1003333333333

# Филиалы
BRANCHES_RAW=Филиал №1,Филиал №2,Филиал №3
BRANCH_CHATS_JSON={"Филиал №1": -1001111111111, "Филиал №2": -1002222222222, "Филиал №3": -1003333333333}

# Moyklass (analytics)
MK_EMAIL=your_email@example.com
MK_PASSWORD=пароль_от_Moyklass
MK_API_KEY=api_key_из_Moyklass
```

---

## 📄 Лицензия

MIT License — используйте свободно, но с указанием авторства.
