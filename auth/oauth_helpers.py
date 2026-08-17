import requests
from backend.config import Config

def exchange_code_for_token(code):
    """Exchange authorization code for access token"""
    token_data = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': Config.SPOTIFY_REDIRECT_URI,
        'client_id': Config.SPOTIFY_CLIENT_ID,
        'client_secret': Config.SPOTIFY_CLIENT_SECRET
    }
    
    response = requests.post(Config.SPOTIFY_TOKEN_URL, data=token_data)
    return response.json()

def refresh_access_token(refresh_token):
    """Refresh expired access token"""
    token_data = {
        'grant_type': 'refresh_token',
        'refresh_token': refresh_token,
        'client_id': Config.SPOTIFY_CLIENT_ID,
        'client_secret': Config.SPOTIFY_CLIENT_SECRET
    }
    
    response = requests.post(Config.SPOTIFY_TOKEN_URL, data=token_data)
    return response.json()

def get_auth_url():
    """Generate Spotify authorization URL"""
    from urllib.parse import urlencode
    
    auth_params = {
        'client_id': Config.SPOTIFY_CLIENT_ID,
        'response_type': 'code',
        'redirect_uri': Config.SPOTIFY_REDIRECT_URI,
        'scope': ' '.join(Config.SCOPES)
    }
    return f'{Config.SPOTIFY_AUTH_URL}?{urlencode(auth_params)}'