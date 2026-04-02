"""Configuration module for FIFA World Cup Predictor.

This module provides configuration classes for different environments (development,
testing, and production). It handles database URI configuration, session settings,
and environment-specific flags.

Classes:
    Config: Base configuration class
    DevelopmentConfig: Development environment settings
    TestingConfig: Testing environment settings (SQLite in-memory)
    ProductionConfig: Production environment settings
"""

import os
from datetime import timedelta


class Config:
    """Base configuration"""
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    
    # Session config
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    REMEMBER_COOKIE_SECURE = True
    REMEMBER_COOKIE_HTTPONLY = True
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://pguser:pgpass@localhost:5432/fifa_predictor'
    )


class DevelopmentConfig(Config):
    """Development configuration with debug enabled.
    
    Provides settings for local development including verbose SQL logging
    and debug error pages.
    """
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = True
    REMEMBER_COOKIE_SECURE = False


class TestingConfig(Config):
    """Testing configuration with in-memory SQLite database.
    
    Uses SQLite in-memory database for fast test execution without
    requiring a real PostgreSQL instance.
    """
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration with debug disabled.
    
    Optimized for production deployment with security features enabled.
    """
    DEBUG = False
    TESTING = False


def get_config():
    """Get configuration
    
    Purpose
    ----------
    Retrieve the appropriate configuration class based on the FLASK_ENV
    environment variable.
    
    Parameters
    -----------
    None
    
    Returns
    -----------
    class
        Configuration class (DevelopmentConfig, TestingConfig, or ProductionConfig)
    """
    env = os.getenv('FLASK_ENV', 'development')
    if env == 'testing':
        return TestingConfig
    elif env == 'production':
        return ProductionConfig
    return DevelopmentConfig
