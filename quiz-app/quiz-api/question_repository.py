
import sqlite3
from pathlib import Path
from question_model import Question

DB_PATH = Path(__file__).resolve().parent / "quiz.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def insert_question(cursor, question: Question):
    cursor.execute(
        """
        INSERT INTO questions (position, title, text, image)
        VALUES (?, ?, ?, ?)
        """,
        (
            question.position,
            question.title,
            question.text,
            question.image
        )
    )

    question.id = cursor.lastrowid

    insert_answers(cursor, question)

    return question


def insert_answers(cursor, question: Question):
    if not isinstance(question.possible_answers, list):
        raise ValueError("Invalid possibleAnswers")

    for index, answer in enumerate(question.possible_answers):
        if (
            not isinstance(answer, dict)
            or not isinstance(answer.get("text"), str)
            or not isinstance(answer.get("isCorrect"), bool)
        ):
            raise ValueError("Invalid answer")

        cursor.execute(
            """
            INSERT INTO answers (
                question_id,
                text,
                is_correct,
                answer_order
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                question.id,
                answer["text"],
                int(answer["isCorrect"]),
                index + 1
            )
        )


def row_to_question(row):
    return Question(
        id=row["id"],
        position=row["position"],
        title=row["title"],
        text=row["text"],
        image=row["image"]
    )


def select_answers(cursor, question_id: int):
    cursor.execute(
        """
        SELECT text, is_correct
        FROM answers
        WHERE question_id = ?
        ORDER BY answer_order ASC
        """,
        (question_id,)
    )

    rows = cursor.fetchall()

    answers = []

    for row in rows:
        answers.append({
            "text": row["text"],
            "isCorrect": bool(row["is_correct"])
        })

    return answers


def update_question_data(cursor, question: Question):
    cursor.execute(
        """
        UPDATE questions
        SET title = ?,
            text = ?,
            image = ?,
            position = ?
        WHERE id = ?
        """,
        (
            question.title,
            question.text,
            question.image,
            question.position,
            question.id
        )
    )

    cursor.execute(
        "DELETE FROM answers WHERE question_id = ?",
        (question.id,)
    )

    insert_answers(cursor, question)


