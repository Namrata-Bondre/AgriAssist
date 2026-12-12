
from database.connection import get_connection


def save_prediction(
    user_id,
    image_path,
    crop=None,
    disease=None,
    confidence=None,
    status="SUPPORTED",
    condition_text=None,
    severity=None,
    recommendation=None
):
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO "Predictions"
            (
                user_id, image_path, crop, disease, confidence,
                status, "condition", severity, recommendation
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                user_id, image_path, crop, disease, confidence,
                status, condition_text, severity, recommendation
            )
        )

        connection.commit()
        print("Prediction saved successfully!")

    except Exception:
        if connection:
            connection.rollback()
        raise

    finally:
        if connection:
            connection.close()
