from backend.config import Config
from backend.spotify import SpotifyAPI

class PlaylistLogic:
    def __init__(self, access_token):
        self.spotify = SpotifyAPI(access_token)
    
    def extract_genres_from_top_tracks(self):
        """Extract genres from user's top tracks"""
        top_tracks = self.spotify.get_top_tracks(limit=3)
        genres = set()
        
        for track in top_tracks.get('items', []):
            name_lower = track['name'].lower()
            for mood_keywords in Config.MOOD_KEYWORDS.values():
                for keyword in mood_keywords:
                    if keyword in name_lower:
                        genres.add(keyword)
        
        return list(genres) if genres else ['pop', 'indie']
    
    def get_user_genres(self):
        """Get user's top artists' genres"""
        top_artists = self.spotify.get_user_top_artists(limit=5)
        genres = set()
        for artist in top_artists:
            genres.update(artist.get('genres', []))
        return list(genres) if genres else ['pop']
    
    def build_search_query(self, mood, genres):
        """Build search query from mood and genres"""
        mood_keywords = Config.MOOD_KEYWORDS.get(mood, [])
        if not mood_keywords:
            mood_keywords = ['upbeat']
        
        genres_str = ' '.join(genres[:2])
        mood_str = ' '.join(mood_keywords[:2])
        
        return f'{mood_str} {genres_str}'
    
    def search_and_filter_tracks(self, context, user_genres=None, limit=30):
        """
        Search for tracks based on context and filter by user's genres.
        
        Args:
            context: The mood/context (e.g., 'home', 'gym', 'work')
            user_genres: User's preferred genres for filtering
            limit: Maximum number of tracks to return
            
        Returns:
            List of track dictionaries with id, name, artists, uri
        """
        if isinstance(context, str) and context in Config.MOOD_KEYWORDS:
            mood_keywords = Config.MOOD_KEYWORDS[context]
        else:
            mood_keywords = ['upbeat']
        
        if user_genres is None:
            user_genres = ['pop']
        
        # Build comprehensive search query
        mood_str = ' '.join(mood_keywords[:3])
        genres_str = ' '.join(user_genres[:2]) if user_genres else 'pop'
        
        query = f'{mood_str} {genres_str}'
        
        # Search with generous limit to allow filtering
        try:
            tracks = self.spotify.search(query, limit=min(limit * 2, 50))
            return tracks[:limit]
        except:
            # Fallback: search with simpler query
            fallback_query = ' '.join(mood_keywords[:2])
            tracks = self.spotify.search(fallback_query, limit=limit)
            return tracks
    
    def create_mood_playlist(self, mood, genres, user_id):
        """
        Create a mood-based playlist and populate it with tracks.
        
        Args:
            mood: The mood/context
            genres: User's preferred genres
            user_id: Spotify user ID
            
        Returns:
            Playlist object with tracks
        """
        mood_display = mood.title() if mood != 'Out' else 'Out'
        mood_keywords = Config.MOOD_KEYWORDS.get(mood, ['upbeat'])
        
        playlist_name = f'🎵 {mood_display} Vibes - {mood_keywords[0].title()}'
        playlist_desc = f'Auto-curated MoodWave playlist for {mood} context'
        
        # Create playlist
        playlist = self.spotify.create_playlist(user_id, playlist_name, playlist_desc)
        playlist_id = playlist['id']
        
        # Generate search query and find tracks
        tracks = self.search_and_filter_tracks(mood, genres, limit=20)
        
        # Add tracks to playlist (max 100 per request, but we're doing 20)
        track_uris = [track['uri'] for track in tracks[:20]]
        if track_uris:
            self.spotify.add_tracks_to_playlist(playlist_id, track_uris)
        
        # Format response with track details
        formatted_tracks = [
            {
                'id': track.get('id'),
                'name': track.get('name'),
                'artists': ', '.join([a.get('name', 'Unknown') for a in track.get('artists', [])]),
                'uri': track.get('uri')
            }
            for track in tracks[:20]
        ]
        
        return {
            'id': playlist['id'],
            'name': playlist['name'],
            'external_urls': playlist.get('external_urls', {}),
            'tracks': {
                'items': [
                    {'track': {
                        'id': t['id'],
                        'name': t['name'],
                        'artists': [{'name': artist} for artist in t['artists'].split(', ')],
                        'uri': t['uri']
                    }}
                    for t in formatted_tracks
                ]
            }
        }
    
    def remix_playlist_with_mood(self, playlist_id, mood, genres):
        """
        Remix a playlist by replacing tracks with new ones for the mood.
        
        Args:
            playlist_id: Spotify playlist ID
            mood: The mood/context
            genres: User's preferred genres
            
        Returns:
            List of new tracks
        """
        # Get new tracks for the mood
        new_tracks = self.search_and_filter_tracks(mood, genres, limit=20)
        
        return new_tracks
