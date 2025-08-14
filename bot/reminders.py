import sqlite3
import logging
from datetime import datetime, timedelta
import pytz
from telegram import InlineKeyboardMarkup, InlineKeyboardButton, Update
from telegram.ext import CallbackContext
from .config import DB_PATH
from .keyboards import cancel_keyboard, confirm_keyboard, reminders_menu_keyboard, main_keyboard
from .states import REMINDER_MENU, REMIND_TEXT, REMIND_TIME, REMIND_REPEAT, REMIND_CONFIRM, REMIND_DELETE_ID, CHOOSING, YES, CANCEL

tz = pytz.timezone("Europe/Moscow")

def show_reminders_menu(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("📋 Меню напоминаний", reply_markup=reminders_menu_keyboard())
    return REMINDER_MENU

def add_reminder_start(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("📝 Введите текст напоминания:", reply_markup=cancel_keyboard())
    return REMIND_TEXT

def reminder_text_handler(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    ctx.user_data['reminder_text'] = text
    update.message.reply_text("📅 Введите дату и время в формате ДД.ММ.ГГГГ ЧЧ:ММ (по МСК):", reply_markup=cancel_keyboard())
    return REMIND_TIME

def reminder_time_handler(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    try:
        remind_dt = tz.localize(datetime.strptime(text, '%d.%m.%Y %H:%M'))
        ctx.user_data['reminder_time'] = remind_dt.strftime('%Y-%m-%d %H:%M')
        update.message.reply_text(
            "♻️ Повторять каждый день?",
            reply_markup=confirm_keyboard()
        )
        return REMIND_REPEAT
    except ValueError:
        update.message.reply_text("❌ Неверный формат даты. Пример: 14.06.2025 15:00")
        return REMIND_TIME

def reminder_repeat_handler(update: Update, ctx: CallbackContext) -> int:
    choice = update.message.text.strip()
    ctx.user_data['is_daily'] = 1 if choice == YES else 0
    update.message.reply_text(
        f"Создать напоминание:\n"
        f"📝 {ctx.user_data['reminder_text']}\n"
        f"🕓 {ctx.user_data['reminder_time']}\n"
        f"♻️ Повтор: {'Каждый день' if ctx.user_data['is_daily'] else 'Один раз'}",
        reply_markup=confirm_keyboard()
    )
    return REMIND_CONFIRM

def reminder_confirm_handler(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == YES:
        uid = update.effective_user.id
        text = ctx.user_data['reminder_text']
        time = ctx.user_data['reminder_time']
        is_daily = ctx.user_data.get('is_daily', 0)

        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO reminders(user_id, text, remind_at, is_daily) VALUES (?,?,?,?)",
            (uid, text, time, is_daily)
        )
        conn.commit()
        conn.close()

        update.message.reply_text("✅ Напоминание добавлено!", reply_markup=main_keyboard(uid))
        return CHOOSING
    else:
        update.message.reply_text("❌ Отменено.", reply_markup=main_keyboard(update.effective_user.id))
        return CHOOSING

def list_reminders(update: Update, ctx: CallbackContext) -> int:
    uid = update.effective_user.id
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, text, remind_at FROM reminders WHERE user_id=? AND is_done=0 ORDER BY remind_at", (uid,)).fetchall()
    conn.close()
    if not rows:
        update.message.reply_text("У вас нет активных напоминаний.")
    else:
        msg = '\n'.join([f"#{r[0]} 🕓 {r[2]} — {r[1]}" for r in rows])
        update.message.reply_text("Ваши напоминания:\n" + msg)
    return REMINDER_MENU

def delete_reminder_start(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("Введите ID напоминания, которое хотите удалить:", reply_markup=cancel_keyboard())
    return REMIND_DELETE_ID

def delete_reminder_by_id(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text("ID должен быть числом.", reply_markup=cancel_keyboard())
        return REMIND_DELETE_ID
    rid = int(text)
    uid = update.effective_user.id
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM reminders WHERE id=? AND user_id=?", (rid, uid))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    if deleted:
        update.message.reply_text("🗑 Напоминание удалено.", reply_markup=main_keyboard(uid))
    else:
        update.message.reply_text("❌ Напоминание не найдено.", reply_markup=main_keyboard(uid))
    return CHOOSING

def process_reminders(bot):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    now = datetime.now(tz)
    next_check = now - timedelta(minutes=5)

    cur.execute("""
        SELECT id, user_id, text, remind_at, is_daily, is_sent
        FROM reminders
        WHERE is_done = 0
    """)
    reminders = cur.fetchall()

    for rid, user_id, text, remind_at_str, is_daily, is_sent in reminders:
        try:
            remind_at = tz.localize(datetime.strptime(remind_at_str.strip(), "%Y-%m-%d %H:%M"))

            if remind_at <= now:
                reply_markup = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("✅ Выполнено", callback_data=f"done_{rid}"),
                        InlineKeyboardButton("🔁 Через 10 мин", callback_data=f"snooze_{rid}")
                    ]
                ])

                if is_sent:
                    if remind_at <= next_check:
                        bot.send_message(
                            chat_id=user_id,
                            text=f"⏰ Повторное напоминание:\n{text}",
                            reply_markup=reply_markup
                        )
                else:
                    bot.send_message(
                        chat_id=user_id,
                        text=f"⏰ Напоминание:\n{text}",
                        reply_markup=reply_markup
                    )
                    cur.execute("UPDATE reminders SET is_sent = 1 WHERE id=?", (rid,))

                if is_daily and not is_sent:
                    tomorrow = remind_at + timedelta(days=1)
                    cur.execute("""
                        UPDATE reminders SET remind_at=?, is_sent=0 WHERE id=?
                    """, (tomorrow.strftime("%Y-%m-%d %H:%M"), rid))

        except Exception as e:
            logging.error(f"❌ Ошибка обработки напоминания ID {rid}: {e}")

    conn.commit()
    conn.close()

def reminder_callback_handler(update: Update, ctx: CallbackContext):
    query = update.callback_query
    query.answer()
    data = query.data
    rid = int(data.split('_')[1])

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    if data.startswith('done'):
        cur.execute("UPDATE reminders SET is_done=1 WHERE id=?", (rid,))
        query.edit_message_text("✅ Отметил как выполненное")

    elif data.startswith('snooze'):
        cur.execute("SELECT remind_at FROM reminders WHERE id=?", (rid,))
        old = cur.fetchone()
        if old:
            try:
                remind_at = tz.localize(datetime.strptime(old[0].strip(), "%Y-%m-%d %H:%M"))
            except ValueError:
                remind_at = tz.localize(datetime.strptime(old[0].strip(), "%Y-%m-%d %H:%M:%S"))

            new_time = remind_at + timedelta(minutes=10)
            cur.execute("UPDATE reminders SET remind_at=?, is_sent=0 WHERE id=?", (new_time.strftime("%Y-%m-%d %H:%M"), rid))
        query.edit_message_text("🔁 Напомню через 10 минут")

    conn.commit()
    conn.close()

def cancel(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("❌ Отменено.", reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING
