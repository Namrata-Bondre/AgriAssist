
from database.connection import get_connection


def get_prediction_history(user_id):
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT prediction_id, user_id, image_path, crop,
                   disease, confidence, created_at
            FROM "Predictions"
            WHERE user_id = %s
            ORDER BY created_at DESC
            """,
            (user_id,)
        )

        return cursor.fetchall()

    finally:
        if connection:
            connection.close()
