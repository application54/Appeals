from datetime import datetime
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.utils.db import db

bp = Blueprint('applications', __name__)

def get_current_user():
    user_id = get_jwt_identity()
    return db.get_user_by_id(user_id)

@bp.route('/applications/add', methods=['POST'])
def add_application():
    data = request.form
    client_name = data.get('client_name')
    raw_contact = data.get('client_contact')
    description = data.get('description', '')
    contact_type = data.get('contact_type', 'phone')
    if not client_name or not raw_contact:
        return jsonify({'error': 'Заполните все поля!'}), 400
    prefix = {
        'phone': 'Телефон: ',
        'telegram': 'Telegram: ',
        'max': 'Max: '
    }.get(contact_type, '')
    full_contact = f"{prefix}{raw_contact}"
    app_id = db.add_application(client_name, full_contact, description)
    return jsonify({'id': app_id, 'message': 'Заявка успешно создана!'}), 201

@bp.route('/applications', methods=['GET'])
@jwt_required()
def list_applications():
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login.login_page'))
    filter_type = request.args.get('filter', 'new' if current_user['role'] == 'manager' else 'all')
    if current_user['role'] == 'admin':
        if filter_type == 'new':
            apps = db.get_applications(status='new')
        else:
            apps = db.get_applications()
    else:
        if filter_type == 'mine':
            apps = db.get_applications_by_manager(current_user['id'])
        else:
            apps = db.get_applications(only_new=True)
    for app in apps:
        if app.get('created_at') and isinstance(app['created_at'], str):
            try:
                app['created_at'] = datetime.strptime(app['created_at'], '%Y-%m-%d %H:%M:%S')
            except ValueError:
                pass
        if app['manager_id']:
            manager = db.get_user_by_id(app['manager_id'])
            app['manager_name'] = manager['name'] if manager else None
        else:
            app['manager_name'] = None
    return render_template(
        'applications.html',
        applications=apps,
        current_user=current_user,
        main=False,
        active_filter=filter_type
    )

@bp.route('/applications/<int:app_id>/take', methods=['POST'])
@jwt_required()
def take_application(app_id):
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'manager':
        return jsonify({'error': 'Ошибка!'}), 403
    success = db.take_application(app_id, current_user['id'])
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    return jsonify({'error': 'Ошибка!'}), 400

@bp.route('/applications/<int:app_id>/release', methods=['POST'])
@jwt_required()
def release_application(app_id):
    current_user = get_current_user()
    if not current_user:
        return jsonify({'error': 'Ошибка!'}), 401
    app = db.get_application_by_id(app_id)
    if not app:
        return jsonify({'error': 'Ошибка!'}), 404
    if not (current_user['role'] == 'admin' or app['manager_id'] == current_user['id']):
        return jsonify({'error': 'Ошибка!'}), 403
    success = db.release_application(app_id)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    return jsonify({'error': 'Ошибка!'}), 400

@bp.route('/applications/<int:app_id>', methods=['DELETE'])
@jwt_required()
def delete_application(app_id):
    current_user = get_current_user()
    if not current_user or current_user['role'] != 'admin':
        return jsonify({'error': 'Ошибка!'}), 403
    success = db.delete_application(app_id)
    if success:
        return jsonify({'message': 'Успешно!'}), 200
    return jsonify({'error': 'Ошибка!'}), 404
