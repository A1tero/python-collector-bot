from telegram.ext import ConversationHandler
import database
from re import fullmatch


WAITING_DELETE_FILM = range(1, 2)


async def start_delete(update, context):
    films = database.get_films(update.effective_user.id)

    msg = "Выбери фильм, который хочешь удалить:\n\n"

    for k, film in enumerate(films):
        title, category, score = film[2], film[3], ("" if film[4] is None else film[4])
        msg += f"{k + 1}. {title} {category} {score}\n"

    await update.message.reply_text(msg)

    return WAITING_DELETE_FILM


async def select_film(update, context):
    film_number = update.message.text
    films = database.get_films(update.effective_user.id)

    if not film_number.isdigit():
        await update.message.reply_text("Это что вообще, введи число")
        return WAITING_DELETE_FILM

    film_number = int(film_number)

    if film_number <= 0 or film_number >= len(films):
        await update.message.reply_text("Такого фильма нет, пробуй еще раз")
        return WAITING_DELETE_FILM

    database.delete_film(films[film_number - 1][0])

    await update.message.reply_text("Фильм успешно удален")

    return ConversationHandler.END


async def cancel_delete(update, context):
    await update.message.reply_text("Удаление прервано")

    return ConversationHandler.END

