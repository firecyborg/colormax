from datetime import datetime
from flask import jsonify, current_app
from psycopg import Error
from psycopg.errors import UniqueViolation
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_connection
from flask import session
"""Connect functions with database."""

from flask import Blueprint, request, jsonify
from datetime import datetime, date

def login_database(username, password):
    """Login."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, password_hash, email, birthday
                FROM users
                WHERE username = %s OR email = %s
                """,
                (username, username),
            )
            user = cursor.fetchone()
    if user is None:
        return jsonify({"error": "Vale kasutajanimi või parool"}), 401
    if not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Vale kasutajanimi või parool"}), 401

    session.clear()
    session["user_id"] = user["id"]

    return jsonify({"message": "Sisselogimine õnnestus", "user": {"id": user["id"], "username": user["username"], "email": user["email"], "birthday": user["birthday"].strftime("%d/%m/%Y")}}), 200


def register_database(username, password, email, birthday):
    """Register account."""

    username = (username or "").strip()
    email = (email or "").strip()

    if not username:
        return jsonify({"error": "kasutajanimi on kohustuslik"}), 400
    if not password:
        return jsonify({"error": "parool on kohustuslik"}), 400
    if len(password) < 8:
        return jsonify({"error": "parool peab olema vähemalt 8 märki"}), 400
    if not email:
        return jsonify({"error": "email on kohustuslik"}), 400

    if len(username) > 50:
        return jsonify({"error": "Kasutajanimi võib olla kuni 50 märki"}), 400
    if len(email) > 255:
        return jsonify({"error": "Email võib olla kuni 255 märki"}), 400

    try:
        birthday_date = datetime.strptime(birthday, "%d/%m/%Y").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Sisesta korrektne sünnikuupäev kujul pp/kk/aaaa."}), 400

    if birthday_date > date.today():
        return jsonify({"error": "Sisesta korrektne sünnikuupäev"}), 400
    if birthday_date.year < 1900:
        return jsonify({"error": "Sisesta korrektne sünnikuupäev"}), 400


    password_hash = generate_password_hash(password)

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users
                        (username, email, password_hash, birthday)
                    VALUES (%s, %s, %s, %s) 
                    RETURNING id, username, email, birthday
                    """,
                    (username, email, password_hash, birthday_date),
                )
                user = cursor.fetchone()

    except UniqueViolation:
        return jsonify({"error": "See kasutajanimi või email on juba kasutusel."}), 409

    except Error as error:
        print(error)
        return jsonify({"error": "Kasutaja loomine ebaõnnestus. Proovi hiljem uuesti."}), 500
    session.clear()
    session["user_id"] = user["id"]
    return jsonify({"message": "Kasutaja loomine õnnestus", "user": {"id": user["id"], "username": user["username"], "email": user["email"], "birthday": user["birthday"].strftime("%d/%m/%Y")}}), 200


def get_account_data_database(user_id):
    """Get account data."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, username, email, birthday, created_at
                FROM users
                WHERE id = %s
                """,
                (user_id,),
            )
            user = cursor.fetchone()

            if user is None:
                return jsonify({"error": "Kasutajat ei leitud."}), 401

            cursor.execute(
                """
                SELECT b.id, b.title, b.created_at, COUNT(bp.page_id)::int AS page_count
                FROM books b
                LEFT JOIN book_pages bp ON bp.book_id = b.id
                WHERE b.user_id = %s
                GROUP BY b.id
                ORDER BY b.created_at DESC, b.id DESC
                """,
                (user_id,),
            )
            books = cursor.fetchall()

            cursor.execute(
                "SELECT * FROM orders WHERE user_id = %s",
                (user_id,),
            )
            orders = cursor.fetchall()

    return jsonify({"message": "Andmed edukalt saadud", "user": {"id": user["id"], "username": user["username"], "email": user["email"], "birthday": user["birthday"].strftime("%d/%m/%Y"), "created_at": user["created_at"].isoformat(), "books": books, "orders": orders}}), 200


def delete_account_database(user_id):
    """Delete account."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM orders
                WHERE user_id = %s
                RETURNING id
                """,
                (user_id,),
            )
            orders_deleted = cursor.fetchall()
            cursor.execute(
                """
                DELETE FROM books
                WHERE user_id = %s
                RETURNING id
                """,
                (user_id, ),
            )
            books_deleted = cursor.fetchall()
            cursor.execute(
                """
                DELETE FROM users
                WHERE id = %s
                RETURNING id
                """,
                (user_id,),
            )
            user_deleted = cursor.fetchall()
    return jsonify({"message": "Andmed ja konto edukalt kustutatud", "user": user_deleted, "books": books_deleted, "orders": orders_deleted}), 200

def reset_password_database(username, birthday, new_password):
    try:
        birthday_date = datetime.strptime(birthday, "%d/%m/%Y").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Sisesta sünnipäev kujul pp/kk/aaaa."}), 400
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM users WHERE (username = %s OR email = %s) AND birthday = %s",
                (username, username, birthday_date),
            )
            user = cursor.fetchone()
            if user is None:
                return jsonify({"error": "Kasutajanimi või sünnipäev ei klapi."}), 400
            cursor.execute(
                "UPDATE users SET password_hash = %s WHERE id = %s",
                (generate_password_hash(new_password), user["id"]),
            )
    return jsonify({"message": "Parool on muudetud. Logi uue parooliga sisse."}), 200

