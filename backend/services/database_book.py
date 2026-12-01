from flask import Blueprint, request, jsonify, session
from database import get_connection
from psycopg import Error


def insert_book(cursor, title, pages, user_id):
    """Salvesta raamat ja selle leheküljed pooleliolevas tehingus."""
    cursor.execute(
        """
        INSERT INTO books (user_id, title)
        VALUES (%s, %s)
        RETURNING id, user_id, title
        """,
        (user_id, title),
    )
    book = cursor.fetchone()
    created_pages = []
    for position, page_id in enumerate(pages, start=1):
        cursor.execute(
            """
            INSERT INTO book_pages (book_id, page_id, position)
            VALUES (%s, %s, %s)
            RETURNING page_id
            """,
            (book["id"], page_id, position),
        )
        created_pages.append(cursor.fetchone()["page_id"])

    return book, created_pages


def make_book_database(title, pages, length, user_id):
    """Make a book."""

    if not isinstance(title, str):
        return jsonify({"error": "Pealkiri peab olema str"}), 400
    title = title.strip()
    if not title:
        return jsonify({"error": "pealkiri on kohustuslik"}), 400
    if len(title) > 100:
        return jsonify({"error": "Pealkiri võib olla kuni 100 märki"}), 400

    if not isinstance(pages, list) or any(type(page) is not int for page in pages):
        return jsonify({"error": "Lehed peavad olema täisarvude list."}), 400

    if len(set(pages)) != len(pages):
        return jsonify({"error": "Lehed peavad olema unikaalsed."}), 400

    if not isinstance(length, int):
        return jsonify({"error": "Lehtede arv peab olema int"}), 400
    if not 0 < length < 21:
        return jsonify({"error": "Lehtede arv peab olema 1-20"}), 400
    if len(pages) != length:
        return jsonify({"error": "Lehtede arv ja raamatu pikkus peavad olema samad"}), 400
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id FROM coloring_pages WHERE id = ANY(%s)",
                    (pages,),
                )
                if len(cursor.fetchall()) != len(pages):
                    return jsonify({"error": "Vähemalt üks valitud lehekülg puudub."}), 400
                book, created_pages = insert_book(cursor, title, pages, user_id)

    except Error as error:
        print(error)
        return jsonify({"error": "Raamatu loomine ebaõnnestus. Proovi hiljem uuesti."}), 500

    return jsonify({"message": "Raamatu loomine õnnestus", "book": {"id": book["id"], "owner": book["user_id"], "title": book["title"], "pages": created_pages, "length": length}}), 200


def get_book_database(book_id, user_id):
    """Return a saved book and its pages only to its owner."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, title FROM books WHERE id = %s AND user_id = %s", (book_id, user_id))
            book = cursor.fetchone()
            if book is None:
                return jsonify({"error": "Värviraamatut ei leitud."}), 404
            cursor.execute(
                """
                SELECT p.id, p.title, p.file_path, p.category_id, c.name AS category
                FROM book_pages bp
                JOIN coloring_pages p ON p.id = bp.page_id
                JOIN categories c ON c.id = p.category_id
                WHERE bp.book_id = %s
                ORDER BY bp.position
                """,
                (book_id,),
            )
            pages = cursor.fetchall()
    return jsonify({"book": {"id": book["id"], "title": book["title"], "pages": pages}}), 200


def update_book_database(book_id, title, pages, user_id):
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 100:
        return jsonify({"error": "Pealkiri peab olema 1–100 märki."}), 400
    if not isinstance(pages, list) or not 1 <= len(pages) <= 20 or any(type(page) is not int for page in pages):
        return jsonify({"error": "Vali raamatule 1–20 korrektset lehekülge."}), 400
    if len(set(pages)) != len(pages):
        return jsonify({"error": "Lehed peavad olema unikaalsed."}), 400
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM books WHERE id = %s AND user_id = %s FOR UPDATE", (book_id, user_id))
                if cursor.fetchone() is None:
                    return jsonify({"error": "Värviraamatut ei leitud."}), 404
                cursor.execute("SELECT id FROM coloring_pages WHERE id = ANY(%s)", (pages,))
                if len(cursor.fetchall()) != len(pages):
                    return jsonify({"error": "Vähemalt üks valitud lehekülg puudub."}), 400
                cursor.execute("UPDATE books SET title = %s WHERE id = %s", (title.strip(), book_id))
                cursor.execute("DELETE FROM book_pages WHERE book_id = %s", (book_id,))
                for position, page_id in enumerate(pages, start=1):
                    cursor.execute("INSERT INTO book_pages (book_id, page_id, position) VALUES (%s, %s, %s)", (book_id, page_id, position))
    except Error as error:
        print(error)
        return jsonify({"error": "Raamatu salvestamine ebaõnnestus."}), 500
    return jsonify({"message": "Raamat salvestati", "book": {"id": book_id, "title": title.strip(), "pages": pages}}), 200
