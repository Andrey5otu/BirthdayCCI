from telegram import ReplyKeyboardMarkup, KeyboardButton
from .config import PROTECTED_ADMINS, BRANCHES
from .states import CANCEL, YES, NO

def main_keyboard(user_id: int) -> ReplyKeyboardMarkup:
    if user_id in PROTECTED_ADMINS:
        return ReplyKeyboardMarkup([
            [KeyboardButton("💁🏻‍♀️ Посты")],
            [KeyboardButton("💬 Напоминания ⚠️")],
            [KeyboardButton("🥳 Дни рождения")],
            [KeyboardButton("💁🏻‍♀️ Администраторы")],
        ], resize_keyboard=True)
    else:
        return ReplyKeyboardMarkup([
            [KeyboardButton("✏️ Добавить клиента"), KeyboardButton("❌ Удалить клиента")],
            [KeyboardButton("📋 Список клиентов")],
        ], resize_keyboard=True)

def post_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton("✏️ Добавить пост")],
        [KeyboardButton("📋 Список постов"), KeyboardButton("✏️ Редактировать пост")],
        [KeyboardButton("❌ Удалить пост"), KeyboardButton("🚀 Опубликовать")],
        [KeyboardButton("🕓 Запланировать"), KeyboardButton("🔙 Назад")]
    ], resize_keyboard=True)

def birthday_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton("✏️ Добавить клиента"), KeyboardButton("❌ Удалить клиента")],
        [KeyboardButton("📋 Список клиентов")],
        [KeyboardButton("Назад")],
    ], resize_keyboard=True)

def admin_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton("✏️ Добавить админа"), KeyboardButton("❌ Удалить админа")],
        [KeyboardButton("📋 Список админов")],
        [KeyboardButton("Назад")],
    ], resize_keyboard=True)

def cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([[KeyboardButton(CANCEL)]], resize_keyboard=True)

def branch_keyboard() -> ReplyKeyboardMarkup:
    kb = [[KeyboardButton(branch)] for branch in BRANCHES]
    kb.append([KeyboardButton(CANCEL)])
    return ReplyKeyboardMarkup(kb, resize_keyboard=True)

def confirm_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton(YES), KeyboardButton(NO)]
    ], resize_keyboard=True)

def reminders_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup([
        [KeyboardButton("✏️ Добавить напоминание 💬")],
        [KeyboardButton("Мои напоминания 💬")],
        [KeyboardButton("Удалить напоминание ❌")],
        [KeyboardButton("Назад")]
    ], resize_keyboard=True)
