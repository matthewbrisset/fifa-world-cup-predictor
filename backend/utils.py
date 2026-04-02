"""Utility functions for FIFA World Cup Predictor.

This module provides helper functions for:
- Error response formatting
- Date and team name validation
- Output formatting (odds, goals, etc.)

Functions:
    format_error_response: Create standardized error JSON responses
    validate_date_format: Check if date string matches YYYY-MM-DD
    validate_team_name: Validate team name format
    format_odds_percentage: Convert odds decimal to percentage string
    format_goals: Format goals with one decimal place
"""

from datetime import datetime


def format_error_response(error_message: str, status_code: int = 400):
    """Format error response
    
    Purpose
    ----------
    Create a standardized error response with timestamp and status code.
    Used to ensure consistent error response format across the API.
    
    Parameters
    -----------
    error_message : str
        Human-readable error message
    status_code : int, optional
        HTTP status code (default: 400)
    
    Returns
    -----------
    tuple
        (dict with error, timestamp, status), int status code
    """
    return {
        'error': error_message,
        'timestamp': datetime.utcnow().isoformat(),
        'status': status_code
    }, status_code


def validate_date_format(date_string: str) -> bool:
    """Validate date format
    
    Purpose
    ----------
    Verify that a date string matches the expected YYYY-MM-DD format.
    
    Parameters
    -----------
    date_string : str
        Date string to validate
    
    Returns
    -----------
    bool
        True if valid YYYY-MM-DD format, False otherwise
    """
    try:
        datetime.strptime(date_string, '%Y-%m-%d')
        return True
    except ValueError:
        return False


def validate_team_name(team_name: str) -> bool:
    """Validate team name
    
    Purpose
    ----------
    Verify that a team name is a non-empty string.
    
    Parameters
    -----------
    team_name : str
        Team name to validate
    
    Returns
    -----------
    bool
        True if valid team name, False otherwise
    """
    return isinstance(team_name, str) and len(team_name.strip()) > 0


def format_odds_percentage(odds: float) -> str:
    """Format odds percentage
    
    Purpose
    ----------
    Convert a decimal odds value to a formatted percentage string
    rounded to one decimal place.
    
    Parameters
    -----------
    odds : float
        Odds as decimal between 0 and 1
    
    Returns
    -----------
    str
        Formatted percentage string, e.g. '45.5%'
    """
    return f"{round(odds * 100, 1)}%"


def format_goals(goals: float) -> str:
    """Format goals
    
    Purpose
    ----------
    Format predicted goals value with one decimal place precision.
    
    Parameters
    -----------
    goals : float
        Number of goals (can be decimal for predictions)
    
    Returns
    -----------
    str
        Formatted goals string, e.g. '1.8'
    """
    return f"{round(goals, 1)}"
