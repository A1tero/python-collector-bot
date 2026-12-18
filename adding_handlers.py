from telegram.ext import ConversationHandler
from re import fullmatch
import database


WAITING_NEW_TITLE, WAITING_NEW_CATEGORY, WAITING_NEW_SCORE = range(1, 4)

categories = ["просмотрено", "запланированно"]


async def start_add(update, context):   # /add
    await update.message.reply_text("Чтобы добавить фильм введи название:")

    context.user_data["added_film"] = dict()

    return  WAITING_NEW_TITLE


async def receive_title(update, context):
    title = update.message.text

    context.user_data["added_film"]["title"] = title

    categories_list = ", ".join(categories)

    await update.message.reply_text(f"Прекрасно, теперь напиши категорию ({categories_list})")

    return WAITING_NEW_CATEGORY


async def receive_category(update, context):
    category = update.message.text.strip().lower()

    if category not in categories:
        await update.message.reply_text("Такого еще нет, напиши заново")

        return WAITING_NEW_CATEGORY

    if category == "просмотрено":
        await update.message.reply_text("Ну раз посмотрел, то дай оценочку")

        context.user_data["added_film"]["category"] = category

        return WAITING_NEW_SCORE

    # process when category is "запланировано"
    await update.message.reply_text("""
                                    Раз не просмотренно, то и оценки пока не будет\n\nФильм успешно добавлен
                                    """)

    context.user_data["added_film"]["category"] = category

    context.user_data["added_film"]["score"] = None

    database.add_film(update.effective_user.id, context.user_data["added_film"])

    context.user_data.pop("added_film")

    return ConversationHandler.END


async def receive_score(update, context):
    score = update.message.text.strip()

    if fullmatch(r"[1-9][0-9]*(\.[1-9][0-9]+)?", score):
        context.user_data["added_film"]["score"] = float(score)
    else:
        await update.message.reply_text("Это че, заново введи")
        return WAITING_NEW_SCORE
    score = float(score)
    if score > 10:
        await update.message.reply_text("Ну тоже давай не загибай, введи поменьше")
        return WAITING_NEW_SCORE

    database.add_film(update.effective_user.id, context.user_data["added_film"])

    await update.message.reply_text("Фильм успешно добавлен")
    context.user_data.pop("added_film")

    return ConversationHandler.END


async def cancel_add(update, context):  # /cancel_add
    context.user_data.pop("added_film")

    await update.message.reply_text("Добавление отменено")

    return ConversationHandler.END
