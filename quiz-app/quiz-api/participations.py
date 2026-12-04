
from question_repository import get_connection, select_answers

from participation_repository import (
    insert_participation,
    select_scores,
    delete_all_participations
)


def add_participation(player_name, answers):

    if not isinstance(player_name, str) or not player_name.strip():
        raise ValueError("Invalid player name")

    if not isinstance(answers, list):
        raise ValueError("Invalid answers")

    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        cursor.execute(
            """
            SELECT id FROM questions
            ORDER BY position ASC
            """
        )

        questions = cursor.fetchall()

        if len(answers) != len(questions):
            raise ValueError("Invalid number of answers")

        score = 0

        for index, question in enumerate(questions):

            possible_answers = select_answers(
                cursor, question["id"]
            )

            selected_answer = answers[index]

            if (
                not isinstance(selected_answer, int)
                or isinstance(selected_answer, bool)
                or selected_answer < 1
                or selected_answer > len(possible_answers)
            ):
                raise ValueError("Invalid answer")

            if possible_answers[selected_answer - 1]["isCorrect"]:
                score += 1

        insert_participation(cursor, player_name, score)

        connection.commit()

        return {
            "playerName": player_name,
            "score": score
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def clear_participations():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN IMMEDIATE")

        delete_all_participations(cursor)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_quiz_info():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("BEGIN")

        cursor.execute("SELECT COUNT(*) FROM questions")

        size = cursor.fetchone()[0]

        scores = select_scores(cursor)

        return {
            "size": size,
            "scores": scores
        }

    finally:
        connection.close()
