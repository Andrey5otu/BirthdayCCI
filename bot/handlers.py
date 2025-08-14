from telegram.ext import (
    CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, Filters
)

from .states import *
from .posts import cancel
from .reminders import (
    show_reminders_menu, add_reminder_start, reminder_text_handler,
    reminder_time_handler, reminder_repeat_handler, reminder_confirm_handler,
    list_reminders, delete_reminder_start, delete_reminder_by_id,
    reminder_callback_handler
)
from .birthdays import show_birthday_menu, back_to_main_menu
from .admins import (
    show_admin_menu, add_admin_start, add_admin_id,
    remove_admin_start, remove_admin_choice, remove_confirm,
    list_admins
)
from .clients import (
    add_client_start, add_client_branch, add_client_phone,
    add_client_name, add_client_bday,add_client_photo,
    delete_client_start, delete_client_id, delete_confirm,
    list_clients
)
from .posts import (
    show_post_menu, add_post_start,
    receive_post_text, receive_post_photo,
    confirm_post_save
)
from .posts import (
    list_posts,
    publish_post_by_id,
    confirm_post_by_id
)
from .posts import (
    schedule_post_by_id,
    receive_schedule_datetime,
    confirm_schedule_datetime
)
from .posts import (
    start_edit_post, handle_edit_choice, edit_post_text, save_edited_text,
    edit_post_photo, save_edited_photo,
    delete_post_start, confirm_delete_post
)
from .posts import (
    execute_post_deletion,
    execute_post_publication
)

