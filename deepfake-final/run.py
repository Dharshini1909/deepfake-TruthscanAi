"""
Deepfake Detection Platform - Main Entry Point
"""

import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app import create_app, db
from config.config import Config
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create Flask application
app = create_app(Config)

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    os.makedirs('app/static/uploads', exist_ok=True)
    os.makedirs('processed', exist_ok=True)
    
    logger.info("=" * 60)
    logger.info("🛡️  DEEPFAKE DETECTION PLATFORM")
    logger.info("=" * 60)
    logger.info(f"Environment: {Config.ENV}")
    logger.info(f"Debug Mode: {Config.DEBUG}")
    logger.info(f"Database: {'SQLite' if Config.USE_SQLITE else 'PostgreSQL'}")
    logger.info(f"GPU Enabled: {Config.USE_GPU}")
    logger.info(f"Host: {Config.HOST}:{Config.PORT}")
    logger.info("=" * 60)
    
    # Run application
    try:
        app.run(
            host=Config.HOST,
            port=Config.PORT,
            debug=Config.DEBUG,
            use_reloader=Config.DEBUG
        )
    except KeyboardInterrupt:
        logger.info("\n🛑 Shutting down...")
    except Exception as e:
        logger.error(f"❌ Failed to start: {e}", exc_info=True)
        sys.exit(1)
