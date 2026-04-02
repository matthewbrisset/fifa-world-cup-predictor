# **FIFA World Cup Predictor - Project Specification**

## **1. Project Overview & Goals**

**Objective**: Build a web-based prediction service that uses neural networks to forecast FIFA World Cup match outcomes. Users interact with the server through a web interface to get match predictions without needing to understand or access the ML model.

**Scope - Version 1.0**
- Single-match predictions (Home Team vs Away Team)
- Simple form-based HTML interface
- Basic prediction outputs (odds, goals, confidence)
- Stateless operation (no user accounts or history)
- Support for 10+ concurrent users

**Scope - Version 2.0 (Future)**
- Tournament bracket simulations
- Full dashboard with visualizations and charts
- Prediction history and analytics
- Advanced match statistics and comparisons

---

## **2. Technology Stack**

| Component | Technology |
|-----------|-----|
| **Backend Framework** | Flask (Python 3.8+) |
| **ML/Neural Network** | TensorFlow/PyTorch (to be determined based on existing data exploration) |
| **Database** | PostgreSQL |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Containerization** | Docker + Docker Compose |
| **Hosting Environment** | Single PC (Linux or Windows with Docker) |

---

## **3. System Architecture**

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Container                      │
│                                                          │
│  ┌─────────────────────────────────────────────────────┐ │
│  │              Flask Web Server                        │ │
│  │  - Route: POST /api/predict (match prediction)     │ │
│  │  - Route: POST /api/tournament-predict             │ │
│  │  - Route: POST /api/retrain (model retraining)    │ │
│  │  - Route: GET / (serve HTML frontend)             │ │
│  └──────────────────────┬───────────────────────────────┘ │
│                         │                                   │
│  ┌──────────────────────▼──────────────────────────────┐   │
│  │    Neural Network Model                            │   │
│  │  - Trained on historical match data                │   │
│  │  - Inputs: team stats, rankings, historical W/L/D │   │
│  │  - Outputs: probabilities + goal predictions       │   │
│  └──────────────────────┬──────────────────────────────┘   │
│                         │                                    │
│  ┌──────────────────────▼──────────────────────────────┐   │
│  │    PostgreSQL Database                             │   │
│  │  - Match history                                   │   │
│  │  - Training data cache                             │   │
│  │  - Prediction logs (optional)                      │   │
│  └────────────────────────────────────────────────────┘   │
│                                                          │
└─────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────┐
│      Web Browser (User Interface)        │
│  - HTML form input (teams, date, etc.)   │
│  - Display predictions and odds          │
├──────────────────────────────────────────┤
│   Communicates via HTTP/REST API         │
└──────────────────────────────────────────┘
```

---

## **4. API Specification**

### **4.1 Match Prediction Endpoint**

**POST /api/predict**

**Request Body**:
```json
{
  "home_team": "France",
  "away_team": "Germany",
  "date": "2026-12-15",
  "venue": "France",
  "tournament_stage": "Group Stage | Round of 16 | Quarterfinal | Semifinal | Final"
}
```

**Response Body**:
```json
{
  "prediction_id": "uuid-string",
  "home_team": "France",
  "away_team": "Germany",
  "odds": {
    "home_win": 0.45,
    "draw": 0.30,
    "away_win": 0.25
  },
  "predicted_goals": {
    "home": 1.8,
    "away": 1.2
  },
  "confidence": 0.78,
  "model_version": "v1.0",
  "historical_stats": {
    "head_to_head_wins": { "home": 12, "away": 8, "draw": 5 },
    "recent_form_home": { "wins": 3, "draws": 1, "losses": 0 },
    "recent_form_away": { "wins": 2, "draws": 0, "losses": 2 }
  },
  "timestamp": "2026-04-02T14:30:00Z"
}
```

**Status Codes**: 
- `200 OK` — Prediction successful
- `400 Bad Request` — Invalid team names or date
- `500 Internal Server Error` — Model or database error

---

### **4.2 Tournament Bracket Prediction Endpoint** (V2)

**POST /api/tournament-predict**

**Request Body**:
```json
{
  "tournament_name": "World Cup 2026",
  "stage": "Quarterfinals",
  "matchups": [
    { "home_team": "France", "away_team": "Spain" },
    { "home_team": "Germany", "away_team": "Netherlands" }
  ]
}
```

**Response**: Array of prediction objects (same structure as /api/predict)

---

### **4.3 Model Retraining Endpoint** (Admin)

**POST /api/admin/retrain**

**Request Body**:
```json
{
  "admin_key": "secret-key",
  "training_data_source": "csv",
  "csv_path": "/data/new_matches.csv"
}
```

**Response**:
```json
{
  "status": "retraining_started|retraining_complete",
  "model_version": "v1.1",
  "accuracy": 0.76,
  "training_samples": 850,
  "timestamp": "2026-04-02T14:45:00Z"
}
```

---

### **4.4 Frontend Routes**

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET | Serve main HTML page |
| `/api/teams` | GET | List all available teams (cached) |
| `/api/health` | GET | Health check for monitoring |

---

## **5. Database Schema**

### **PostgreSQL Tables**

**matches_history**
```
- id (PRIMARY KEY, UUID)
- home_team (VARCHAR)
- away_team (VARCHAR)
- match_date (DATE)
- venue (VARCHAR)
- home_goals (INT)
- away_goals (INT)
- result (ENUM: home_win, away_win, draw)
- tournament (VARCHAR)
- stage (VARCHAR)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)
```

**team_stats** (Updated periodically)
```
- id (PRIMARY KEY, UUID)
- team_name (VARCHAR, UNIQUE)
- fifa_ranking (INT)
- recent_wins (INT)
- recent_losses (INT)
- recent_draws (INT)
- goals_for (INT)
- goals_against (INT)
- updated_at (TIMESTAMP)
```

**predictions_log** (Optional, for analytics)
```
- id (PRIMARY KEY, UUID)
- home_team (VARCHAR)
- away_team (VARCHAR)
- predicted_odds_home (DECIMAL)
- predicted_odds_away (DECIMAL)
- predicted_odds_draw (DECIMAL)
- actual_result (ENUM)
- model_version (VARCHAR)
- prediction_accuracy (BOOLEAN)
- created_at (TIMESTAMP)
```

**model_versions**
```
- id (PRIMARY KEY, UUID)
- version_name (VARCHAR, UNIQUE)
- training_date (DATE)
- accuracy (DECIMAL)
- sample_size (INT)
- file_path (VARCHAR)
- is_active (BOOLEAN)
- created_at (TIMESTAMP)
```

---

## **6. Neural Network Model Specification**

### **6.1 Input Features**

The model will accept engineered features derived from historical data:
- **Team Features**: FIFA ranking, recent form (W/L/D in last 5-10 matches), average goals scored/conceded
- **Historical Features**: Head-to-head record versus opponent
- **Match Context**: Tournament stage, venue (home advantage), date/year
- **Derived Features**: Team strength rating, form momentum, defensive/offensive indices

### **6.2 Model Architecture** (to be finalized after data exploration)

- **Type**: Deep neural network or ensemble (Random Forest + NN)
- **Layers**: TBD based on feature count
- **Output**: 
  - Classification (3 outputs): P(home_win), P(draw), P(away_win) — softmax activation
  - Regression (2 outputs): Predicted home goals, predicted away goals — linear activation
- **Loss**: Categorical cross-entropy (classification) + MSE (regression)

### **6.3 Model Persistence**

- Save trained model as `.h5` or `.pb` (TensorFlow) or `.pth` (PyTorch)
- Store in `/models/` directory in Docker container
- Version all models with dates; track active model in database

### **6.4 Training & Retraining**

- **Initial Training**: Pre-trained before deployment on full historical CSV dataset
- **On-Demand Retraining**: Admin endpoint triggers retraining with new match data
- **Retraining Window**: Async job (doesn't block predictions)
- **Data Pipeline**: CSV → Pandas → Feature engineering → Training → Validation → Model swap

---

## **7. Frontend Specification**

### **V1.0 - Simple Prediction Form**

**Pages**:
- `index.html` — Single-page form interface

**UI Elements**:
- **Team Dropdown Selectors**: Home team, away team (populated from `/api/teams`)
- **Date Input**: Match date picker
- **Venue/Tournament Stage**: Optional inputs
- **Submit Button**: Trigger prediction
- **Results Panel**: Display prediction odds, goals, confidence

**Styling**: 
- Minimal CSS (utility classes or inline styles)
- Mobile-responsive layout
- Color labeling for confidence (green = high, yellow = medium, red = low)

**Interaction Flow**:
1. User selects teams, date, optionally venue/stage
2. Clicks "Get Prediction"
3. Form sends POST to `/api/predict`
4. Results display in real-time with a spinner during fetch
5. Show odds as percentages, predicted goals as decimals, confidence as 0-100%

---

## **8. Docker Configuration**

### **Dockerfile** (Multi-stage)

```dockerfile
# Build stage
FROM python:3.9-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.9-slim
WORKDIR /app

