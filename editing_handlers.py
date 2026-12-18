from telegram.ext import ConversationHandler
from re import fullmatch
import database


WAITING_FILM_NUMBER, WAITING_EDIT_FIELD, WAITING_EDIT_TITLE, WAITING_EDIT_CATEGORY, WAITING_EDIT_SCORE = range(1, 6)

categories = ["просмотрено", "запланированно"]

fields = {"название": WAITING_EDIT_TITLE, "категория": WAITING_EDIT_CATEGORY, "оценка": WAITING_EDIT_SCORE}


async def start_edit(update, context):
    user_id = update.effective_user.id
    context.user_data["editing_film"] = {}

    films = database.get_films(user_id)

    if films is None:
        await update.message.reply_text("У тебя еще нет добавленных фильмов")
        return ConversationHandler.END

    msg_films = "Твои Фильмы:\n\n"
    for row in enumerate(films):
        k = row[0]
        film = row[1]
        title, category, score = film[2], film[3], ("" if film[4] is None else film[4])
        msg_films += f"{k + 1}. {title} {category} {score}\n"

    msg_films += "\nНапиши номер фильма, который хочешь изменить"
    msg_films += "\n\nДля отмены напиши /cancel_edit"

    await update.message.reply_text(msg_films)

    return WAITING_FILM_NUMBER


async def receive_film_number(update, context):
    film_number = update.message.text
    films = database.get_films(update.effective_user.id)

    if not film_number.isdigit():
        await update.message.reply_text("Введи число")
        return WAITING_FILM_NUMBER

    film_number = int(film_number)

    if film_number > len(films) or film_number <= 0:
        await update.message.reply_text("Фильм с таким номером не существует")
        return WAITING_FILM_NUMBER

    context.user_data["editing_film"]["film_number"] = film_number
    context.user_data["editing_film"]["film_id"] = films[film_number - 1][0]

    await update.message.reply_text(f"Теперь введи, что у фильма хочешь поменять ({", ".join(fields)})")

    return WAITING_EDIT_FIELD


async def receive_edit_field(update, context):
    field = update.message.text.strip().lower()

    if field not in fields:
        await update.message.reply_text(f"Есть только {", ".join(fields)}, попробуй снова")

        return WAITING_EDIT_FIELD

    await update.message.reply_text(f"Введи на что ты хочешь изменить {field}")

    return fields[field]


async def edit_title(update, context):
    new_title = update.message.text.strip()
    film_id = context.user_data["editing_film"]["film_id"]

    database.edit_film("title", new_title, film_id)

    await update.message.reply_text("Название успешно изменено")

    context.user_data.pop("editing_film")

    return ConversationHandler.END


async def edit_category(update, context):
    new_category = update.message.text.strip().lower()
    film_id = context.user_data["editing_film"]["film_id"]

    if new_category not in categories:
        await update.message.reply_text(f"Такой категории нет ({"".join(categories)})")
        return WAITING_EDIT_CATEGORY

    database.edit_film("category", new_category, film_id)

    if new_category == "просмотрено":
        await update.message.reply_text("Ну раз уж просмотрено, значит и оценку можно дать")
        return WAITING_EDIT_SCORE

    await update.message.reply_text("Категория успешно изменена")

    context.user_data.pop("editing_film")

    return ConversationHandler.END


async def edit_score(update, context):
    new_score = update.message.text.strip()
    film_id = context.user_data["editing_film"]["film_id"]

    if not fullmatch(r"[1-9][0-9]*(\.[1-9][0-9]+)?", new_score):
        await update.message.reply_text("Я такого не знаю, давай заново")
        return WAITING_EDIT_SCORE

    new_score = float(new_score)
    if new_score > 10:
        await update.message.reply_text("Это многовато, подумай еще")
        return WAITING_EDIT_SCORE

    database.edit_film("score", new_score, film_id)

    await update.message.reply_text("Оценка успешно изменена")

    context.user_data.pop("editing_film")

    return ConversationHandler.END


async def cancel_edit(update, context):
    context.user_data.pop("editing_film")

    await update.message.reply_text("Изменение фильма прервано")

    return ConversationHandler.END

