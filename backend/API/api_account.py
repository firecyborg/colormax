from flask import Blueprint, request, jsonify, session
from datetime import datetime
from services.database_account import register_database, login_database, get_account_data_database, delete_account_database
from services.database_account import register_database, login_database, get_account_data_database, delete_account_database, reset_password_database


account_bp = Blueprint('account', __name__, url_prefix='/api/account')

@account_bp.route('/data', methods=['GET'])
def get_account_data():
    """Näiteandmetega"""
    if session.get('user_id') is None:
        return jsonify({"error": "Pole kasutaja seanssi"}), 401
    return get_account_data_database(session.get("user_id"))


@account_bp.route('/login', methods=['POST'])
def login():
    """Näiteandmetega"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    return login_database(username, password)


@account_bp.route('/logout', methods=['POST'])
def logout():
    """Näiteandmetega"""
    session.clear()
    return jsonify({"message": "väljalogimine õnnestus"}), 200


@account_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")
    birthday = data.get("birthday")
    return register_database(username, password, email, birthday)


@account_bp.route('/reset_password', methods=['PATCH'])
def reset_password():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    birthday = data.get("birthday")
    new_password = data.get("new_password")
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Sisesta kasutaja nimi või e-post"}), 400
    if not isinstance(new_password, str) or len(new_password) < 8:
        return jsonify({"error": "Uus parool peab olema vähemalt 8 märki."}), 400
    return reset_password_database(username.strip(), birthday, new_password)


@account_bp.route('/delete', methods=['DELETE'])
def delete_account():
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify({"error": "Pole kasutaja seanssi"}), 401
    response, status = delete_account_database(user_id)
    if status == 200:
        session.clear()
    return response, status









