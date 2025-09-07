from telegram import *
from telegram.ext import *
from globals import *
from database import *
from messages import *
from inline import *

TOKEN = 'Enter your token here'
db = Database('my_library.db')


def start_handler(update, context):
    globals.ADDING_BOOKS = globals.REMOVE_BOOKS = False
    user_id = update.message.chat_id
    user = db.get_user_by_chat_id(user_id)

    if not user:
        db.create_user(user_id)

    user = db.get_user_by_chat_id(user_id)

    if user['lang_id'] is None:
        buttons = [
            [KeyboardButton(text=BTN_LANG_UZ)],
            [KeyboardButton(text=BTN_LANG_RU)],
            [KeyboardButton(text=BTN_LANG_EN)]
        ]
        update.message.reply_text(
            text=CHOOSE_LANG,
            reply_markup=ReplyKeyboardMarkup(
                keyboard=buttons,
                one_time_keyboard=True,
                resize_keyboard=True
            )
        )

    else:
        update.message.reply_text(text=WELCOME_LANG[user['lang_id']], reply_markup=ReplyKeyboardRemove())
        menu(update, context, user_id)

def main():
    updater = Updater(TOKEN)
    dispatcher = updater.dispatcher

    dispatcher.add_handler(CommandHandler("start", start_handler))
    dispatcher.add_handler(MessageHandler(Filters.text, message_handler))
    dispatcher.add_handler(MessageHandler(Filters.photo, photo_handler))
    dispatcher.add_handler(MessageHandler(Filters.document, document_handler))
    dispatcher.add_handler(CallbackQueryHandler(inline_handler))


    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()