"""Unit tests for database models and ORM functionality.

This module tests:
- Model instantiation and basic CRUD operations
- Field validation and constraints
- Automatic timestamp generation
- Unique constraints and foreign key relationships
- Default values and enum types

Test Classes:
    TestMatchHistoryModel: Tests MatchHistory model
    TestTeamStatsModel: Tests TeamStats model
    TestPredictionsLogModel: Tests PredictionsLog model
    TestModelVersionModel: Tests ModelVersion model
"""

import pytest
from datetime import datetime, date
from backend.app import create_app
from backend.config import TestingConfig
from backend.models import db, MatchHistory, TeamStats, PredictionsLog, ModelVersion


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
def db_session(app):
    """Provide database session"""
    with app.app_context():
        yield db.session


class TestMatchHistoryModel:
    """Test MatchHistory model"""
    
    def test_create_match_history(self, db_session):
        """Test create match history
        
        Purpose
        ----------
        Verify that a MatchHistory record can be created with all fields
        and persisted to the database with generated UUID.
        
        Parameters
        -----------
        self : TestMatchHistoryModel
            Test class instance
        db_session : SQLAlchemy session
            Database session fixture
        
        Returns
        -----------
        None
        """
        match = MatchHistory(
            home_team='France',
            away_team='Germany',
            match_date=date(2026, 12, 15),
            venue='Paris',
            home_goals=2,
            away_goals=1,
            result='home_win',
            tournament='World Cup 2026',
            stage='Final'
        )
        db_session.add(match)
        db_session.commit()
        
        assert match.id is not None
        assert match.home_team == 'France'
        assert match.result == 'home_win'
    
    def test_match_timestamps(self, db_session):
        """Test that timestamps are automatically set"""
        match = MatchHistory(
            home_team='Brazil',
            away_team='Argentina',
            match_date=date(2026, 6, 1)
        )
        db_session.add(match)
        db_session.commit()
        
        assert match.created_at is not None
        assert match.updated_at is not None
        assert isinstance(match.created_at, datetime)
    
    def test_match_without_required_fields(self, db_session):
        """Test that required fields are enforced"""
        match = MatchHistory()
        db_session.add(match)
        
        with pytest.raises(Exception):
            db_session.commit()


class TestTeamStatsModel:
    """Test TeamStats model"""
    
    def test_create_team_stats(self, db_session):
        """Test creating team stats"""
        team = TeamStats(
            team_name='France',
            fifa_ranking=4,
            recent_wins=5,
            recent_losses=1,
            recent_draws=2,
            goals_for=15,
            goals_against=5
        )
        db_session.add(team)
        db_session.commit()
        
        assert team.id is not None
        assert team.team_name == 'France'
        assert team.fifa_ranking == 4
    
    def test_team_uniqueness(self, db_session):
        """Test that team names are unique"""
        team1 = TeamStats(team_name='France')
        team2 = TeamStats(team_name='France')
        
        db_session.add(team1)
        db_session.commit()
        
        db_session.add(team2)
        with pytest.raises(Exception):
            db_session.commit()
    
    def test_team_defaults(self, db_session):
        """Test default values for team stats"""
        team = TeamStats(team_name='Germany')
        db_session.add(team)
        db_session.commit()
        
        assert team.recent_wins == 0
        assert team.goals_for == 0
        assert team.fifa_ranking is None


class TestPredictionsLogModel:
    """Test PredictionsLog model"""
    
    def test_create_prediction_log(self, db_session):
        """Test creating a prediction log entry"""
        prediction = PredictionsLog(
            home_team='France',
            away_team='Germany',
            predicted_odds_home=0.45,
            predicted_odds_away=0.25,
            predicted_odds_draw=0.30,
            predicted_goals_home=1.8,
            predicted_goals_away=1.2,
            model_version='v1.0',
            confidence=0.78
        )
        db_session.add(prediction)
        db_session.commit()
        
        assert prediction.id is not None
        assert prediction.model_version == 'v1.0'
        assert float(prediction.predicted_odds_home) == pytest.approx(0.45, rel=0.01)
    
    def test_prediction_log_created_at(self, db_session):
        """Test that created_at is set automatically"""
        prediction = PredictionsLog(
            home_team='Brazil',
            away_team='Argentina',
            predicted_odds_home=0.5,
            predicted_odds_away=0.3,
            predicted_odds_draw=0.2,
            model_version='v1.0'
        )
        db_session.add(prediction)
        db_session.commit()
        
        assert prediction.created_at is not None
        assert isinstance(prediction.created_at, datetime)
    
    def test_prediction_with_optional_fields(self, db_session):
        """Test prediction with optional fields"""
        prediction = PredictionsLog(
            home_team='France',
            away_team='Germany',
            predicted_odds_home=0.45,
            predicted_odds_away=0.25,
            predicted_odds_draw=0.30,
            model_version='v1.0',
            actual_result='home_win',
            prediction_accuracy=True
        )
        db_session.add(prediction)
        db_session.commit()
        
        assert prediction.actual_result == 'home_win'
        assert prediction.prediction_accuracy is True


class TestModelVersionModel:
    """Test ModelVersion model"""
    
    def test_create_model_version(self, db_session):
        """Test creating a model version"""
        model = ModelVersion(
            version_name='v1.0',
            training_date=date(2026, 4, 1),
            accuracy=0.78,
            sample_size=850,
            file_path='/models/v1.0.h5',
            is_active=True
        )
        db_session.add(model)
        db_session.commit()
        
        assert model.id is not None
        assert model.version_name == 'v1.0'
        assert model.is_active is True
    
    def test_model_version_uniqueness(self, db_session):
        """Test that version names are unique"""
        model1 = ModelVersion(
            version_name='v1.0',
            training_date=date(2026, 4, 1),
            file_path='/models/v1.0.h5'
        )
        model2 = ModelVersion(
            version_name='v1.0',
            training_date=date(2026, 4, 2),
            file_path='/models/v1.0_copy.h5'
        )
        
        db_session.add(model1)
        db_session.commit()
        
        db_session.add(model2)
        with pytest.raises(Exception):
            db_session.commit()
    
    def test_model_version_defaults(self, db_session):
        """Test default values for model version"""
        model = ModelVersion(
            version_name='v1.1',
            training_date=date(2026, 4, 1),
            file_path='/models/v1.1.h5'
        )
        db_session.add(model)
        db_session.commit()
        
        assert model.is_active is False
        assert model.created_at is not None
