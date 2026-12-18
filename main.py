import os
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from dotenv import load_dotenv
from general_handlers import *
from adding_handlers import *
from editing_handlers import *
from deleting_handlers import *
from database import database_init

load_dotenv()

TOKEN = os.getenv("TOKEN")

if TOKEN is None:
    raise ValueError("TOKEN environment variable not found")


def main():
    database_init()

    bot = Application.builder().token(TOKEN).build()

    bot.add_handler(CommandHandler('start', start))
    bot.add_handler(CommandHandler('help', bot_help))
    bot.add_handler(CommandHandler('films', show_films))

    bot.add_handler(ConversationHandler(
        entry_points = [CommandHandler("add", start_add)],
        states = {WAITING_NEW_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_title)],
                  WAITING_NEW_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_category)],
                  WAITING_NEW_SCORE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_score)]
                  },
        fallbacks = [CommandHandler("cancel_add", cancel_add)]
    ))
    bot.add_handler(ConversationHandler(
        entry_points=[CommandHandler("edit", start_edit)],
        states = {WAITING_FILM_NUMBER: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_film_number)],
                  WAITING_EDIT_FIELD: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_edit_field)],
                  WAITING_EDIT_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_title)],
                  WAITING_EDIT_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_category)],
                  WAITING_EDIT_SCORE: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_score)]
                  },
        fallbacks = [CommandHandler("cancel_edit", cancel_edit)]
    ))
    bot.add_handler(ConversationHandler(
        entry_points=[CommandHandler("delete", start_delete)],
        states = {WAITING_DELETE_FILM: [MessageHandler(filters.TEXT & ~filters.COMMAND, select_film)]
                  },
        fallbacks = [CommandHandler("cancel_delete", cancel_delete)]
    ))

    bot.run_polling()


if __name__ == "__main__":
    main()