def get_conversation_handler(start_func):
    CANCEL_HANDLER = MessageHandler(Filters.regex(f'^{CANCEL}$'), cancel)
    return ConversationHandler(
        entry_points=[CommandHandler('start', start_func)],
        states={

            CHOOSING: [
                MessageHandler(Filters.regex('^💁🏻‍♀️ Посты$'), show_post_menu),
                MessageHandler(Filters.regex('^💬 Напоминания ⚠️$'), show_reminders_menu),
                MessageHandler(Filters.regex('^🥳 Дни рождения$'), show_birthday_menu),
                MessageHandler(Filters.regex('^💁🏻‍♀️ Администраторы$'), show_admin_menu),
                MessageHandler(Filters.regex('^✏️ Добавить клиента$'), add_client_start),
                MessageHandler(Filters.regex('^❌ Удалить клиента$'), delete_client_start),
                MessageHandler(Filters.regex('^📋 Список клиентов$'), list_clients),
                CANCEL_HANDLER
            ],

            POST_MENU: [
                MessageHandler(Filters.regex('^✏️ Добавить пост$'), add_post_start),
                MessageHandler(Filters.regex('^📋 Список постов$'), list_posts),
                MessageHandler(Filters.regex('^🚀 Опубликовать$'), publish_post_by_id),
                MessageHandler(Filters.regex('^🕓 Запланировать$'), schedule_post_by_id),
                MessageHandler(Filters.regex('^✏️ Редактировать пост$'), start_edit_post),
                MessageHandler(Filters.regex('^❌ Удалить пост$'), delete_post_start),
                MessageHandler(Filters.regex('^🔙 Назад$'), back_to_main_menu),
                CANCEL_HANDLER
            ],

            BDAY_MENU: [
                MessageHandler(Filters.regex('^✏️ Добавить клиента$'), add_client_start),
                MessageHandler(Filters.regex('^❌ Удалить клиента$'), delete_client_start),
                MessageHandler(Filters.regex('^📋 Список клиентов$'), list_clients),
                MessageHandler(Filters.regex('^Назад$'), back_to_main_menu),
                CANCEL_HANDLER
            ],

            ADMIN_MENU: [
                MessageHandler(Filters.regex('^✏️ Добавить админа$'), add_admin_start),
                MessageHandler(Filters.regex('^❌ Удалить админа$'), remove_admin_start),
                MessageHandler(Filters.regex('^📋 Список админов$'), list_admins),
                MessageHandler(Filters.regex(f'^{CANCEL}$'), cancel),
                MessageHandler(Filters.regex('^Назад$'), back_to_main_menu),
            ],

            REMINDER_MENU: [
                MessageHandler(Filters.regex('^✏️ Добавить напоминание 💬$'), add_reminder_start),
                MessageHandler(Filters.regex('^Мои напоминания 💬$'), list_reminders),
                MessageHandler(Filters.regex('^Удалить напоминание ❌$'), delete_reminder_start),
                MessageHandler(Filters.regex('^Назад$'), back_to_main_menu),
                MessageHandler(Filters.regex('^/done_\\d+$'), reminder_callback_handler),
                CANCEL_HANDLER
            ],

            REMIND_DELETE_ID: [
                MessageHandler(Filters.text & ~Filters.command, delete_reminder_by_id),
                CANCEL_HANDLER
            ],

            POST_TEXT: [  # ввод ID поста для планирования
                MessageHandler(Filters.text, receive_post_text),
                MessageHandler(Filters.text & ~Filters.command, receive_schedule_datetime),
                MessageHandler(Filters.text & ~Filters.command, handle_edit_choice),
                MessageHandler(Filters.text & ~Filters.command, receive_post_text),
                CANCEL_HANDLER
            ],

            POST_PHOTO: [
                MessageHandler(Filters.text & ~Filters.command, confirm_schedule_datetime),
                MessageHandler(Filters.regex('^✏️ Текст$'), edit_post_text),
                MessageHandler(Filters.regex('^📎 Фото$'), edit_post_photo),
                CANCEL_HANDLER
            ],

            POST_CONFIRM: [  # новый текст
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), execute_post_deletion),
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), confirm_post_save),
                MessageHandler(Filters.text & ~Filters.command, confirm_post_by_id),
                CANCEL_HANDLER
            ],

            POST_REPEAT: [  # новое фото или ID для удаления
                MessageHandler(Filters.text, confirm_delete_post),
                MessageHandler(Filters.photo, save_edited_photo),
                MessageHandler(Filters.text & ~Filters.command, confirm_delete_post),
                MessageHandler(Filters.photo, save_edited_photo),
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), execute_post_publication),
                MessageHandler(Filters.text & ~Filters.command, confirm_delete_post),
                CANCEL_HANDLER
            ],

            POST_SCHEDULE_ID: [
                MessageHandler(Filters.text & ~Filters.command, receive_schedule_datetime),
                CANCEL_HANDLER
            ],

            POST_EDIT_ID: [
                MessageHandler(Filters.text & ~Filters.command, handle_edit_choice),
                CANCEL_HANDLER
            ],

            POST_EDIT_CHOICE: [
                MessageHandler(Filters.regex('^✏️ Текст$'), edit_post_text),
                MessageHandler(Filters.regex('^📎 Фото$'), edit_post_photo),
                CANCEL_HANDLER
            ],

            POST_EDIT_TEXT: [
                MessageHandler(Filters.text & ~Filters.command, save_edited_text),
                CANCEL_HANDLER
            ],

            POST_SAVE_CONFIRM: [
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), confirm_post_save),
                CANCEL_HANDLER
            ],

            POST_IMAGE_UPLOAD: [
                MessageHandler(Filters.photo | Filters.text, receive_post_photo),
                CANCEL_HANDLER
            ],

            REMIND_TEXT: [
                MessageHandler(Filters.text & ~Filters.command, reminder_text_handler),
                CANCEL_HANDLER
            ],
            REMIND_TIME: [
                MessageHandler(Filters.text & ~Filters.command, reminder_time_handler),
                CANCEL_HANDLER
            ],
            REMIND_REPEAT: [
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), reminder_repeat_handler),
                CANCEL_HANDLER
            ],
            REMIND_CONFIRM: [
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), reminder_confirm_handler),
                CANCEL_HANDLER
            ],

            CLIENT_BRANCH: [
                MessageHandler(Filters.text & ~Filters.command, add_client_branch),
                CANCEL_HANDLER
            ],

            CLIENT_PHONE: [
                MessageHandler(Filters.text & ~Filters.command, add_client_phone),
                CANCEL_HANDLER
            ],

            CLIENT_NAME: [
                MessageHandler(Filters.text & ~Filters.command, add_client_name),
                CANCEL_HANDLER
            ],

            CLIENT_BDAY: [
                MessageHandler(Filters.text & ~Filters.command, add_client_bday),
                CANCEL_HANDLER

            ],

            CLIENT_PHOTO: [
                MessageHandler(Filters.photo | Filters.text, add_client_photo),
                CANCEL_HANDLER
            ],

            DELETE_ID: [
                MessageHandler(Filters.text & ~Filters.command, delete_client_id),
                CANCEL_HANDLER
            ],
            CONFIRM_DELETE_CLIENT: [
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), delete_confirm),
                CANCEL_HANDLER
            ],

            ADDADMIN_ID: [
                MessageHandler(Filters.text & ~Filters.command, add_admin_id),
                MessageHandler(Filters.regex(f'^{CANCEL}$'), cancel)
            ],

            REMOVING_ADMIN: [
                MessageHandler(Filters.text & ~Filters.command, remove_admin_choice),
                MessageHandler(Filters.regex(f'^{CANCEL}$'), cancel)
            ],

            CONFIRM_DELETE_ADMIN: [
                MessageHandler(Filters.regex(f'^{YES}$|^{NO}$'), remove_confirm),
                CANCEL_HANDLER
            ],





        },
        fallbacks=[CommandHandler('start', start_func)],
    )


def get_callback_handler():
    return CallbackQueryHandler(reminder_callback_handler)
