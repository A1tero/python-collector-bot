import os
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ConversationHandler
from dotenv import load_dotenv
from handlers import *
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
    bot.add_handler(CommandHandler('my_films', list_films))

    bot.add_handler(ConversationHandler(
        entry_points = [CommandHandler("add", start_add)],
        states = {WAITING_FOR_TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_title)],
                  WAITING_FOR_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_category)],
                  WAITING_FOR_SCORE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_score)]},
        fallbacks = [CommandHandler("cancel_add", cancel_add)]
    ))

    bot.run_polling()


if __name__ == "__main__":
    main()

