import os
import sqlite3
from uuid import uuid4
from telegram import Update
from telegram import ReplyKeyboardMarkup
from telegram.ext import CallbackContext
from .states import *
from .keyboards import post_menu_keyboard, cancel_keyboard, confirm_keyboard, main_keyboard
from datetime import datetime
import pytz
from .config import DB_PATH

tz = pytz.timezone("Europe/Moscow")

def show_post_menu(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("📝 Меню постов", reply_markup=post_menu_keyboard())
    return POST_MENU


def add_post_start(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("✏️ Введите текст поста:", reply_markup=cancel_keyboard())
    return POST_TEXT


from telegram import ReplyKeyboardMarkup

def receive_post_text(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    ctx.user_data["post_text"] = update.message.text.strip()

    # Клавиатура с "📎 Без фото" и "Отмена"
    photo_keyboard = ReplyKeyboardMarkup([
        ["📎 Без фото"],
        [CANCEL]
    ], resize_keyboard=True)

    update.message.reply_text(
        "📎 Пришлите изображение для поста или нажмите «📎 Без фото»:",
        reply_markup=photo_keyboard
    )
    return POST_IMAGE_UPLOAD


def receive_post_photo(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text

    if text == CANCEL:
        return cancel(update, ctx)

    if text == "📎 Без фото":
        ctx.user_data["post_photo_path"] = None
        update.message.reply_text("✅ Пост без изображения готов к сохранению. Сохранить?", reply_markup=confirm_keyboard())
        return POST_SAVE_CONFIRM

    if not update.message.photo:
        # Предлагаем снова: либо фото, либо "без фото"
        keyboard = ReplyKeyboardMarkup([
            ["📎 Без фото"],
            [CANCEL]
        ], resize_keyboard=True)
        update.message.reply_text("⚠️ Пожалуйста, отправьте фотографию или нажмите «📎 Без фото».", reply_markup=keyboard)
        return POST_PHOTO

    # Фото получено
    photo = update.message.photo[-1]
    file = photo.get_file()
    filename = f"{uuid4().hex}.jpg"
    folder = "post_photos"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    file.download(path)

    ctx.user_data["post_photo_path"] = path

    update.message.reply_text("✅ Пост готов к сохранению. Сохранить?", reply_markup=confirm_keyboard())
    return POST_SAVE_CONFIRM


def confirm_post_save(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    if update.message.text == YES:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO posts(text, photo_path) VALUES (?, ?)",
            (ctx.user_data["post_text"], ctx.user_data["post_photo_path"])
        )
        conn.commit()
        conn.close()
        update.message.reply_text("📝 Пост сохранён.", reply_markup=main_keyboard(update.effective_user.id))
        return CHOOSING
    else:
        update.message.reply_text("❌ Отмена добавления поста.", reply_markup=main_keyboard(update.effective_user.id))
        return CHOOSING


def cancel(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text("❌ Действие отменено.", reply_markup=post_menu_keyboard())
    return POST_MENU

def list_posts(update: Update, ctx: CallbackContext) -> int:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, text, publish_at, is_posted FROM posts ORDER BY id DESC LIMIT 10")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        update.message.reply_text("Постов пока нет.")
        return POST_MENU

    msg = "📋 Последние посты:\n\n"
    for row in rows:
        status = "✅ Опубликован" if row[3] else "🕓 Не опубликован"
        date = f"🗓 {row[2]}" if row[2] else "📝 Без расписания"
        text_preview = (row[1][:60] + "...") if len(row[1]) > 60 else row[1]
        msg += f"#{row[0]} — {text_preview}\n{status} | {date}\n\n"

    update.message.reply_text(msg)
    return POST_MENU

from .config import POST_CHANNEL_ID
from .birthdays import post_to_vk

def publish_post_by_id(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Введите ID поста для публикации:", reply_markup=cancel_keyboard())
    return POST_CONFIRM  # переиспользуем, временно

def confirm_post_by_id(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text("ID должен быть числом.")
        return POST_MENU

    pid = int(text)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT text, photo_path, is_posted FROM posts WHERE id=?", (pid,))
    row = cur.fetchone()

    if not row:
        update.message.reply_text("❌ Пост не найден.")
        return POST_MENU
    if row[2]:
        update.message.reply_text("⚠️ Пост уже опубликован.")
        return POST_MENU

    text, photo = row[0], row[1]

    try:
        if POST_CHANNEL_ID == 0:
            raise ValueError("Не указан POST_CHANNEL_ID в .env")

        if photo and os.path.isfile(photo):
            with open(photo, "rb") as img:
                ctx.bot.send_photo(POST_CHANNEL_ID, photo=img, caption=text)
        else:
            ctx.bot.send_message(POST_CHANNEL_ID, text)

        post_to_vk(text, photo)

        cur.execute("UPDATE posts SET is_posted=1 WHERE id=?", (pid,))
        conn.commit()
        update.message.reply_text("🚀 Пост опубликован в Telegram и VK.")

    except Exception as e:
        update.message.reply_text(f"Ошибка публикации: {e}")
    finally:
        conn.close()

    return POST_MENU

def execute_post_publication(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    if update.message.text != YES:
        update.message.reply_text("Публикация отменена.", reply_markup=post_menu_keyboard())
        return POST_MENU

    pid = ctx.user_data.get("publish_post_id")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT text, photo_path FROM posts WHERE id=?", (pid,))
    row = cur.fetchone()

    if not row:
        update.message.reply_text("❌ Пост не найден.")
        return POST_MENU

    text, photo = row
    try:
        if photo and os.path.isfile(photo):
            with open(photo, "rb") as img:
                ctx.bot.send_photo(POST_CHANNEL_ID, photo=img, caption=text)
        else:
            ctx.bot.send_message(POST_CHANNEL_ID, text)

        post_to_vk(text, photo)

        cur.execute("UPDATE posts SET is_posted=1 WHERE id=?", (pid,))
        conn.commit()
        update.message.reply_text("🚀 Пост опубликован в Telegram и VK.")

    except Exception as e:
        update.message.reply_text(f"❌ Ошибка публикации: {e}")
    finally:
        conn.close()

    return POST_MENU

def schedule_post_by_id(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Введите ID поста для планирования:", reply_markup=cancel_keyboard())
    return POST_SCHEDULE_ID

def receive_schedule_datetime(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text("ID должен быть числом.")
        return POST_MENU

    ctx.user_data['scheduled_post_id'] = int(text)
    update.message.reply_text("Введите дату и время публикации в формате `ДД.ММ.ГГГГ ЧЧ:ММ` (МСК):")
    return POST_PHOTO  # временно используем как след. шаг

def confirm_schedule_datetime(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text.strip()
    try:
        dt = tz.localize(datetime.strptime(text, '%d.%m.%Y %H:%M'))
    except ValueError:
        update.message.reply_text("❌ Неверный формат. Пример: 25.06.2025 18:30")
        return POST_PHOTO

    pid = ctx.user_data.get('scheduled_post_id')
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE posts SET publish_at=?, is_posted=0 WHERE id=?", (dt.strftime('%Y-%m-%d %H:%M'), pid))
    conn.commit()
    conn.close()

    update.message.reply_text("🕓 Пост запланирован.", reply_markup=post_menu_keyboard())
    return POST_MENU

def process_scheduled_posts(bot):
    now = datetime.now(tz).strftime('%Y-%m-%d %H:%M')
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, text, photo_path FROM posts WHERE publish_at=? AND is_posted=0", (now,))
    rows = cur.fetchall()

    for pid, text, photo in rows:
        try:
            if photo and os.path.isfile(photo):
                with open(photo, "rb") as img:
                    bot.send_photo(POST_CHANNEL_ID, photo=img, caption=text)
            else:
                bot.send_message(POST_CHANNEL_ID, text)

            post_to_vk(text, photo)

            cur.execute("UPDATE posts SET is_posted=1 WHERE id=?", (pid,))
            conn.commit()

        except Exception as e:
            print(f"❌ Ошибка авто-публикации поста #{pid}: {e}")

    conn.close()

def start_edit_post(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Введите ID поста для редактирования:", reply_markup=cancel_keyboard())
    return POST_EDIT_ID

def handle_edit_choice(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text("ID должен быть числом.")
        return POST_MENU

    pid = int(text)

    # 🧠 Проверка, существует ли такой пост
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM posts WHERE id=?", (pid,))
    exists = cur.fetchone()
    conn.close()

    if not exists:
        update.message.reply_text("❌ Пост с таким ID не найден.")
        return POST_MENU

    ctx.user_data['edit_post_id'] = pid
    update.message.reply_text("Что редактировать?", reply_markup=ReplyKeyboardMarkup([
        ["✏️ Текст", "📎 Фото"], [CANCEL]
    ], resize_keyboard=True))
    return POST_EDIT_CHOICE

def edit_post_text(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Введите новый текст поста:")
    return POST_EDIT_TEXT

def save_edited_text(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    pid = ctx.user_data.get('edit_post_id')
    if not pid:
        update.message.reply_text("⚠️ Не удалось определить ID поста. Сначала выберите пост для редактирования.")
        return POST_MENU

    new_text = update.message.text.strip()

    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE posts SET text=? WHERE id=?", (new_text, pid))
    conn.commit()
    conn.close()

    update.message.reply_text("✏️ Текст поста обновлён.", reply_markup=post_menu_keyboard())
    return POST_MENU

def edit_post_photo(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Пришлите новое фото поста:")
    return POST_REPEAT

def save_edited_photo(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    if not update.message.photo:
        update.message.reply_text("Пожалуйста, пришлите фото.")
        return POST_REPEAT

    photo = update.message.photo[-1]
    file = photo.get_file()
    filename = f"{uuid4().hex}.jpg"
    folder = "post_photos"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    file.download(path)

    pid = ctx.user_data['edit_post_id']
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE posts SET photo_path=? WHERE id=?", (path, pid))
    conn.commit()
    conn.close()

    update.message.reply_text("📎 Фото обновлено.", reply_markup=post_menu_keyboard())
    return POST_MENU

def delete_post_start(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    update.message.reply_text("Введите ID поста для удаления:", reply_markup=cancel_keyboard())
    return POST_REPEAT

def confirm_delete_post(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    text = update.message.text.strip()
    if text == CANCEL:
        return cancel(update, ctx)
    if not text.isdigit():
        update.message.reply_text("ID должен быть числом.")
        return POST_MENU

    ctx.user_data["delete_post_id"] = int(text)
    update.message.reply_text(
        f"Вы уверены, что хотите удалить пост #{text}?",
        reply_markup=confirm_keyboard()
    )
    return POST_CONFIRM

def execute_post_deletion(update: Update, ctx: CallbackContext) -> int:
    if update.message.text == CANCEL:
        return cancel(update, ctx)

    if update.message.text != YES:
        update.message.reply_text("Удаление отменено.", reply_markup=post_menu_keyboard())
        return POST_MENU

    pid = ctx.user_data.get("delete_post_id")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM posts WHERE id=?", (pid,))
    conn.commit()
    conn.close()

    update.message.reply_text("✅ Пост удалён.", reply_markup=post_menu_keyboard())
    return POST_MENU