# Copy Python dependencies
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy app code
COPY backend/ /app/backend/
COPY frontend/ /app/frontend/
COPY models/ /app/models/
COPY data/ /app/data/

# Environment
ENV FLASK_APP=backend/app.py
ENV FLASK_ENV=production

EXPOSE 5000
CMD ["python", "-m", "flask", "run", "--host=0.0.0.0"]
```

### **docker-compose.yml**

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      DATABASE_URL: postgresql://pguser:pgpass@db:5432/fifa_predictor
    depends_on:
      - db
    volumes:
      - ./models:/app/models
      - ./data:/app/data

  db:
    image: postgres:13
    environment:
      POSTGRES_USER: pguser
      POSTGRES_PASSWORD: pgpass
      POSTGRES_DB: fifa_predictor
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

---

## **9. Project Directory Structure**

```
fifa-world-cup-predictor/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── Docs/
│   └── Spec.md (this file)
├── backend/
│   ├── app.py (Flask main app)
│   ├── config.py (configuration)
│   ├── models.py (database ORM)
│   ├── routes.py (API endpoints)
│   ├── ml_service.py (model loading/prediction logic)
│   ├── training.py (retraining pipeline)
│   └── utils.py (helpers, feature engineering)
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── script.js
│   └── assets/ (images, icons if any)
├── models/
│   ├── current_model.h5 (or .pb / .pth)
│   └── model_metadata.json (version info)
├── data/
│   ├── fifa_mens_rank.csv
│   ├── international_matches1.csv
│   ├── world_cup_matches1.csv
│   └── world_cups1.csv
└── tests/ (optional, for V2)
    ├── test_api.py
    └── test_ml.py
