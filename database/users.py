
from database.connection import get_connection
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def add_user(name, email, password, phone=None):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        hashed_password = password_hash.hash(password)

        query = """
            INSERT INTO Users (name, email, phone, password_hash)
            VALUES (?, ?, ?, ?)
        """

        cursor.execute(
            query,
            (name, email, phone, hashed_password)
        )

        connection.commit()

        return {
            "success": True,
            "message": "User registered successfully"
        }

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def verify_user(email, password):
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT user_id, name, email, password_hash
            FROM Users
            WHERE email = ?
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user is None or not user.password_hash:
            return None

        if not password_hash.verify(password, user.password_hash):
            return None

        return {
            "user_id": user.user_id,
            "name": user.name,
            "email": user.email
        }

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
