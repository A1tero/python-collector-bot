import sqlite3


def database_init():
    con = sqlite3.connect("films.db")
    cursor = con.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS films (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        score FLOAT)
    """)

    con.commit()
    con.close()


def add_film(user_id, film):
    con = sqlite3.connect("films.db")
    cursor = con.cursor()

    data_tuple = (user_id, film["title"], film["category"], film["score"])

    cursor.execute(
        "INSERT INTO films (user_id, title, category, score) VALUES (?, ?, ?, ?)",
        data_tuple
    )

    con.commit()
    con.close()


def get_films(user_id):
    con = sqlite3.connect("films.db")
    cursor = con.cursor()
    films = []

    try:
        cursor.execute("""
            SELECT * FROM films WHERE user_id = ?
            """, (user_id,))

        films = cursor.fetchall()

    finally:
        con.close()

    if not films:
        return None
    return films


def edit_film(field, value, film_id):
    con = sqlite3.connect("films.db")
    cursor = con.cursor()

    cursor.execute(f"""
        UPDATE films
        SET {field} = ?
        WHERE id = ?
    """, (value, film_id))

    con.commit()
    con.close()


def delete_film(film_id):
    con = sqlite3.connect("films.db")
    cursor = con.cursor()

    cursor.execute("DELETE FROM films WHERE id = ?", (film_id,))

    con.commit()
    con.close()

