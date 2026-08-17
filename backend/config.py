import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
    SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
    SPOTIFY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI', 'http://127.0.0.1:5000/callback')
    FLASK_SECRET = os.getenv('FLASK_SECRET', 'dev_secret_key')
    PORT = int(os.getenv('PORT', 5000))
    
    SPOTIFY_AUTH_URL = 'https://accounts.spotify.com/authorize'
    SPOTIFY_TOKEN_URL = 'https://accounts.spotify.com/api/token'
    SPOTIFY_API_BASE = 'https://api.spotify.com/v1'
    
    SCOPES = [
        'user-read-private',
        'user-read-email',
        'user-top-read',
        'playlist-modify-public',
        'playlist-modify-private',
        'user-read-playback-state',
        'user-modify-playback-state',
        'streaming'
    ]
    
    MOOD_KEYWORDS = {
        'home': ['chill', 'relaxed', 'ambient', 'acoustic', 'relax', 'warm', 'jazz'],
        'work': ['focus', 'productivity', 'upbeat', 'instrumental'],
        'gym': ['energetic', 'pump', 'intense', 'high-energy'],
        'commute': ['driving', 'road trip', 'upbeat', 'pop'],
        'spa': ['calm', 'relaxation', 'meditation', 'lofi'],
        'Out': ['party', 'dance', 'club', 'upbeat']
    }