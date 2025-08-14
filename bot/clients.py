import sqlite3
import os
from uuid import uuid4
from datetime import datetime
from telegram import Update
from telegram.ext import CallbackContext, MessageHandler, Filters

from .config import DB_PATH, BRANCHES
from .database import is_admin
from .keyboards import (
    cancel_keyboard, confirm_keyboard,
    branch_keyboard, main_keyboard
)
from .states import (
    CLIENT_BRANCH, CLIENT_PHONE, CLIENT_NAME, CLIENT_BDAY, CLIENT_PHOTO,
    DELETE_ID, CONFIRM_DELETE_CLIENT,
    CHOOSING, YES, CANCEL
)


def add_client_start(update: Update, ctx: CallbackContext) -> int:
    if not is_admin(update.effective_user.id):
        return CHOOSING
    update.message.reply_text('Выберите филиал:', reply_markup=branch_keyboard())
    return CLIENT_BRANCH


def add_client_branch(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text
    if text == CANCEL:
        return cancel(update, ctx)
    if text not in BRANCHES:
        return add_client_start(update, ctx)
    ctx.user_data['branch'] = text
    update.message.reply_text('Введите телефон:', reply_markup=cancel_keyboard())
    return CLIENT_PHONE


def add_client_phone(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)
    ctx.user_data['phone'] = update.message.text.strip()
    update.message.reply_text('Введите имя и фамилию:', reply_markup=cancel_keyboard())
    return CLIENT_NAME


def add_client_name(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)
    ctx.user_data['name'] = update.message.text.strip()
    update.message.reply_text('Введите дату рождения (дд.мм.ГГГГ):', reply_markup=cancel_keyboard())
    return CLIENT_BDAY


def add_client_bday(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)
    text = update.message.text.strip()
    try:
        datetime.strptime(text, '%d.%m.%Y')
    except ValueError:
        update.message.reply_text('Неверный формат.', reply_markup=cancel_keyboard())
        return CLIENT_BDAY

    ctx.user_data['birthday'] = text  # Сохраняем дату рождения
    update.message.reply_text('Отправьте фото клиента (или нажмите "Отмена"):', reply_markup=cancel_keyboard())
    return CLIENT_PHOTO


def add_client_photo(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    if not update.message.photo:
        update.message.reply_text("❗ Пожалуйста, отправьте фотографию клиента.")
        return CLIENT_PHOTO

    photo = update.message.photo[-1]
    file = photo.get_file()
    filename = f"{uuid4().hex}.jpg"
    folder = "photos"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    file.download(path)

    data = ctx.user_data
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO clients(branch, name, birthday, phone, photo_path) VALUES (?, ?, ?, ?, ?)",
        (data['branch'], data['name'], data['birthday'], data['phone'], path)
    )
    conn.commit()
    conn.close()

    update.message.reply_text(f"✅ Клиент {data['name']} добавлен с фото.", reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def delete_client_start(update: Update, ctx: CallbackContext) -> int:
    if not is_admin(update.effective_user.id):
        return CHOOSING
    update.message.reply_text('Введите ID клиента для удаления:', reply_markup=cancel_keyboard())
    return DELETE_ID


def delete_client_id(update: Update, ctx: CallbackContext) -> int:
    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text('ID должен быть числом.', reply_markup=cancel_keyboard())
        return DELETE_ID
    ctx.user_data['del_id'] = int(text)
    update.message.reply_text('Удалить клиента навсегда?', reply_markup=confirm_keyboard())
    return CONFIRM_DELETE_CLIENT


def delete_confirm(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == YES:
        cid = ctx.user_data['del_id']
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("DELETE FROM clients WHERE id=?", (cid,))
        deleted = cur.rowcount
        conn.commit()
        conn.close()
        msg = '✅ Клиент удалён.' if deleted else '❌ Клиент не найден.'
    else:
        msg = 'Отмена удаления.'
    update.message.reply_text(msg, reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def list_clients(update: Update, ctx: CallbackContext) -> int:
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT id, branch, name, birthday, phone FROM clients").fetchall()
    conn.close()
    if not rows:
        update.message.reply_text('Клиентов нет.', reply_markup=main_keyboard(update.effective_user.id))
        return CHOOSING
    lines = [f"{r[0]}: {r[2]} ({r[1]}) - {r[3]} Тел:{r[4]}" for r in rows]
    for i in range(0, len(lines), 20):
        chunk = '\n'.join(lines[i:i+20])
        kb = None if i+20 < len(lines) else main_keyboard(update.effective_user.id)
        update.message.reply_text(chunk, reply_markup=kb or main_keyboard(update.effective_user.id))
    return CHOOSING


def cancel(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text('Отмена.', reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING
