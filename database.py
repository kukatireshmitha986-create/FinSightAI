import sqlite3


def create_database():

    conn = sqlite3.connect("finance.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        date TEXT,
        type TEXT,
        category TEXT,
        amount REAL
    )
    """)

    conn.commit()
    conn.close()


def add_transaction(username, date, trans_type, category, amount):

    conn = sqlite3.connect("finance.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO transactions
        (username, date, type, category, amount)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            username,
            date,
            trans_type,
            category,
            amount
        )
    )

    conn.commit()
    conn.close()


def get_all_transactions():

    conn = sqlite3.connect("finance.db")

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM transactions"
    )

    data = cursor.fetchall()

    conn.close()

    return data


def get_user_transactions(username):

    conn = sqlite3.connect("finance.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT date, type, category, amount
        FROM transactions
        WHERE username = ?
        """,
        (username,)
    )

    rows = cursor.fetchall()

    conn.close()

    return rows
def get_user_transactions(username):

    conn = sqlite3.connect("finance.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM transactions
        WHERE username = ?
        """,
        (username,)
    )

    rows = cursor.fetchall()

    conn.close()

    return rows