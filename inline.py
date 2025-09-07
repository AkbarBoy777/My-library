from telegram import *
from telegram.ext import *
from database import *
from messages import *
import globals
import webbrowser

db = Database('my_library.db')

def inline_handler(update, context):
    query = update.callback_query
    user_id = query.from_user.id
    user = db.get_user_by_chat_id(user_id)
    s = query.data.split("_")

    globals.ADDING_BOOKS = globals.REMOVE_BOOKS = False


    if len(s) == 1:
        if query.data == 'menu':
            query.message.delete()
            menu(update, context, user_id)

        elif query.data == 'books':
            categories = db.get_books()
            buttons = []
            row = []

            for category in categories:
                category_name = str(category['book_name'])
                row.append(InlineKeyboardButton(
                    text=category_name.split("___")[user['lang_id']-1] if category_name.count("___") else category_name,
                    callback_data=f"book_{category['book_id']}"
                ))

                if len(row) == 2:  # 2 buttons per row
                    buttons.append(row)
                    row = []

            if row:  # append leftover buttons if any
                buttons.append(row)

            buttons.append([InlineKeyboardButton(
                text=globals.BACK_TO_MENU[user['lang_id']],
                callback_data='menu'
            )])


            query.message.delete() # deleting
            update.callback_query.message.reply_text(
                text=globals.CHOOSE_CATEGORY[user['lang_id']],
                reply_markup=InlineKeyboardMarkup(buttons)
            )

        elif query.data == 'addbook':
            globals.ADDING_BOOKS = True
            button = [[InlineKeyboardButton(text=globals.BACK_TO_MENU[user['lang_id']], callback_data='menu')]]
            query.message.delete()  # deleting
            context.bot.send_message(chat_id=user_id, text=globals.ADD_BOOK_REQUEST[user['lang_id']], reply_markup=InlineKeyboardMarkup(button))


        elif query.data == 'removebook':
            globals.REMOVE_BOOKS = True
            button = [[InlineKeyboardButton(text=globals.BACK_TO_MENU[user['lang_id']], callback_data='menu')]]
            query.message.delete()  # deleting
            context.bot.send_message(chat_id=user_id, text=globals.REMOVE_BOOK_REQUEST[user['lang_id']], reply_markup=InlineKeyboardMarkup(button))

        elif query.data == 'settings':
            button = [
                [InlineKeyboardButton(text=globals.BTN_LANG_UZ, callback_data='update_lang_uz')],
                [InlineKeyboardButton(text=globals.BTN_LANG_RU, callback_data='update_lang_ru')],
                [InlineKeyboardButton(text=globals.BTN_LANG_EN, callback_data='update_lang_en')],
            ]
            query.message.delete()  # deleting
            update.callback_query.message.reply_text(text=globals.BTN_SETTINGS[user['lang_id']], reply_markup=InlineKeyboardMarkup(button))

        elif query.data == 'info':
            button = [
                [InlineKeyboardButton(text=globals.BACK_TO_MENU[user['lang_id']], callback_data='menu')]
            ]
            query.message.delete()  # deleting
            update.callback_query.message.reply_text(text=globals.INFO[user['lang_id']], reply_markup=InlineKeyboardMarkup(button))

    elif len(s) == 2:
        if s[0] == 'book':
            categories = db.get_books(int(s[1]))
            buttons = []
            row = []
            for category in categories:
                row.append(InlineKeyboardButton(
                    text=category['book_name'],
                    callback_data=f"book_{s[1]}_{category['book_id']}"
                ))

                if len(row) == 2:
                    buttons.append(row)
                    row = []
            if row:
                buttons.append(row)
            buttons.append([InlineKeyboardButton(
                text=globals.BACK[user['lang_id']],
                callback_data='books'
            )])
            query.message.delete()  # deleting
            update.callback_query.message.reply_text(
                text=globals.CHOOSE_BOOK[user['lang_id']],
                reply_markup=InlineKeyboardMarkup(buttons)
            )
    if len(s) == 3:
        if s[0] == 'update' and s[1] == 'lang':
            db.update_users(user_id, 'lang_id', ['uz', 'ru', 'en'].index(s[2]) + 1)
            query.message.delete()  # deleting
            menu(update, context, user_id)
        elif s[0] == 'get' and s[1] == 'pdf':
            book = db.get_book_info(s[2])
            book_id = int(s[2])

            buttons = [[InlineKeyboardButton(text=globals.BACK[user['lang_id']], callback_data=f'book_{book["book_parent_id"]}_{book_id}')]]
            query.message.delete()  # deleting
            update.callback_query.message.reply_text(globals.DOWNLOADING[user['lang_id']])
            with open(f"{book['file']}", 'rb') as file:
                update.callback_query.message.reply_document(
                    caption=book['book_name'],
                    document = file,
                    reply_markup=InlineKeyboardMarkup(buttons)
                )

        elif s[0] == 'book':
            book = db.get_book_info(s[2])
            buttons = [
                [InlineKeyboardButton(text=globals.GET_PDF[user['lang_id']], callback_data=f'get_pdf_{book["book_id"]}')],
                [InlineKeyboardButton(text=globals.BACK[user['lang_id']], callback_data=f'book_{s[1]}')]
                ]
            query.message.delete()  # deleting
            with open(f"{book['image']}", 'rb') as photo:
                update.callback_query.message.reply_photo(
                    photo = photo,
                    caption=f"""<b>{['Kitob nomi', 'Название книги','Book Name'][user['lang_id']-1]}</b>: {book['book_name']},
<b>{['Muallif', 'Автор', 'Author'][user['lang_id']-1]}</b>: {book['author_name']},
<b>{['Kategoriya', 'Категория', 'Category'][user['lang_id']-1]}</b>: {globals.IND_TO_CATEGORY[user['lang_id']][int(book['book_parent_id'])-1]}""",
                    reply_markup=InlineKeyboardMarkup(buttons),
                    parse_mode="HTML"
                )

