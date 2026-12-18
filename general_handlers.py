import database


async def start(update, context):   # /start
    username = update.message.from_user.username

    await update.message.reply_text(f"Привет, {username}! \n\n"
                                    f"Чтобы посмотреть все комманды напиши /help")


async def bot_help(update, context):    # /help

    await update.message.reply_text("Комманды доступные в боте: \n\n"
                                    "• /add - добавить фильм\n"
                                    "• /films - твоя коллекция фильмов\n"
                                    "• /edit - изменить фильм\n"
                                    "• /delete - удалить фильм")


async def show_films(update, context):
    films = database.get_films(update.effective_user.id)

    if films is None:
        await update.message.reply_text("У тебя еще нет добавленных фильмов")
        return

    text = ""
    for k, film in enumerate(films):
        title, category, score = film[2], film[3], ("" if film[4] is None else film[4])
        text += f"{k + 1}. {title} {category} {score}\n"

    await update.message.reply_text(text)



