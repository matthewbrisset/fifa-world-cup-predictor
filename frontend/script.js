// ==================== INITIALIZATION ====================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Initializing FIFA World Cup Predictor');
    loadTeams();
    setupEventListeners();
});

// ==================== EVENT LISTENERS ====================

function setupEventListeners() {
    const form = document.getElementById('predictionForm');
    form.addEventListener('submit', handlePredictionSubmit);
}

// ==================== LOAD TEAMS ====================

async function loadTeams() {
    try {
        const response = await fetch('/api/teams');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        const teams = data.teams || [];
        
        console.log(`Loaded ${teams.length} teams`);
        
        // Populate both team dropdowns
        const homeTeamSelect = document.getElementById('homeTeam');
        const awayTeamSelect = document.getElementById('awayTeam');
        
        // Keep the default option, then add teams
        teams.forEach(team => {
            const option1 = document.createElement('option');
            option1.value = team;
            option1.textContent = team;
            homeTeamSelect.appendChild(option1);
            
            const option2 = document.createElement('option');
            option2.value = team;
            option2.textContent = team;
            awayTeamSelect.appendChild(option2);
        });
    } catch (error) {
        console.error('Error loading teams:', error);
        showError('Failed to load team list. Please refresh the page.');
    }
}

// ==================== HANDLE FORM SUBMISSION ====================

async function handlePredictionSubmit(event) {
    event.preventDefault();
    
    // Hide any previous results/errors
    hideResults();
    hideError();
    
    // Get form values
    const homeTeam = document.getElementById('homeTeam').value;
    const awayTeam = document.getElementById('awayTeam').value;
    const matchDate = document.getElementById('matchDate').value;
    const venue = document.getElementById('venue').value;
    const tournamentStage = document.getElementById('tournamentStage').value;
    
    // Validate teams are different
    if (homeTeam === awayTeam) {
        showError('Home team and away team must be different');
        return;
    }
    
    // Show loading spinner
    showLoading();
    
    try {
        const requestData = {
            home_team: homeTeam,
            away_team: awayTeam,
            date: matchDate
        };
        
        if (venue) {
            requestData.venue = venue;
        }
        
        if (tournamentStage) {
            requestData.tournament_stage = tournamentStage;
        }
        
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestData)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Prediction failed');
        }
        
        const prediction = await response.json();
        displayResults(prediction);
    } catch (error) {
        console.error('Error getting prediction:', error);
        showError(error.message || 'Failed to get prediction. Please try again.');
    } finally {
        hideLoading();
    }
}

// ==================== DISPLAY RESULTS ====================

function displayResults(prediction) {
    const homeTeam = prediction.home_team;
    const awayTeam = prediction.away_team;
    const odds = prediction.odds;
    const goals = prediction.predicted_goals;
    const confidence = prediction.confidence;
    const stats = prediction.historical_stats || {};
    
    // Update match title
    document.getElementById('matchTitle').textContent = 
        `${homeTeam} vs ${awayTeam}`;
    
    // Update odds
    document.getElementById('homeTeamName').textContent = homeTeam;
    document.getElementById('homeWinOdds').textContent = 
        `${(odds.home_win * 100).toFixed(1)}%`;
    
    document.getElementById('drawOdds').textContent = 
        `${(odds.draw * 100).toFixed(1)}%`;
    
    document.getElementById('awayTeamName').textContent = awayTeam;
    document.getElementById('awayWinOdds').textContent = 
        `${(odds.away_win * 100).toFixed(1)}%`;
    
    // Update predicted goals
    document.getElementById('homeTeamNameGoals').textContent = homeTeam;
    document.getElementById('homeGoals').textContent = goals.home.toFixed(1);
    
    document.getElementById('awayTeamNameGoals').textContent = awayTeam;
    document.getElementById('awayGoals').textContent = goals.away.toFixed(1);
    
    // Update confidence
    const confidencePercent = Math.round(confidence * 100);
    document.getElementById('confidenceFill').style.width = `${confidencePercent}%`;
    document.getElementById('confidenceText').textContent = `${confidencePercent}% Confident`;
    document.getElementById('modelVersion').textContent = 
        `Model: ${prediction.model_version}`;
    
    // Update historical statistics
    const h2h = stats.head_to_head_wins || {};
    document.getElementById('h2hTitle').textContent = 'Head-to-Head Record';
    document.getElementById('h2hStats').innerHTML = `
        <div class="stat-value">
            <div class="stat-label">${homeTeam} Wins</div>
            <div class="stat-number">${h2h.home || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">Draws</div>
            <div class="stat-number">${h2h.draw || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">${awayTeam} Wins</div>
            <div class="stat-number">${h2h.away || 0}</div>
        </div>
    `;
    
    const homeForm = stats.recent_form_home || {};
    document.getElementById('homeFormTitle').textContent = `${homeTeam} Form`;
    document.getElementById('homeFormStats').innerHTML = `
        <div class="stat-value">
            <div class="stat-label">Wins</div>
            <div class="stat-number">${homeForm.wins || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">Draws</div>
            <div class="stat-number">${homeForm.draws || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">Losses</div>
            <div class="stat-number">${homeForm.losses || 0}</div>
        </div>
    `;
    
    const awayForm = stats.recent_form_away || {};
    document.getElementById('awayFormTitle').textContent = `${awayTeam} Form`;
    document.getElementById('awayFormStats').innerHTML = `
        <div class="stat-value">
            <div class="stat-label">Wins</div>
            <div class="stat-number">${awayForm.wins || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">Draws</div>
            <div class="stat-number">${awayForm.draws || 0}</div>
        </div>
        <div class="stat-value">
            <div class="stat-label">Losses</div>
            <div class="stat-number">${awayForm.losses || 0}</div>
        </div>
    `;
    
    // Show results section
    showResults();
}

// ==================== UI HELPER FUNCTIONS ====================

function showLoading() {
    document.getElementById('loadingSpinner').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingSpinner').style.display = 'none';
}

function showResults() {
    document.getElementById('resultsSection').style.display = 'block';
    // Scroll to results
    document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
}

function hideResults() {
    document.getElementById('resultsSection').style.display = 'none';
}

function showError(message) {
    const errorElement = document.getElementById('errorMessage');
    errorElement.textContent = message;
    errorElement.style.display = 'block';
    errorElement.scrollIntoView({ behavior: 'smooth' });
}

function hideError() {
    document.getElementById('errorMessage').style.display = 'none';
}

// ==================== UTILITY FUNCTIONS ====================

function formatPercentage(value) {
    return `${(value * 100).toFixed(1)}%`;
}

function formatGoals(value) {
    return value.toFixed(1);
}
