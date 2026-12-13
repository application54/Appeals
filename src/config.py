import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')

MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH'))

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE = os.path.join(BASE_DIR, os.getenv('DATABASE'))

JWT_TOKEN_LOCATION = os.getenv('JWT_TOKEN_LOCATION').split(',')
JWT_COOKIE_SECURE = os.getenv('JWT_COOKIE_SECURE').lower() == 'true'
JWT_ACCESS_COOKIE_NAME = os.getenv('JWT_ACCESS_COOKIE_NAME')
JWT_COOKIE_CSRF_PROTECT = os.getenv('JWT_COOKIE_CSRF_PROTECT').lower() == 'true'
JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES')))

SOCIAL_TELEGRAM = os.getenv('SOCIAL_TELEGRAM')
SOCIAL_MAX = os.getenv('SOCIAL_MAX')
SOCIAL_VK = os.getenv('SOCIAL_VK')
SOCIAL_YOUTUBE = os.getenv('SOCIAL_YOUTUBE')
SOCIAL_INSTAGRAM = os.getenv('SOCIAL_INSTAGRAM')
