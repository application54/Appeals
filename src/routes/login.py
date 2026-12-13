from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_jwt_extended import create_access_token, set_access_cookies, unset_access_cookies
from src.utils.db import db

bp = Blueprint('login', __name__)

@bp.route('/login', methods=['GET'])
def login_page():
    return render_template('login.html', main=False)

@bp.route('/login', methods=['POST'])
def login():
    login = request.form.get('login')
    password = request.form.get('password')
    if not login or not password:
        return jsonify({'error': 'Неверный логин или пароль!'}), 400
    user = db.get_user_by_login(login)
    if not user or user['password'] != db.hash_password(password):
        return jsonify({'error': 'Неверный логин или пароль!'}), 401
    access_token = create_access_token(identity=str(user['id']))
    resp = jsonify({'access_token': access_token})
    set_access_cookies(resp, access_token)
    return resp, 200

@bp.route('/logout', methods=['GET'])
def logout():
    resp = redirect(url_for('home.index'))
    unset_access_cookies(resp)
    return resp
