"""API routes and web routes for FIFA World Cup Predictor.

This module defines all Flask blueprints and routes:
- Web routes (web_bp): Serve HTML frontend and health checks
- API routes (api_bp): RESTful API endpoints for predictions

Routes:
    / - Serve main HTML page
    /api/health - Health check endpoint
    /api/teams - Get list of available teams
    /api/predict - Make single match prediction
    /api/tournament-predict - Predict multiple matches
    /api/admin/retrain - Trigger model retraining (admin only)
"""

from flask import Blueprint, jsonify, request, render_template
from datetime import datetime
import uuid
import logging

from .models import db, MatchHistory, TeamStats, PredictionsLog, ModelVersion

logger = logging.getLogger(__name__)

# Create blueprints
api_bp = Blueprint('api', __name__, url_prefix='/api')
web_bp = Blueprint('web', __name__)


# ==================== WEB ROUTES ====================

@web_bp.route('/')
def index():
    """Index
    
    Purpose
    ----------
    Serve the main HTML page for the prediction interface.
    
    Parameters
    -----------
    None
    
    Returns
    -----------
    HTML
        Rendered HTML template with form and results interface
    """
    return render_template('index.html')


@web_bp.route('/health')
def health():
    """Health
    
    Purpose
    ----------
    Health check endpoint to verify application is running and responding.
    
    Parameters
    -----------
    None
    
    Returns
    -----------
    dict
        JSON with status 'healthy' and current timestamp
    """
    return jsonify({'status': 'healthy', 'timestamp': datetime.utcnow().isoformat()}), 200


# ==================== API ROUTES ====================

@api_bp.route('/teams', methods=['GET'])
def get_teams():
    """Get teams
    
    Purpose
    ----------
    Retrieve list of all available teams that can be used in predictions.
    Used to populate team dropdown selectors in the frontend.
    
    Parameters
    -----------
    None
    
    Returns
    -----------
    dict
        JSON with sorted list of teams, count, and timestamp
    int
        HTTP status code (200 on success, 500 on error)
    """
    try:
        teams = db.session.query(TeamStats.team_name).all()
        team_list = [team[0] for team in teams]
        return jsonify({
            'teams': sorted(team_list),
            'count': len(team_list),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error fetching teams: {str(e)}")
        return jsonify({'error': 'Failed to fetch teams'}), 500


@api_bp.route('/predict', methods=['POST'])
def predict():
    """Predict
    
    Purpose
    ----------
    Generate match prediction for a single football match using the neural
    network model. Returns odds, goal predictions, confidence, and historical
    statistics.
    
    Parameters
    -----------
    JSON body:
        home_team (str): Name of home team (required)
        away_team (str): Name of away team (required)
        date (str): Match date in YYYY-MM-DD format (required)
        venue (str): Venue location (optional)
        tournament_stage (str): Stage of tournament (optional)
    
    Returns
    -----------
    dict
        JSON with prediction_id, odds, predicted_goals, confidence,
        model_version, historical_stats, and timestamp
    int
        HTTP status code (200 on success, 400 on validation error, 500 on error)
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['home_team', 'away_team', 'date']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields: home_team, away_team, date'}), 400
        
        home_team = data.get('home_team').strip()
        away_team = data.get('away_team').strip()
        match_date = data.get('date')
        venue = data.get('venue', '')
        tournament_stage = data.get('tournament_stage', '')
        
        # TODO: Implement actual ML prediction logic
        prediction_id = str(uuid.uuid4())
        
        # Log the prediction (without actual results yet)
        prediction_log = PredictionsLog(
            home_team=home_team,
            away_team=away_team,
            predicted_odds_home=0.45,  # Placeholder
            predicted_odds_away=0.25,  # Placeholder
            predicted_odds_draw=0.30,  # Placeholder
            predicted_goals_home=1.8,  # Placeholder
            predicted_goals_away=1.2,  # Placeholder
            model_version='v1.0',
            confidence=0.78  # Placeholder
        )
        db.session.add(prediction_log)
        db.session.commit()
        
        response = {
            'prediction_id': prediction_id,
            'home_team': home_team,
            'away_team': away_team,
            'odds': {
                'home_win': 0.45,
                'draw': 0.30,
                'away_win': 0.25
            },
            'predicted_goals': {
                'home': 1.8,
                'away': 1.2
            },
            'confidence': 0.78,
            'model_version': 'v1.0',
            'historical_stats': {
                'head_to_head_wins': {'home': 0, 'away': 0, 'draw': 0},
                'recent_form_home': {'wins': 0, 'draws': 0, 'losses': 0},
                'recent_form_away': {'wins': 0, 'draws': 0, 'losses': 0}
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(response), 200
    
    except ValueError as e:
        logger.error(f"Validation error in predict: {str(e)}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error in predict: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@api_bp.route('/tournament-predict', methods=['POST'])
def tournament_predict():
    """Tournament predict
    
    Purpose
    ----------
    Generate predictions for multiple matches in a tournament bracket
    or stage. Batch processes multiple matchups and returns predictions
    for all matches.
    
    Parameters
    -----------
    JSON body:
        tournament_name (str): Name of tournament (optional)
        stage (str): Tournament stage (optional)
        matchups (list): List of match objects with home_team and away_team (required)
    
    Returns
    -----------
    dict
        JSON with tournament, stage, list of prediction objects, and timestamp
    int
        HTTP status code (200 on success, 400 on validation error, 500 on error)
    """
    try:
        data = request.get_json()
        
        if 'matchups' not in data or not isinstance(data['matchups'], list):
            return jsonify({'error': 'Missing or invalid matchups field'}), 400
        
        matchups = data['matchups']
        predictions = []
        
        # TODO: Implement batch prediction logic
        for matchup in matchups:
            if 'home_team' not in matchup or 'away_team' not in matchup:
                return jsonify({'error': 'Each matchup must have home_team and away_team'}), 400
            
            # Placeholder prediction
            predictions.append({
                'home_team': matchup['home_team'],
                'away_team': matchup['away_team'],
                'odds': {
                    'home_win': 0.45,
                    'draw': 0.30,
                    'away_win': 0.25
                },
                'predicted_goals': {
                    'home': 1.8,
                    'away': 1.2
                },
                'confidence': 0.78
            })
        
        return jsonify({
            'tournament': data.get('tournament_name', 'Unknown'),
            'stage': data.get('stage', 'Unknown'),
            'predictions': predictions,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error in tournament_predict: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500


@api_bp.route('/admin/retrain', methods=['POST'])
def retrain_model():
    """Retrain model
    
    Purpose
    ----------
    Trigger asynchronous retraining of the neural network model with
    new match data. Requires admin authentication key. Returns 202 Accepted
    immediately while training happens in background.
    
    Parameters
    -----------
    JSON body:
        admin_key (str): Admin authentication key (required)
        training_data_source (str): Data source type, e.g. 'csv' (required)
        csv_path (str): Path to training CSV file (optional)
    
    Returns
    -----------
    dict
        JSON with status, model_version, accuracy, sample_size, and timestamp
    int
        HTTP status code (202 for accepted async job, 500 on error)
    """
    try:
        data = request.get_json()
        admin_key = data.get('admin_key')
        
        # TODO: Implement admin key verification
        # For now, accept all requests
        
        # TODO: Implement actual retraining logic
        return jsonify({
            'status': 'retraining_started',
            'model_version': 'v1.1',
            'message': 'Model retraining initiated. This is a placeholder response.',
            'timestamp': datetime.utcnow().isoformat()
        }), 202
    
    except Exception as e:
        logger.error(f"Error in retrain_model: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500
