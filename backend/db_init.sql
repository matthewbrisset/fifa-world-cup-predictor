-- FIFA World Cup Predictor Database Initialization Script
-- This script creates the necessary enums and base tables

-- Create ENUM types
CREATE TYPE result_enum AS ENUM ('home_win', 'away_win', 'draw');

-- Create matches_history table
CREATE TABLE IF NOT EXISTS matches_history (
    id VARCHAR(36) PRIMARY KEY,
    home_team VARCHAR(100) NOT NULL,
    away_team VARCHAR(100) NOT NULL,
    match_date DATE NOT NULL,
    venue VARCHAR(150),
    home_goals INTEGER,
    away_goals INTEGER,
    result result_enum,
    tournament VARCHAR(100),
    stage VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indices for frequently queried columns
CREATE INDEX IF NOT EXISTS idx_matches_home_team ON matches_history(home_team);
CREATE INDEX IF NOT EXISTS idx_matches_away_team ON matches_history(away_team);
CREATE INDEX IF NOT EXISTS idx_matches_date ON matches_history(match_date);

-- Create team_stats table
CREATE TABLE IF NOT EXISTS team_stats (
    id VARCHAR(36) PRIMARY KEY,
    team_name VARCHAR(100) UNIQUE NOT NULL,
    fifa_ranking INTEGER,
    recent_wins INTEGER DEFAULT 0,
    recent_losses INTEGER DEFAULT 0,
    recent_draws INTEGER DEFAULT 0,
    goals_for INTEGER DEFAULT 0,
    goals_against INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for team_stats
CREATE INDEX IF NOT EXISTS idx_team_stats_name ON team_stats(team_name);

-- Create predictions_log table
CREATE TABLE IF NOT EXISTS predictions_log (
    id VARCHAR(36) PRIMARY KEY,
    home_team VARCHAR(100) NOT NULL,
    away_team VARCHAR(100) NOT NULL,
    predicted_odds_home NUMERIC(5,4) NOT NULL,
    predicted_odds_away NUMERIC(5,4) NOT NULL,
    predicted_odds_draw NUMERIC(5,4) NOT NULL,
    predicted_goals_home NUMERIC(4,2),
    predicted_goals_away NUMERIC(4,2),
    actual_result result_enum,
    model_version VARCHAR(50) NOT NULL,
    prediction_accuracy BOOLEAN,
    confidence NUMERIC(5,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indices for predictions_log
CREATE INDEX IF NOT EXISTS idx_predictions_home_team ON predictions_log(home_team);
CREATE INDEX IF NOT EXISTS idx_predictions_away_team ON predictions_log(away_team);
CREATE INDEX IF NOT EXISTS idx_predictions_created_at ON predictions_log(created_at);

-- Create model_versions table
CREATE TABLE IF NOT EXISTS model_versions (
    id VARCHAR(36) PRIMARY KEY,
    version_name VARCHAR(50) UNIQUE NOT NULL,
    training_date DATE NOT NULL,
    accuracy NUMERIC(5,4),
    sample_size INTEGER,
    file_path VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for model_versions
CREATE INDEX IF NOT EXISTS idx_model_versions_active ON model_versions(is_active);
CREATE INDEX IF NOT EXISTS idx_model_versions_name ON model_versions(version_name);
