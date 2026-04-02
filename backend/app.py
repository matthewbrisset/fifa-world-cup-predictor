"""Flask application factory and initialization for FIFA World Cup Predictor.

This module provides the Flask app factory function and global app instance.
Handles initialization of:
- Database (SQLAlchemy)
- Configuration (environment-based)
- Blueprints (web and API routes)
- Error handlers
- Logging

Functions:
    create_app: Application factory function
    setup_logging: Configure application logging
    register_error_handlers: Register global error handlers

The module also creates a default app instance for direct execution.
"""

import logging
import os
import time
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from .config import get_config
from .models import db
from .routes import api_bp, web_bp


def wait_for_db(app, max_retries=60):
    """Wait for database to be ready with retries"""
    from sqlalchemy import text
    logger = logging.getLogger(__name__)
    for attempt in range(max_retries):
        try:
            with app.app_context():
                db.session.execute(text('SELECT 1'))
                db.session.commit()
            logger.info("Database connection successful")
            return True
        except Exception as e:
            logger.warning(f"Database not ready (attempt {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                logger.error(f"Failed to connect to database after {max_retries} attempts")
    return False


def create_app(config=None):
    """Create app
    
    Purpose
    ----------
    Application factory function that creates and configures a Flask app
    instance. Initializes database, blueprints, error handlers, and logging.
    
    Parameters
    -----------
    config : class, optional
        Configuration class to use. If None, uses environment-based config.
        Examples: TestingConfig, DevelopmentConfig, ProductionConfig
    
    Returns
    -----------
    Flask
        Configured Flask application instance ready for use
    """
    app = Flask(__name__, template_folder='../frontend', static_folder='../frontend', static_url_path='/')
    
    # Load configuration
    if config is None:
        config = get_config()
    app.config.from_object(config)
    
    # Initialize database
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)
    
    # Set up logging
    setup_logging(app)
    
    # Wait for database and create tables
    with app.app_context():
        if wait_for_db(app):
            db.create_all()
        else:
            logger = logging.getLogger(__name__)
            logger.error("Failed to connect to database after retries")
    
    # Error handlers
    register_error_handlers(app)
    
    return app


def setup_logging(app):
    """Setup logging
    
    Purpose
    ----------
    Configure application-wide logging with appropriate log level and
    format. Sets INFO level for production, DEBUG level for development.
    
    Parameters
    -----------
    app : Flask
        Flask application instance to configure logging for
    
    Returns
    -----------
    None
    """
    log_level = logging.INFO
    if app.debug:
        log_level = logging.DEBUG
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    env_mode = os.getenv('FLASK_ENV', 'production')
    logger.info(f"Flask app initialized in {env_mode} mode")


def register_error_handlers(app):
    """Register error handlers
    
    Purpose
    ----------
    Register global error handler functions for common HTTP error codes
    (400, 404, 500). All error responses return JSON format for API consistency.
    
    Parameters
    -----------
    app : Flask
        Flask application instance to register handlers with
    
    Returns
    -----------
    None
    """
    
    @app.errorhandler(400)
    def bad_request(error):
        return {'error': 'Bad request'}, 400
    
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {error}")
        return {'error': 'Internal server error'}, 500


# Create app instance for direct execution
app = create_app()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
