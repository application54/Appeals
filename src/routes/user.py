from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.utils.db import db

bp = Blueprint('user', __name__)

def get_current_user():
    user_id = get_jwt_identity()
    return db.get_user_by_id(user_id)

@bp.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login.login_page'))
    return render_template('user.html', current_user=current_user, main=False)

@bp.route('/user/update_name', methods=['POST'])
@jwt_required()
def update_name():
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Ошибка!'}), 401
    user_id = request.form.get('user_id')
    new_name = request.form.get('new_name', '').strip()
    if not user_id or not new_name:
        return jsonify({'error': 'Ошибка!'}), 400
    if current_user['id'] != int(user_id) and current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    success = db.update_user(int(user_id), name=new_name)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    else:
        return jsonify({'error': 'Ошибка!'}), 400

@bp.route('/user/update_password', methods=['POST'])
@jwt_required()
def update_password():
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Ошибка!'}), 401
    user_id = request.form.get('user_id')
    new_password = request.form.get('new_password', '')
    if not user_id or not new_password:
        return jsonify({'error': 'Ошибка!'}), 400
    if len(new_password) < 8:
        return jsonify({'error': 'Ошибка!'}), 400
    if current_user['id'] != int(user_id) and current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    success = db.update_password(int(user_id), new_password)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    else:
        return jsonify({'error': 'Ошибка!'}), 400
