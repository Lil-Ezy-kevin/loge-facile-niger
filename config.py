import os
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IS_VERCEL = bool(os.environ.get('VERCEL'))
IS_PROD = bool(os.environ.get('RENDER') or IS_VERCEL)

_secret = os.environ.get('SECRET_KEY', '')
_admin_pwd = os.environ.get('ADMIN_PASSWORD', '')
if IS_PROD and (not _secret or not _admin_pwd):
    raise RuntimeError("Variables manquantes : SECRET_KEY et ADMIN_PASSWORD doivent etre definies sur Render.")
if not _secret:
    _secret = secrets.token_hex(32)
    print("[DEV] SECRET_KEY non definie : cle temporaire.")
if not _admin_pwd:
    _admin_pwd = secrets.token_urlsafe(12)
    print("[DEV] ADMIN_PASSWORD non definie. Mot de passe admin temporaire :", _admin_pwd)

class Config:
    SECRET_KEY = _secret
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = _admin_pwd
    DATABASE = os.environ.get('DATABASE_PATH', '/tmp/logefacile.db' if IS_VERCEL else os.path.join(BASE_DIR, 'logefacile.db'))
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/tmp/uploads' if IS_VERCEL else os.path.join(BASE_DIR, 'static', 'uploads'))
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'logefacileniger@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME', 'logefacileniger@gmail.com')
    MAIL_RECEIVER = os.environ.get('MAIL_RECEIVER', 'logefacileniger@gmail.com')
    TWILIO_SID = os.environ.get('TWILIO_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_WHATSAPP_FROM = 'whatsapp:+14155238886'
    TWILIO_WHATSAPP_TO = os.environ.get('TWILIO_WHATSAPP_TO', 'whatsapp:+22797431619')
