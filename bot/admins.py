import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import CallbackContext
from .config import DB_PATH, PROTECTED_ADMINS
from .database import is_admin
from .keyboards import cancel_keyboard, confirm_keyboard, admin_keyboard, main_keyboard
from .states import (
    CHOOSING, ADDADMIN_ID, REMOVING_ADMIN, CONFIRM_DELETE_ADMIN, ADMIN_MENU,
    YES, NO, CANCEL
)


def show_admin_menu(update: Update, context: CallbackContext) -> int:
    update.message.reply_text("🛠️ Меню администраторов", reply_markup=admin_keyboard())
    return ADMIN_MENU  # Это ADMIN_MENU


def add_admin_start(update: Update, ctx: CallbackContext) -> int:
    if not is_admin(update.effective_user.id):
        return CHOOSING
    update.message.reply_text('Введите Telegram ID нового админа:', reply_markup=cancel_keyboard())
    return ADDADMIN_ID


def add_admin_id(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text('ID должен быть числом.', reply_markup=cancel_keyboard())
        return ADDADMIN_ID
    new_id = int(text)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR IGNORE INTO admins(user_id) VALUES(?)", (new_id,))
    conn.commit()
    conn.close()
    update.message.reply_text(f"✅ Админ с ID {new_id} добавлен.", reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def remove_admin_start(update: Update, ctx: CallbackContext) -> int:
    if not is_admin(update.effective_user.id):
        return CHOOSING
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT user_id FROM admins").fetchall()
    conn.close()
    choices = []
    id_map = {}
    # from .main import updater  # чтобы получить bot.get_chat()

    for (aid,) in rows:
        if aid in PROTECTED_ADMINS:
            continue
        try:
            user = ctx.bot.get_chat(aid)
            name = user.full_name or user.username or str(aid)
        except Exception:
            name = str(aid)
        choices.append(name)
        id_map[name] = aid

    ctx.user_data['remove_map'] = id_map
    kb = ReplyKeyboardMarkup([[n] for n in choices] + [[CANCEL]], resize_keyboard=True)
    update.message.reply_text('Выберите админа для удаления:', reply_markup=kb)
    return REMOVING_ADMIN


def remove_admin_choice(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text
    if text == CANCEL:
        return cancel(update, ctx)
    uid = ctx.user_data['remove_map'].get(text)
    if not uid:
        update.message.reply_text('❌ Админ не найден в списке.', reply_markup=main_keyboard(update.effective_user.id))
        return CHOOSING
    ctx.user_data['confirm_admin_id'] = uid
    update.message.reply_text(f'Удалить администратора {text}?', reply_markup=confirm_keyboard())
    return CONFIRM_DELETE_ADMIN


def remove_confirm(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == YES:
        uid = ctx.user_data['confirm_admin_id']
        conn = sqlite3.connect(DB_PATH)
        conn.execute("DELETE FROM admins WHERE user_id=?", (uid,))
        conn.commit()
        conn.close()
        msg = '🗑 Админ удалён.'
    else:
        msg = 'Отмена удаления.'
    update.message.reply_text(msg, reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def list_admins(update: Update, ctx: CallbackContext) -> int:
    conn = sqlite3.connect(DB_PATH)
    uids = [r[0] for r in conn.execute("SELECT user_id FROM admins").fetchall()]
    conn.close()
    names = []
    # from .main import updater
    for aid in uids:
        try:
            user = ctx.bot.get_chat(aid)
            names.append(user.full_name or user.username or str(aid))
        except Exception:
            names.append(str(aid))
    update.message.reply_text('Админы:\n' + '\n'.join(names), reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def cancel(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text('Отмена.', reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING
