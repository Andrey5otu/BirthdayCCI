import sqlite3
import logging
import os
from datetime import datetime
import pytz
import requests
from telegram import Update
from telegram.ext import CallbackContext
import random

from .config import DB_PATH, BRANCH_CHATS, VK_ACCESS_TOKEN, VK_API_VERSION, VK_GROUP_ID
from .keyboards import birthday_keyboard, main_keyboard
from .states import BDAY_MENU, CHOOSING

tz = pytz.timezone("Europe/Moscow")

import random

BIRTHDAY_TEMPLATES = [
    """С днем рождения, {name}! 🎉 
Желаем тебе смелости и уверенности в каждом новом трюке! 
Пусть каждый день будет полон радости и вдохновения!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",

    """С днем рождения, {name}! 🎂
Пусть каждый новый день приносит тебе увлекательные приключения и новые достижения! 
Мы рады видеть тебя в нашей команде!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",

    """Дорогой(ая) {name}! 
Поздравляем тебя с днем рождения! 🌟 
Желаем тебе радости, новых друзей и множество побед! 
Пусть каждый день будет полон свершений и вдохновения!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",

    """С днем рождения, {name}! 🌟 
В этот особенный день желаем тебе неуклонно двигаться к своим целям и смело покорять новые вершины! 
Мы гордимся твоими успехами и ждем новых побед!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",

    """Дорогой(ая) {name}! С днем рождения! 🎉
Желаем тебе летать выше облаков и достигать новых высот в воздушной гимнастике! 
Пусть каждый твой трюк будет удачным, а каждый день — полон радости и вдохновения!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",

    """Дорогой(ая) {name}! 
Поздравляем тебя с днем рождения! 🎂
Пусть каждый день приносит новые открытия и достижения! 
Мы гордимся, что ты с нами и верим в твои способности!

💫Напоминаем, что вы можете отпраздновать свой день рождения именно у нас, где вас всегда ждут с открытыми объятиями! 
🪩Не упустите возможность сделать этот день особенным! 

📞Все подробности можно узнать у администратора по номеру 89106024046. 

🤍С любовью, Ваш «Центр циркового искусства и воздушной гимнастики»!""",
]


def show_birthday_menu(update: Update, context: CallbackContext) -> int:
    update.message.reply_text("🎂 Меню дней рождения", reply_markup=birthday_keyboard())
    return BDAY_MENU


def back_to_main_menu(update: Update, context: CallbackContext) -> int:
    update.message.reply_text("🔙 Главное меню", reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING


def post_to_vk(message: str, photo_path: str = None):
    owner_id = -int(VK_GROUP_ID)
    attachment = None

    if photo_path and os.path.isfile(photo_path):
        try:
            # 1. Получаем upload_url
            upload_url_resp = requests.get("https://api.vk.com/method/photos.getWallUploadServer", params={
                "group_id": VK_GROUP_ID,
                "access_token": VK_ACCESS_TOKEN,
                "v": VK_API_VERSION
            }).json()
            print("UPLOAD URL RESPONSE:", upload_url_resp)

            upload_url = upload_url_resp['response']['upload_url']

            # 2. Загружаем фото
            with open(photo_path, 'rb') as img:
                upload_resp = requests.post(upload_url, files={"photo": img}).json()
            print("UPLOAD RESPONSE:", upload_resp)

            # 3. Сохраняем фото
            save_resp = requests.post("https://api.vk.com/method/photos.saveWallPhoto", data={
                "group_id": VK_GROUP_ID,
                "photo": upload_resp["photo"],
                "server": upload_resp["server"],
                "hash": upload_resp["hash"],
                "access_token": VK_ACCESS_TOKEN,
                "v": VK_API_VERSION
            }).json()
            print("SAVE RESPONSE:", save_resp)

            photo_info = save_resp["response"][0]
            attachment = f"photo{photo_info['owner_id']}_{photo_info['id']}"

        except Exception as e:
            print(f"❌ VK фото ошибка: {e}")

    # Убираем * для текста в VK
    plain_text = message.replace("*", "")

    post_data = {
        "owner_id": owner_id,
        "from_group": 1,
        "message": plain_text,
        "access_token": VK_ACCESS_TOKEN,
        "v": VK_API_VERSION
    }

    if attachment:
        post_data["attachments"] = attachment

    post_resp = requests.post("https://api.vk.com/method/wall.post", data=post_data).json()
    print("POST RESPONSE:", post_resp)

    if "error" in post_resp:
        print("❌ VK Error:", post_resp["error"]["error_msg"])


def send_birthdays(bot):
    today = datetime.now(tz).strftime('%d.%m')
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT branch, name, phone, photo_path FROM clients WHERE substr(birthday,1,5)=?",
        (today,)
    )
    rows = cur.fetchall()
    conn.close()

    for branch, name, phone, photo_path in rows:
        template = random.choice(BIRTHDAY_TEMPLATES)
        msg = template.format(name=name)

        chat_id = BRANCH_CHATS.get(branch)

        if chat_id:
            if photo_path and os.path.isfile(photo_path):
                try:
                    with open(photo_path, 'rb') as img:
                        bot.send_photo(chat_id, photo=img, caption=msg, parse_mode='Markdown')
                except Exception as e:
                    logging.error(f"Ошибка отправки фото в Telegram: {e}")
                    bot.send_message(chat_id, text=msg, parse_mode='Markdown')
            else:
                bot.send_message(chat_id, text=msg, parse_mode='Markdown')

        # Отправка в VK с фото
        post_to_vk(msg, photo_path)