```

---

## **10. Implementation Roadmap**

### **Phase 1: Setup & Infrastructure (Weeks 1-2)**
- [ ] Initialize Python project; install Flask, TensorFlow/PyTorch, PostgreSQL driver
- [ ] Set up Docker and docker-compose configuration
- [ ] Create PostgreSQL database schema
- [ ] Set up basic Flask app with routes skeleton

### **Phase 2: Data & Model (Weeks 3-5)**
- [ ] Explore and clean historical CSV data
- [ ] Engineer features from match data
- [ ] Train initial neural network model
- [ ] Save and version model
- [ ] Implement model loading and inference logic in Flask

### **Phase 3: Backend APIs (Weeks 5-6)**
- [ ] Implement `/api/predict` endpoint
- [ ] Implement `/api/teams` endpoint
- [ ] Implement `/api/admin/retrain` endpoint with async retraining
- [ ] Add error handling and validation
- [ ] Write unit tests for ML predictions

### **Phase 4: Frontend (Week 7)**
- [ ] Create HTML form with team selectors
- [ ] Write JavaScript to fetch team list and send predictions
- [ ] Display prediction results with formatted odds/goals
- [ ] Add styling and responsiveness

### **Phase 5: Testing & Deployment (Week 8)**
- [ ] Full integration testing (docker-compose up)
- [ ] Performance testing (concurrent users)
- [ ] Documentation for running the server
- [ ] Docker image optimization and testing on target PC

### **Phase 6: V2 Features (Post-Launch)**
- [ ] Tournament bracket simulation logic
- [ ] Dashboard with charts and visualizations
- [ ] Prediction history API and storage
- [ ] Advanced analytics

---

## **11. Verification Criteria**

### **Functional Tests**
1. **Prediction Accuracy**: Model produces predictions within expected confidence ranges
2. **API Response**: POST /api/predict returns valid JSON with all required fields
3. **Team List**: `/api/teams` returns all valid teams from dataset
4. **Database**: Predictions can be logged and retrieved from PostgreSQL
5. **Retraining**: Admin endpoint successfully triggers model retraining

### **Performance Tests**
1. Single prediction responds in < 1 second (after model warm-up)
2. System handles 10+ concurrent users with < 2s response times
3. Retraining completes in < 10 minutes for full dataset

### **Docker Tests**
1. `docker-compose up` starts both web and db services
2. Web service is accessible at `http://localhost:5000`
3. Database persists data across container restarts (via volume)

