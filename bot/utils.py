from telegram import Update
from telegram.ext import CallbackContext
from .keyboards import main_keyboard
from .states import CHOOSING


def cancel(update: Update, ctx: CallbackContext) -> int:
    update.message.reply_text('❌ Отменено.', reply_markup=main_keyboard(update.effective_user.id))
    return CHOOSING

