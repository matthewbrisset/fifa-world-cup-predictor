"""Unit tests for Flask application initialization and routing.

This module tests:
- Application factory and creation
- Configuration loading and application of environment-specific configs
- Database table creation and schema validation
- HTTP route registration and basic functionality
- Global error handlers

Test Classes:
    TestAppInitialization: Tests app creation and config management
    TestAppRoutes: Tests web routes and API route existence
    TestDatabaseCreation: Tests database schema initialization
    TestErrorHandlers: Tests error handler responses
"""

import pytest
import os
from backend.app import create_app
from backend.config import TestingConfig, DevelopmentConfig, ProductionConfig
from backend.models import db


@pytest.fixture
def app():
    """Create and configure a test app"""
    app = create_app(TestingConfig)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()


class TestAppInitialization:
    """Test app creation and configuration"""
    
    def test_app_creation(self):
        """Test app creation
        
        Purpose
        ----------
        Verify that the Flask app factory successfully creates an app instance.
        
        Parameters
        -----------
        self : TestAppInitialization
            Test class instance
        
        Returns
        -----------
        None
        """
        app = create_app(TestingConfig)
        assert app is not None
        assert app.testing is True
    
    def test_app_config_testing(self):
        """Test app config testing
        
        Purpose
        ----------
        Verify that TestingConfig is correctly applied to the app instance
        including in-memory SQLite database configuration.
        
        Parameters
        -----------
        self : TestAppInitialization
            Test class instance
        
        Returns
        -----------
        None
        """
        app = create_app(TestingConfig)
        assert app.config['TESTING'] is True
        assert 'sqlite' in app.config['SQLALCHEMY_DATABASE_URI']
    
    def test_app_config_development(self):
        """Test that development config has proper settings"""
        app = create_app(DevelopmentConfig)
        assert app.config['DEBUG'] is True
        assert app.config['TESTING'] is False
    
    def test_app_config_production(self):
        """Test that production config has proper settings"""
        app = create_app(ProductionConfig)
        assert app.config['DEBUG'] is False
        assert app.config['TESTING'] is False


class TestAppRoutes:
    """Test app routes"""
    
    def test_index_route_exists(self, client):
        """Test that index route exists"""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_health_route(self, client):
        """Test health check endpoint"""
        response = client.get('/api/health')
        assert response.status_code == 200
        
        data = response.get_json()
        assert data is not None
        assert 'status' in data
        assert data['status'] == 'healthy'
        assert 'timestamp' in data


class TestDatabaseCreation:
    """Test database table creation"""
    
    def test_database_tables_created(self, app):
        """Test that database tables are created"""
        with app.app_context():
            inspector = db.inspect(db.engine)
            tables = inspector.get_table_names()
            
            # Check all tables were created
            assert 'matches_history' in tables
            assert 'team_stats' in tables
            assert 'predictions_log' in tables
            assert 'model_versions' in tables
    
    def test_table_columns(self, app):
        """Test that tables have expected columns"""
        with app.app_context():
            inspector = db.inspect(db.engine)
            
            # Check matches_history columns
            matches_cols = [col['name'] for col in inspector.get_columns('matches_history')]
            assert 'home_team' in matches_cols
            assert 'away_team' in matches_cols
            assert 'match_date' in matches_cols
            
            # Check team_stats columns
            team_cols = [col['name'] for col in inspector.get_columns('team_stats')]
            assert 'team_name' in team_cols
            assert 'fifa_ranking' in team_cols


class TestErrorHandlers:
    """Test error handlers"""
    
    def test_404_error(self, client):
        """Test 404 error handler"""
        response = client.get('/nonexistent-route')
        assert response.status_code == 404
    
    def test_error_response_format(self, client):
        """Test that error responses have correct format"""
        response = client.get('/nonexistent-route')
        data = response.get_json()
        assert 'error' in data
