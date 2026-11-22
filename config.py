import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Vercel : seul /tmp est accessible en ecriture
IS_VERCEL = bool(os.environ.get('VERCEL'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'loge-facile-niger-2025')
    DATABASE = os.environ.get('DATABASE_PATH', '/tmp/logefacile.db' if IS_VERCEL else os.path.join(BASE_DIR, 'logefacile.db'))
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', '/tmp/uploads' if IS_VERCEL else os.path.join(BASE_DIR, 'static', 'uploads'))
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'mp4', 'mov', 'avi'}
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'logefacile.niger@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME', 'logefacile.niger@gmail.com')
    MAIL_RECEIVER = os.environ.get('MAIL_RECEIVER', 'logefacile.niger@gmail.com')
    TWILIO_SID = os.environ.get('TWILIO_SID', '')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_WHATSAPP_FROM = 'whatsapp:+14155238886'
    TWILIO_WHATSAPP_TO = os.environ.get('TWILIO_WHATSAPP_TO', 'whatsapp:+22797431619')
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'LogeFacile2025!')
