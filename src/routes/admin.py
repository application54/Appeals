from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.utils.db import db

bp = Blueprint('admin', __name__)

def get_current_user():
    user_id = get_jwt_identity()
    return db.get_user_by_id(user_id)

@bp.route('/admin')
@jwt_required()
def admin_panel():
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'admin':
        return redirect(url_for('login.login_page'))
    users = db.get_all_users()
    return render_template('admin.html', current_user=current_user, users=users, main=False)

@bp.route('/admin/create', methods=['POST'])
@jwt_required()
def create_manager():
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    login = request.form.get('login', '').strip()
    password = request.form.get('password', '').strip()
    name = request.form.get('name', '').strip()
    if not login or not password or not name:
        return jsonify({'error': 'Ошибка!'}), 400
    if len(password) < 8:
        return jsonify({'error': 'Ошибка!'}), 400
    user_id = db.create_user(login, password, name)
    if user_id is None:
        return jsonify({'error': 'Ошибка!'}), 400
    return jsonify({'message': 'Успешно!', 'id': user_id}), 201

@bp.route('/admin/<int:user_id>/reset_password', methods=['POST'])
@jwt_required()
def reset_password(user_id):
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    new_password = request.form.get('new_password', '').strip()
    if not new_password or len(new_password) < 8:
        return jsonify({'error': 'Ошибка!'}), 400
    success = db.update_password(user_id, new_password)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    return jsonify({'error': 'Ошибка!'}), 400

@bp.route('/admin/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    if current_user['id'] == user_id:
        return jsonify({'error': 'Ошибка!'}), 400
    success = db.delete_user(user_id)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    return jsonify({'error': 'Ошибка!'}), 400
