"""
Flask Application Factory
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from celery import Celery
import logging

# Initialize extensions
db = SQLAlchemy()
celery = Celery(__name__)
logger = logging.getLogger(__name__)


def create_app(config_class):
    """Create Flask application"""
    
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize
    config_class.init_app(app)
    db.init_app(app)
    CORS(app)
    
    # Configure Celery
    celery.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
        task_serializer=app.config['CELERY_TASK_SERIALIZER'],
        accept_content=app.config['CELERY_ACCEPT_CONTENT'],
        timezone=app.config['CELERY_TIMEZONE'],
        task_track_started=app.config['CELERY_TASK_TRACK_STARTED'],
        task_time_limit=app.config['CELERY_TASK_TIME_LIMIT'],
    )
    
    # Create tables
    with app.app_context():
        from app import models
        db.create_all()
        logger.info("✓ Database tables created")
    
    # Register blueprints
    from app.routes import main_bp, api_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')
    
    logger.info(f"✓ Flask app created")
    
    return app
