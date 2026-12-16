import sqlite3


DB_NAME = "reminders.db"


def init_db():
    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            chat_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            remind_at TEXT NOT NULL,
            is_sent INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        timezone TEXT NOT NULL
    )
""")
    connection.commit()
    connection.close()


def add_reminder(user_id, chat_id, message, remind_at):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO reminders (user_id, chat_id, message, remind_at)
        VALUES (?, ?, ?, ?)
        """,
        (user_id, chat_id, message, remind_at),
    )

    reminder_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return reminder_id


def list_reminders(user_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, message, remind_at, is_sent
        FROM reminders
        WHERE user_id = ?
        ORDER BY remind_at ASC
        """,
        (user_id,),
    )

    reminders = cursor.fetchall()

    connection.close()

    return reminders


def delete_reminder(reminder_id, user_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM reminders
        WHERE id = ? AND user_id = ?
        """,
        (reminder_id, user_id),
    )

    connection.commit()

    deleted = cursor.rowcount

    connection.close()

    return deleted


def set_user_timezone(user_id, timezone):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO users (user_id, timezone)
        VALUES (?, ?)
        ON CONFLICT(user_id)
        DO UPDATE SET timezone = excluded.timezone
        """,
        (user_id, timezone),
    )

    connection.commit()
    connection.close()


def get_user_timezone(user_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT timezone FROM users WHERE user_id = ?", (user_id,))

    result = cursor.fetchone()
    connection.close()

    if result:
        return result[0]

    return None


if __name__ == "__main__":
    init_db()

    set_user_timezone(1250, "Asia/Tehran")

    timezone = get_user_timezone(1250)

    print(f"User timezone: {timezone}")

    set_user_timezone(1250, "Europe/Berlin")

    timezone = get_user_timezone(1250)

    print(f"Updated timezone: {timezone}")
