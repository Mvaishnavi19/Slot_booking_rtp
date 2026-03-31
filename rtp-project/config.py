import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-rtp-2024'
    # Use absolute path to avoid any path issues
    SQLALCHEMY_DATABASE_URI = 'sqlite:///rtp_project.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    SQLALCHEMY_ECHO = False
    FLASK_ENV = 'production'
    FLASK_DEBUG = False

class DevelopmentConfig(Config):
    FLASK_ENV = 'development'
    FLASK_DEBUG = True

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}