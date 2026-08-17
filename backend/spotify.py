import requests
from backend.config import Config

class SpotifyAPI:
    def __init__(self, access_token):
        self.access_token = access_token
        self.headers = {'Authorization': f'Bearer {access_token}'}
    
    def get_current_user(self):
        """Get current user info"""
        response = requests.get(f'{Config.SPOTIFY_API_BASE}/me', headers=self.headers)
        return response.json()
    
    def get_top_tracks(self, limit=3):
        """Get user's top 3 tracks"""
        response = requests.get(
            f'{Config.SPOTIFY_API_BASE}/me/top/tracks',
            headers=self.headers,
            params={'limit': limit}
        )
        return response.json()
    
    def get_audio_features(self, track_ids):
        """Get audio features for tracks"""
        if not track_ids:
            return []
        response = requests.get(
            f'{Config.SPOTIFY_API_BASE}/audio-features',
            headers=self.headers,
            params={'ids': ','.join(track_ids)}
        )
        return response.json().get('audio_features', [])
    
    def search(self, query, limit=20):
        """Search for tracks"""
        response = requests.get(
            f'{Config.SPOTIFY_API_BASE}/search',
            headers=self.headers,
            params={'q': query, 'type': 'track', 'limit': limit}
        )
        return response.json().get('tracks', {}).get('items', [])
    
    def create_playlist(self, user_id, name, description=''):
        """Create a new playlist for user"""
        payload = {
            'name': name,
            'description': description,
            'public': False
        }
        response = requests.post(
            f'{Config.SPOTIFY_API_BASE}/users/{user_id}/playlists',
            headers=self.headers,
            json=payload
        )
        return response.json()
    
    def add_tracks_to_playlist(self, playlist_id, track_uris):
        """Add tracks to a playlist"""
        response = requests.post(
            f'{Config.SPOTIFY_API_BASE}/playlists/{playlist_id}/tracks',
            headers=self.headers,
            json={'uris': track_uris}
        )
        return response.json()
    
    def remove_tracks_from_playlist(self, playlist_id, track_uris):
        """Remove tracks from a playlist"""
        response = requests.delete(
            f'{Config.SPOTIFY_API_BASE}/playlists/{playlist_id}/tracks',
            headers=self.headers,
            json={'tracks': [{'uri': uri} for uri in track_uris]}
        )
        return response.json()
    
    def reorder_playlist_tracks(self, playlist_id, range_start, insert_before, range_length=1):
        """Reorder tracks in a playlist"""
        response = requests.put(
            f'{Config.SPOTIFY_API_BASE}/playlists/{playlist_id}/tracks',
            headers=self.headers,
            json={
                'range_start': range_start,
                'insert_before': insert_before,
                'range_length': range_length
            }
        )
        return response.json()
    
    def get_playlist(self, playlist_id):
        """Get playlist details and tracks"""
        response = requests.get(
            f'{Config.SPOTIFY_API_BASE}/playlists/{playlist_id}',
            headers=self.headers
        )
        return response.json()
    
    def get_user_top_artists(self, limit=5):
        """Get user's top artists"""
        response = requests.get(
            f'{Config.SPOTIFY_API_BASE}/me/top/artists',
            headers=self.headers,
            params={'limit': limit}
        )
        return response.json().get('items', [])
