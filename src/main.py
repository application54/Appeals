from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_jwt_extended import JWTManager, verify_jwt_in_request, get_jwt_identity
from src.utils.db import db
from src.routes.home import bp as home_bp
from src.routes.login import bp as login_bp
from src.routes.admin import bp as admin_bp
from src.routes.user import bp as user_bp
from src.routes.applications import bp as applications_bp
from src import config

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(config)
    app.secret_key = config.SECRET_KEY
    app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH * 1024 * 1024

    jwt = JWTManager(app)

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_data):
        if request.headers.get('Accept') == 'application/json' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'msg': 'Token has expired'}), 401
        return redirect(url_for('login.login_page'))

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        if request.headers.get('Accept') == 'application/json' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'msg': 'Invalid token'}), 401
        return redirect(url_for('login.login_page'))

    @jwt.unauthorized_loader
    def unauthorized_callback(error):
        if request.headers.get('Accept') == 'application/json' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'msg': 'Missing token'}), 401
        return redirect(url_for('login.login_page'))

    @app.context_processor
    def inject_globals():
        try:
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            current_user = db.get_user_by_id(user_id) if user_id else None
        except:
            current_user = None
        return {
            'social_telegram': config.SOCIAL_TELEGRAM,
            'social_max': config.SOCIAL_MAX,
            'social_vk': config.SOCIAL_VK,
            'social_youtube': config.SOCIAL_YOUTUBE,
            'social_instagram': config.SOCIAL_INSTAGRAM,
            'current_user': current_user
        }

    app.register_blueprint(home_bp)
    app.register_blueprint(login_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(applications_bp)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('not_found.html'), 404

    return app

app = create_app()
