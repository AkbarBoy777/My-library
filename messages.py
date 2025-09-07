from telegram import *
from telegram.ext import *
from database import Database
import globals

db = Database('my_library.db')

def message_handler(update, context):
    text = update.message.text
    user = db.get_user_by_chat_id(update.message.chat_id)


    if text and (text.lower() not in ['uzbek tili', 'русский', 'english'] and user['lang_id'] is None):
        buttons = [
        [KeyboardButton(text=globals.BTN_LANG_UZ)],
        [KeyboardButton(text=globals.BTN_LANG_RU)],
        [KeyboardButton(text=globals.BTN_LANG_EN)]
        ]
        update.message.reply_text(
            text=globals.CHOOSE_LANG,
            reply_markup=ReplyKeyboardMarkup(
                keyboard = buttons,
                one_time_keyboard = True,
                resize_keyboard = True
            )
        )
    elif text and (text.lower() in ['uzbek tili', 'english', 'русский']) and user['lang_id'] is None:
        db.update_users(user['chat_id'], 'lang_id', ['uzbek tili', 'русский', 'english'].index(text.lower()) + 1)
        print(user)
        menu(update, context, update.message.chat_id)

    elif globals.ADDING_BOOKS:
        if  text and text.count('-') and text.count('-')%2 == 0:
            lst_of_books = text.splitlines()
            for book in lst_of_books:
                if book.count('-') == 2:
                    book_category, book_name, author_name = [i.strip() for i in book.split('-')]
                    db.add_book(book_name, book_category, author_name)
                    globals.NAME_CATEGORY_AUTHOR = True


        if globals.PHOTO_SAVED and globals.DOCUMENT_SAVED and globals.NAME_CATEGORY_AUTHOR:
            update.message.reply_text(text=['Qo‘shish yakunlandi ✅', 'Добавление завершено ✅', 'Adding is Done ✅'][user['lang_id']-1])
            globals.ADDING_BOOKS = globals.PHOTO_SAVED = globals.DOCUMENT_SAVED = globals.NAME_CATEGORY_AUTHOR = False
            menu(update, context, update.message.chat_id)
        elif not globals.NAME_CATEGORY_AUTHOR:
            update.message.reply_text(text="Invalid input!")
            update.message.reply_text(text=globals.ADD_BOOK_REQUEST[user['lang_id']])
        elif not globals.PHOTO_SAVED:
            update.message.reply_text(text=globals.BOOK_COVER[user['lang_id']])
        elif not globals.DOCUMENT_SAVED:
            update.message.reply_text(text=globals.DOCUMENT_REQUEST[user['lang_id']])


    elif globals.REMOVE_BOOKS:
        globals.REMOVE_BOOKS = False
        if text:
            books = text.splitlines()
            for book in books:
                db.remove_book(book)
            update.message.reply_text(text=['O‘chirish yakunlandi ✅', 'Удаление завершено ✅', 'Removing is Done ✅'][user['lang_id']-1])
            menu(update, context, update.message.chat_id)
        else:
            globals.REMOVE_BOOKS = True
            update.message.reply_text(text="Invalid input!")
            update.message.reply_text(text=globals.REMOVE_BOOK_REQUEST[user['lang_id']])
    else:
        globals.ADDING_BOOKS = globals.REMOVING_BOOKS = False

def menu(update, context, user_id):
    user = db.get_user_by_chat_id(user_id)
    buttons = [
        [InlineKeyboardButton(text=globals.BOOKS[user['lang_id']], callback_data='books'),
         InlineKeyboardButton(text=globals.ADD_BOOK[user['lang_id']], callback_data='addbook')],
        [InlineKeyboardButton(text=globals.BTN_SETTINGS[user['lang_id']], callback_data='settings'),
         InlineKeyboardButton(text=globals.REMOVE_BOOK[user['lang_id']], callback_data='removebook')],
        [InlineKeyboardButton(text='ℹ info', callback_data='info')]
    ]
    context.bot.send_message(
        chat_id=user_id,
        text=globals.MENU[user['lang_id']],
        reply_markup=InlineKeyboardMarkup(buttons)
    )


def photo_handler(update, context):
    if globals.ADDING_BOOKS and not globals.PHOTO_SAVED:
        photo = update.message.photo[-1].get_file()
        book_id = db.get_last_book_id()
        user = db.get_user_by_chat_id(update.message.chat_id)
        photo.download(custom_path=f'images/image_{book_id}.jpg')
        db.update_book(book_id, 'image', f"images/image_{book_id}.jpg")
        update.message.reply_text(text=globals.PHOTO_DOWNLOADED[user['lang_id']])
        globals.PHOTO_SAVED = True
        message_handler(update, context)

def document_handler(update, context):
    if globals.ADDING_BOOKS and not globals.DOCUMENT_SAVED:
        document = update.message.document
        user = db.get_user_by_chat_id(update.message.chat_id)
        if document.file_name.lower().endswith('.pdf'):
            document = document.get_file()
            book_id = db.get_last_book_id()
            document.download(custom_path=f"files/file_{book_id}.pdf")
            db.update_book(book_id, 'file', f"files/file_{book_id}.pdf")
            update.message.reply_text(text=globals.DOCUMENT_DOWNLOADED[user['lang_id']])
            globals.DOCUMENT_SAVED = True
            message_handler(update, context)
        else:
            update.message.reply_text(text=globals.NOT_PDF[user['lang_id']])
            update.message.reply_text(text=globals.DOCUMENT_REQUEST[user['lang_id']])