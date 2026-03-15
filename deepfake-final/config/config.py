"""
Configuration Settings
"""

import os
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Application configuration"""
    
    # Environment
    ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-CHANGE-THIS-IN-PRODUCTION')
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    
    # Database Configuration
    USE_SQLITE = os.getenv('USE_SQLITE', 'False').lower() == 'true'
    
    if USE_SQLITE:
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR / "data" / "deepfake.db"}'
    else:
        # PostgreSQL (for your setup)
        POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
        POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'postgres')
        POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
        POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
        POSTGRES_DB = os.getenv('POSTGRES_DB', 'deepfake_detection')
        
        SQLALCHEMY_DATABASE_URI = (
            f'postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}'
            f'@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}'
        )
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Redis & Celery
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    REDIS_URL = f'redis://{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}'
    
    CELERY_BROKER_URL = REDIS_URL
    CELERY_RESULT_BACKEND = REDIS_URL
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    CELERY_TASK_TRACK_STARTED = True
    CELERY_TASK_TIME_LIMIT = 30 * 60
    
    # File Upload
    UPLOAD_FOLDER = BASE_DIR / 'app' / 'static' / 'uploads'
    PROCESSED_FOLDER = BASE_DIR / 'processed'
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB
    
    ALLOWED_EXTENSIONS = {
        'video': {'mp4', 'avi', 'mov', 'mkv', 'webm'},
        'image': {'jpg', 'jpeg', 'png', 'bmp', 'webp'},
        'audio': {'mp3', 'wav', 'ogg', 'm4a', 'flac'}
    }
    
    # AI Models
    MODELS_DIR = BASE_DIR / 'models'
    XCEPTION_PATH = MODELS_DIR / 'xception' / 'xception.pth'
    RAWNET2_PATH = MODELS_DIR / 'rawnet2' / 'pre_trained_DF_RawNet2.pth'
    SYNCNET_PATH = MODELS_DIR / 'syncnet' / 'syncnet_v2.model'
    
    # GPU Settings (you have NVIDIA)
    USE_GPU = os.getenv('USE_GPU', 'True').lower() == 'true'
    DEVICE = 'cuda' if USE_GPU else 'cpu'
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', 8))
    
    # LLaMA-2 (using Ollama)
    USE_OLLAMA = os.getenv('USE_OLLAMA', 'True').lower() == 'true'
    OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
    LLAMA_MODEL = os.getenv('LLAMA_MODEL', 'llama2:7b')
    
    # Processing
    VIDEO_FPS = int(os.getenv('VIDEO_FPS', 25))
    AUDIO_SR = int(os.getenv('AUDIO_SAMPLE_RATE', 16000))
    
    # Thresholds
    THRESHOLD_REAL = float(os.getenv('THRESHOLD_REAL', 0.7))
    THRESHOLD_FAKE = float(os.getenv('THRESHOLD_FAKE', 0.3))
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*').split(',')
    
    @staticmethod
    def init_app(app):
        """Initialize app directories"""
        for directory in [
            Config.UPLOAD_FOLDER,
            Config.PROCESSED_FOLDER,
            BASE_DIR / 'logs',
            BASE_DIR / 'data'
        ]:
            directory.mkdir(parents=True, exist_ok=True)
