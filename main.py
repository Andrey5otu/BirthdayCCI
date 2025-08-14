import logging
import pytz
from telegram.ext import Updater, CommandHandler
from apscheduler.schedulers.background import BackgroundScheduler

from bot.config import TELEGRAM_TOKEN
from bot.database import init_db
from bot.birthdays import send_birthdays
from bot.reminders import process_reminders
from bot.handlers import get_conversation_handler, get_callback_handler
from bot.keyboards import main_keyboard
from bot.states import CHOOSING
from bot.config import PROTECTED_ADMINS
from telegram import Update
from telegram.ext import CallbackContext
from bot.posts import process_scheduled_posts


# Глобально нужен для некоторых функций (например, get_chat())
updater = None


def start(update: Update, context: CallbackContext) -> int:
    user_id = update.effective_user.id
    if user_id == PROTECTED_ADMINS[1]:
        greeting = "👑 Здравствуй, мой Президент! 🌹 \nЧем помочь?"
    else:
        name = update.effective_user.first_name or "друг"
        greeting = f"👋 Привет, {name}! \nЯ бот-напоминалка."
    update.message.reply_text(greeting, reply_markup=main_keyboard(user_id))
    return CHOOSING


def reset_reminders(update: Update, context: CallbackContext):
    from bot.config import DB_PATH
    import sqlite3
    user_id = update.effective_user.id
    if user_id not in PROTECTED_ADMINS:
        return
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM reminders;")
    cur.execute("DELETE FROM sqlite_sequence WHERE name='reminders';")
    conn.commit()
    conn.close()
    update.message.reply_text("🔄 Таблица напоминаний сброшена.")


def main():
    global updater
    logging.basicConfig(level=logging.INFO)

    # Инициализация БД
    init_db()

    # Telegram Updater
    updater = Updater(TELEGRAM_TOKEN)
    dp = updater.dispatcher

    updater.bot.set_my_commands([])

    # Планировщик
    sched = BackgroundScheduler(timezone=pytz.timezone('Europe/Moscow'))
    sched.add_job(send_birthdays, 'cron', hour=9, minute=0, args=[updater.bot])
    sched.add_job(process_reminders, 'cron', minute='*', args=[updater.bot])
    sched.add_job(process_scheduled_posts, 'cron', minute='*', args=[updater.bot])
    sched.start()

    # Хендлеры
    dp.add_handler(get_conversation_handler(start))
    dp.add_handler(get_callback_handler())
    dp.add_handler(CommandHandler("reset_db", reset_reminders))


    updater.start_polling()
    updater.idle()


if __name__ == '__main__':
    main()
