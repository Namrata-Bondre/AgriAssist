
from database.connection import get_connection
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def add_user(name, email, password, phone=None):
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        hashed_password = password_hash.hash(password)

        cursor.execute(
            """
            INSERT INTO "Users" (name, email, phone, password_hash)
            VALUES (%s, %s, %s, %s)
            """,
            (name, email, phone, hashed_password)
        )

        connection.commit()
        return {"success": True, "message": "User registered successfully"}

    except Exception:
        if connection:
            connection.rollback()
        raise

    finally:
        if connection:
            connection.close()


def verify_user(email, password):
    connection = None
    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id, name, email, password_hash
            FROM "Users"
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user is None or not user[3]:
            return None

        if not password_hash.verify(password, user[3]):
            return None

        return {
            "user_id": user[0],
            "name": user[1],
            "email": user[2]
        }

    finally:
        if connection:
            connection.close()