### **Frontend Tests**
1. Form submits with valid team data
2. Results display predictions correctly
3. Mobile layout is readable on small screens

---

## **12. Decisions & Assumptions**

| Decision | Rationale |
|----------|-----------|
| **Flask over Django** | Lightweight, perfect for this API-driven app; Django overkill for scope |
| **PostgreSQL over SQLite** | Better for 10+ concurrent users; more reliable for production-like PC server |
| **Stateless API** | Simplifies architecture; users don't need accounts for V1 |
| **Server-side model only** | Model stays on server; users only see predictions (no model exposure) |
| **On-demand retraining** | Manual control allows validation before deploying new model |
| **HTML/CSS/JS frontend** | No build step required; simple to iterate and deploy in Docker |
| **Single Docker container** | Flask + models in one container for simplicity; can separate later |

---

## **13. Dependencies & External Data**

**Current CSV Data**:
- `fifa_mens_rank.csv` — Team rankings
- `international_matches1.csv` — Historical match results
- `world_cup_matches1.csv` — World Cup-specific results
- `world_cups1.csv` — World Cup metadata

**Python Packages** (to be finalized):
- Flask, Flask-SQLAlchemy (backend)
- TensorFlow (ML model) *or* PyTorch + scikit-learn
- psycopg2 (PostgreSQL driver)
- pandas, numpy (data processing)
- jupyter (optional, for exploration)

---

## **14. Future Enhancements (V2+)**

1. **Live Data Integration**: Fetch latest FIFA rankings from API
2. **Model Explainability**: Feature importance visualization
3. **User Accounts**: Save predictions, personal statistics
4. **Automated Retraining**: Cron job for monthly model updates
5. **Mobile App**: Companion React/Flutter app
6. **Predictions Marketplace**: Share and compare predictions across users
7. **Historical Model Performance**: Track accuracy of past predictions
8. **Advanced Tournament Modes**: Knockout simulations, group stage projections

---

## **Summary**

This specification defines a containerized, neural network-powered prediction service that:
- Accepts match inputs via a simple web form
- Returns comprehensive predictions (odds, goals, confidence, stats)
- Runs entirely on a single server for 10+ concurrent users
- Supports on-demand model retraining via admin API
- Is deployable immediately via Docker (V1) with clear roadmap for V2 enhancements
