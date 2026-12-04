
from question_repository import get_connection


def initialize_database(reset=False):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        if reset:
            cursor.execute("DROP TABLE IF EXISTS answers")
            cursor.execute("DROP TABLE IF EXISTS questions")
            cursor.execute("DROP TABLE IF EXISTS participations")

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position INTEGER NOT NULL UNIQUE,
                title TEXT NOT NULL,
                text TEXT NOT NULL,
                image TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                is_correct INTEGER NOT NULL 
                    CHECK (is_correct IN (0, 1)),
                answer_order INTEGER NOT NULL,
                FOREIGN KEY (question_id)
                    REFERENCES questions(id)
                    ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS participations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT NOT NULL,
                score INTEGER NOT NULL
            )
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized")
