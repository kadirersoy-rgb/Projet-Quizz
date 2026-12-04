
def insert_participation(cursor, player_name, score):
    cursor.execute(
        """
        INSERT INTO participations (player_name, score)
        VALUES (?, ?)
        """,
        (player_name, score)
    )


def select_scores(cursor):
    cursor.execute(
        """
        SELECT player_name, score
        FROM participations
        ORDER BY score DESC, id ASC
        """
    )

    rows = cursor.fetchall()

    scores = []

    for row in rows:
        scores.append({
            "playerName": row["player_name"],
            "score": row["score"]
        })

    return scores


def delete_all_participations(cursor):
    cursor.execute("DELETE FROM participations")
