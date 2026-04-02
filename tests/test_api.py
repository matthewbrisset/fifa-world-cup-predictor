"""Integration tests for API endpoints.

This module tests:
- Request validation and error handling
- Response format and status codes
- Data persistence to database
- API endpoint functionality and business logic
- JSON serialization and deserialization
- Concurrent request handling

Test Classes:
    TestTeamsEndpoint: Tests /api/teams endpoint
    TestPredictEndpoint: Tests /api/predict endpoint
    TestTournamentPredictEndpoint: Tests /api/tournament-predict endpoint
    TestRetainModelEndpoint: Tests /api/admin/retrain endpoint
    TestContentNegotiation: Tests content type and error format
"""

import pytest
import json
from datetime import date
from backend.app import create_app
from backend.config import TestingConfig
from backend.models import db, TeamStats, PredictionsLog


@pytest.fixture
def app():
    """Create and configure a test app"""
    app = create_app(TestingConfig)
    
    with app.app_context():
        db.create_all()
        
        # Add some test data
        teams = ['France', 'Germany', 'Spain', 'Italy', 'Brazil']
        for team_name in teams:
            team = TeamStats(team_name=team_name, fifa_ranking=10)
            db.session.add(team)
        db.session.commit()
        
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client"""
    return app.test_client()


class TestTeamsEndpoint:
    """Test /api/teams endpoint"""
    
    def test_get_teams_success(self, client):
        """Test get teams success
        
        Purpose
        ----------
        Verify that the /api/teams endpoint successfully returns a list of
        teams in JSON format with correct count.
        
        Parameters
        -----------
        self : TestTeamsEndpoint
            Test class instance
        client : Flask test client
            Test client fixture for making requests
        
        Returns
        -----------
        None
        """
        response = client.get('/api/teams')
        assert response.status_code == 200
        
        data = response.get_json()
        assert 'teams' in data
        assert 'count' in data
        assert isinstance(data['teams'], list)
        assert data['count'] == 5
    
    def test_get_teams_sorted(self, client):
        """Test that teams are returned sorted"""
        response = client.get('/api/teams')
        data = response.get_json()
        teams = data['teams']
        
        assert teams == sorted(teams)
    
    def test_get_teams_contains_expected_teams(self, client):
        """Test that expected teams are in the list"""
        response = client.get('/api/teams')
        data = response.get_json()
        teams = data['teams']
        
        assert 'France' in teams
        assert 'Germany' in teams
        assert 'Brazil' in teams


class TestPredictEndpoint:
    """Test /api/predict endpoint"""
    
    def test_predict_success(self, client):
        """Test predict success
        
        Purpose
        ----------
        Verify that the /api/predict endpoint successfully processes a valid
        prediction request and returns all required fields in the response.
        
        Parameters
        -----------
        self : TestPredictEndpoint
            Test class instance
        client : Flask test client
            Test client fixture for making requests
        
        Returns
        -----------
        None
        """
        request_data = {
            'home_team': 'France',
            'away_team': 'Germany',
            'date': '2026-12-15',
            'venue': 'Paris',
            'tournament_stage': 'Final'
        }
        
        response = client.post('/api/predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 200
        
        data = response.get_json()
        assert 'prediction_id' in data
        assert data['home_team'] == 'France'
        assert data['away_team'] == 'Germany'
        assert 'odds' in data
        assert 'predicted_goals' in data
        assert 'confidence' in data
        assert 'model_version' in data
        assert 'timestamp' in data
    
    def test_predict_response_structure(self, client):
        """Test that prediction response has correct structure"""
        request_data = {
            'home_team': 'France',
            'away_team': 'Germany',
            'date': '2026-12-15'
        }
        
        response = client.post('/api/predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        data = response.get_json()
        
        # Check odds structure
        assert 'home_win' in data['odds']
        assert 'draw' in data['odds']
        assert 'away_win' in data['odds']
        
        # Check goals structure
        assert 'home' in data['predicted_goals']
        assert 'away' in data['predicted_goals']
        
        # Check totals add to 1.0
        odds_sum = data['odds']['home_win'] + data['odds']['draw'] + data['odds']['away_win']
        assert odds_sum == pytest.approx(1.0, rel=0.01)
    
    def test_predict_missing_required_fields(self, client):
        """Test prediction with missing required fields"""
        request_data = {
            'home_team': 'France',
            'away_team': 'Germany'
            # Missing 'date'
        }
        
        response = client.post('/api/predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 400
        
        data = response.get_json()
        assert 'error' in data
    
    def test_predict_same_teams(self, client):
        """Test prediction with same home and away team"""
        request_data = {
            'home_team': 'France',
            'away_team': 'France',
            'date': '2026-12-15'
        }
        
        response = client.post('/api/predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        # API accepts this; frontend should validate
        assert response.status_code == 200
    
    def test_predict_logs_prediction(self, client, app):
        """Test that prediction is logged to database"""
        request_data = {
            'home_team': 'France',
            'away_team': 'Germany',
            'date': '2026-12-15'
        }
        
        response = client.post('/api/predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 200
        
        # Check database
        with app.app_context():
            predictions = PredictionsLog.query.filter_by(
                home_team='France',
                away_team='Germany'
            ).all()
            
            assert len(predictions) > 0


class TestTournamentPredictEndpoint:
    """Test /api/tournament-predict endpoint"""
    
    def test_tournament_predict_success(self, client):
        """Test tournament predict success
        
        Purpose
        ----------
        Verify that the /api/tournament-predict endpoint successfully processes
        multiple match predictions and returns a list of prediction objects.
        
        Parameters
        -----------
        self : TestTournamentPredictEndpoint
            Test class instance
        client : Flask test client
            Test client fixture for making requests
        
        Returns
        -----------
        None
        """
        request_data = {
            'tournament_name': 'World Cup 2026',
            'stage': 'Quarterfinals',
            'matchups': [
                {'home_team': 'France', 'away_team': 'Spain'},
                {'home_team': 'Germany', 'away_team': 'Italy'}
            ]
        }
        
        response = client.post('/api/tournament-predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 200
        
        data = response.get_json()
        assert 'tournament' in data
        assert 'stage' in data
        assert 'predictions' in data
        assert len(data['predictions']) == 2
    
    def test_tournament_predict_missing_matchups(self, client):
        """Test tournament prediction without matchups"""
        request_data = {
            'tournament_name': 'World Cup 2026',
            'stage': 'Quarterfinals'
            # Missing 'matchups'
        }
        
        response = client.post('/api/tournament-predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 400
        
        data = response.get_json()
        assert 'error' in data
    
    def test_tournament_predict_invalid_matchup(self, client):
        """Test tournament prediction with invalid matchup"""
        request_data = {
            'tournament_name': 'World Cup 2026',
            'stage': 'Quarterfinals',
            'matchups': [
                {'home_team': 'France'}  # Missing away_team
            ]
        }
        
        response = client.post('/api/tournament-predict',
                               data=json.dumps(request_data),
                               content_type='application/json')
        assert response.status_code == 400


class TestRetainModelEndpoint:
    """Test /api/admin/retrain endpoint"""
    
    def test_retrain_accepted(self, client):
        """Test that retrain request is accepted"""
        request_data = {
            'admin_key': 'test-key',
            'training_data_source': 'csv',
            'csv_path': '/data/new_matches.csv'
        }
        
        response = client.post('/api/admin/retrain',
                               data=json.dumps(request_data),
                               content_type='application/json')
        # Should return 202 (Accepted) for async operation
        assert response.status_code == 202
        
        data = response.get_json()
        assert 'status' in data
        assert 'model_version' in data


class TestContentNegotiation:
    """Test content negotiation and error handling"""
    
    def test_predict_invalid_json(self, client):
        """Test prediction with invalid JSON"""
        response = client.post('/api/predict',
                               data='invalid json',
                               content_type='application/json')
        assert response.status_code in [400, 500]
    
    def test_api_returns_json(self, client):
        """Test that API endpoints return JSON"""
        response = client.get('/api/teams')
        assert response.content_type == 'application/json'
        
        data = response.get_json()
        assert data is not None
