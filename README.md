# FIFA World Cup Predictor

A web-based prediction service that uses neural networks to forecast FIFA World Cup match outcomes.

## Phase 1 - Setup & Infrastructure (COMPLETE)

This phase includes:
- Flask backend structure with configuration management
- PostgreSQL database models and schema
- Docker containerization setup
- Basic API endpoints (predict, teams, tournament-predict, admin/retrain)
- Frontend HTML/CSS/JavaScript interface
- Comprehensive test suite

## Project Structure

```
fifa-world-cup-predictor/
├── backend/                    # Flask backend
│   ├── __init__.py
│   ├── app.py                 # Flask app factory
│   ├── config.py              # Configuration management
│   ├── models.py              # Database models
│   ├── routes.py              # API endpoints
│   ├── utils.py               # Utility functions
│   └── db_init.sql            # Database initialization
├── frontend/                   # Frontend files
│   ├── index.html             # Main HTML page
│   ├── styles.css             # Styling
│   └── script.js              # JavaScript logic
├── tests/                      # Test suite
│   ├── test_app.py            # App initialization tests
│   ├── test_models.py         # Database model tests
│   ├── test_api.py            # API endpoint tests
│   ├── conftest.py            # Pytest configuration
│   └── __init__.py
├── data/                       # CSV data files
├── models/                     # ML models (trained files)
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── requirements.txt            # Python dependencies
├── pytest.ini                  # Pytest configuration
├── .env.example                # Example environment variables
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## Prerequisites

- Python 3.9+
- Docker and Docker Compose
- PostgreSQL 13+ (if running without Docker)
- Git

## Setup Instructions

### Docker Setup

```bash
# Navigate to project directory
cd fifa-world-cup-predictor

# Build and start containers
docker-compose up --build

# The application will be available at http://localhost:5000
```

## API Endpoints

### Get Teams
```
GET /api/teams
```
Returns list of all available teams.

### Make Prediction
```
POST /api/predict
```
Request body:
```json
{
  "home_team": "France",
  "away_team": "Germany",
  "date": "2026-12-15",
  "venue": "Paris",
  "tournament_stage": "Final"
}
```

### Tournament Predictions
```
POST /api/tournament-predict
```
Request body:
```json
{
  "tournament_name": "World Cup 2026",
  "stage": "Quarterfinals",
  "matchups": [
    {"home_team": "France", "away_team": "Spain"}
  ]
}
```

### Health Check
```
GET /api/health
```

### Admin: Retrain Model
```
POST /api/admin/retrain
```
Request body:
```json
{
  "admin_key": "secret-key",
  "training_data_source": "csv",
  "csv_path": "/data/new_matches.csv"
}
```

## Database Schema

### matches_history
- `id` (UUID PRIMARY KEY)
- `home_team` (VARCHAR)
- `away_team` (VARCHAR)
- `match_date` (DATE)
- `result` (ENUM: home_win, away_win, draw)
- `home_goals`, `away_goals` (INTEGER)
- `venue`, `tournament`, `stage` (VARCHAR)

### team_stats
- `id` (UUID PRIMARY KEY)
- `team_name` (VARCHAR UNIQUE)
- `fifa_ranking` (INTEGER)
- `recent_wins`, `recent_losses`, `recent_draws` (INTEGER)
- `goals_for`, `goals_against` (INTEGER)

### predictions_log
- `id` (UUID PRIMARY KEY)
- `home_team`, `away_team` (VARCHAR)
- `predicted_odds_home`, `predicted_odds_away`, `predicted_odds_draw` (NUMERIC)
- `predicted_goals_home`, `predicted_goals_away` (NUMERIC)
- `model_version` (VARCHAR)
- `confidence`, `prediction_accuracy` (NUMERIC/BOOLEAN)

### model_versions
- `id` (UUID PRIMARY KEY)
- `version_name` (VARCHAR UNIQUE)
- `training_date` (DATE)
- `accuracy` (NUMERIC)
- `sample_size` (INTEGER)
- `file_path` (VARCHAR)
- `is_active` (BOOLEAN)

## Testing Coverage

Phase 1 includes comprehensive test coverage for:

- **App Initialization** - Flask app creation and configuration
- **Database Models** - All CRUD operations and constraints
- **API Endpoints** - Request/response validation
- **Error Handling** - Proper HTTP status codes and error messages
- **Content Negotiation** - JSON serialization

Current test count: 30+ tests

## Next Steps (Phase 2+)

- [ ] Implement actual neural network model training
- [ ] Feature engineering from CSV data
- [ ] ML model loading and inference
- [ ] Model accuracy evaluation
- [ ] Asynchronous retraining pipeline
- [ ] Tournament bracket simulations
- [ ] Dashboard with visualizations

## Development

### Adding a New Test

1. Create test function in appropriate test file
2. Use fixtures from conftest.py
3. Run `pytest` to verify

### Adding a New API Endpoint

1. Add route to `backend/routes.py`
2. Register blueprint in `backend/app.py`
3. Create corresponding test in `tests/test_api.py`
4. Update documentation

### Database Changes

1. Update models in `backend/models.py`
2. Update SQL schema in `backend/db_init.sql`
3. Run `db.create_all()` in Flask context

## Troubleshooting

### Port Already in Use
```bash
# On Linux/Mac
lsof -i :5000
kill -9 <PID>

# On Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Database Connection Error
```bash
# Check PostgreSQL is running
# Reset database:
dropdb fifa_predictor
createdb fifa_predictor
psql fifa_predictor < backend/db_init.sql
```

### Import Errors
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```