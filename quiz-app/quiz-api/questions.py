from question_model import Question
from question_repository import (
    get_connection,
    insert_question,
    row_to_question,
    select_answers
)


def add_question(question: Question):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("BEGIN")

        cursor.execute("SELECT COUNT(*) FROM questions")
        count = cursor.fetchone()[0]

        position = question.position

        if position is None:
            position = count + 1

        if not isinstance(position, int) or isinstance(position, bool):
            raise ValueError("Invalid position")

        if position < 1 or position > count + 1:
            raise ValueError("Invalid position")

        # Récupérer les questions à décaler
        cursor.execute(
            """
            SELECT id
            FROM questions
            WHERE position >= ?
            ORDER BY position DESC
            """,
            (position,)
        )

        ids_to_shift = [row["id"] for row in cursor.fetchall()]

        # Positions temporaires négatives pour éviter
        # les conflits avec la contrainte UNIQUE
        for question_id in ids_to_shift:
            cursor.execute(
                """
                UPDATE questions
                SET position = -position
                WHERE id = ?
                """,
                (question_id,)
            )

        # Repositionner les questions décalées
        for question_id in ids_to_shift:
            cursor.execute(
                """
                UPDATE questions
                SET position = -position + 1
                WHERE id = ?
                """,
                (question_id,)
            )

        question.position = position

        # Insertion via notre interface Modèle-BDD
        insert_question(cursor, question)

        connection.commit()

        return question.id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def _get_question(query, value):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN")

        cursor.execute(query, (value,))
        row = cursor.fetchone()

        if row is None:
            return None

        question = row_to_question(row)

        question.possible_answers = select_answers(
            cursor, question.id
        )

        return question

    finally:
        connection.close()


def get_question_by_id(question_id: int):
    return _get_question(
        "SELECT * FROM questions WHERE id = ?",
        question_id
    )


def get_question_by_position(position: int):
    return _get_question(
        "SELECT * FROM questions WHERE position = ?",
        position
    )


def delete_question(question_id: int):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute(
            "SELECT position FROM questions WHERE id = ?",
            (question_id,)
        )

        row = cursor.fetchone()

        if row is None:
            connection.rollback()
            return False

        position = row["position"]

        cursor.execute(
            "DELETE FROM questions WHERE id = ?",
            (question_id,)
        )

        # Décalage des questions suivantes
        cursor.execute(
            """
            SELECT id FROM questions
            WHERE position > ?
            ORDER BY position ASC
            """,
            (position,)
        )

        rows = cursor.fetchall()

        for row in rows:
            cursor.execute(
                """
                UPDATE questions
                SET position = position - 1
                WHERE id = ?
                """,
                (row["id"],)
            )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_all_questions():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute("DELETE FROM questions")

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

