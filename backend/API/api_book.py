from flask import Blueprint, request, jsonify, session
from services.database_book import get_book_database, make_book_database, update_book_database

book_bp = Blueprint('book', __name__, url_prefix='/api/book')

@book_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify({"error": "Kasutaja peab sisse logitud olema"}), 401
    return get_book_database(book_id, user_id)

@book_bp.route('/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify({"error": "Kasutaja peab sisse logitud olema"}), 401
    data = request.get_json(silent=True) or {}
    return update_book_database(book_id, data.get('title'), data.get('pages'), user_id)

@book_bp.route('/make_book', methods=['POST'])
def make_book():
    data = request.get_json(silent=True) or {}
    title = data.get('title')
    pages = data.get('pages')
    length = data.get('length')
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify({"error": "Kasutaja peab sisse logitud olema"}), 401
    return make_book_database(title, pages, length, user_id)

@book_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify({"error": "Kasutaja peab sisse logitud olema"}), 401
    return get_book_database(book_id, user_id)

