from flask import Flask, session, redirect, request, url_for, render_template, jsonify
from dotenv import load_dotenv
import os
from urllib.parse import urlencode

from backend.config import Config
from backend.spotify import SpotifyAPI
from backend.playlist_logic import PlaylistLogic
from auth.oauth_helpers import exchange_code_for_token, get_auth_url

load_dotenv()

app = Flask(__name__, static_folder='../frontend', template_folder='../templates')
app.secret_key = Config.FLASK_SECRET

# ==================== OAuth Flow ====================

@app.route('/login')
def login():
    """Redirect to Spotify OAuth"""
    return redirect(get_auth_url())

@app.route('/callback')
def callback():
    """Handle Spotify OAuth callback"""
    code = request.args.get('code')
    error = request.args.get('error')
    
    if error:
        return f'Error: {error}', 400
    
    if not code:
        return 'No code provided', 400
    
    try:
        token_info = exchange_code_for_token(code)
        
        if 'access_token' not in token_info:
            return 'Failed to get access token', 400
        
        session['access_token'] = token_info['access_token']
        session['refresh_token'] = token_info.get('refresh_token')
        
        spotify = SpotifyAPI(token_info['access_token'])
        user = spotify.get_current_user()
        session['user_id'] = user['id']
        
        return redirect(url_for('onboard'))
    except Exception as e:
        return f'Authentication failed: {str(e)}', 500

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect('/')

# ==================== Onboarding ====================

@app.route('/onboard')
def onboard():
    """Onboarding page"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    
    return render_template('onboard.html')

@app.route('/api/onboard', methods=['POST'])
def api_onboard():
    """Handle genre selection"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    choice = data.get('choice')
    genres = data.get('genres', [])
    
    try:
        if choice == 'top_tracks':
            playlist_logic = PlaylistLogic(session['access_token'])
            genres = playlist_logic.extract_genres_from_top_tracks()
        elif choice == 'manual':
            genres = genres[:3]
        else:
            genres = ['pop']
        
        session['user_genres'] = genres
        
        return jsonify({'genres': genres, 'status': 'onboarded'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== Mood Check-in ====================

@app.route('/mood')
def mood():
    """Mood check-in page"""
    if 'access_token' not in session:
        return redirect(url_for('login'))
    
    if 'user_genres' not in session:
        return redirect(url_for('onboard'))
    
    return render_template('mood.html', moods=list(Config.MOOD_KEYWORDS.keys()))

@app.route('/api/mood', methods=['POST'])
def api_mood():
    """Create mood-based playlist"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    mood = data.get('mood')
    
    if mood not in Config.MOOD_KEYWORDS:
        return jsonify({'error': 'Invalid mood'}), 400
    
    try:
        playlist_logic = PlaylistLogic(session['access_token'])
        user_genres = session.get('user_genres', ['pop'])
        
        playlist = playlist_logic.create_mood_playlist(mood, user_genres, session['user_id'])
        
        session['current_playlist_id'] = playlist['id']
        
        return jsonify({
            'playlist_id': playlist['id'],
            'playlist_name': playlist['name'],
            'playlist_url': playlist['external_urls'].get('spotify', '#'),
            'tracks': [
                {
                    'id': track['id'],
                    'name': track['name'],
                    'artists': ', '.join([a['name'] for a in track.get('artists', [])]),
                    'uri': track['uri']
                }
                for track in playlist.get('tracks', {}).get('items', [])
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== DJ Mixer ====================

@app.route('/dj')
def dj():
    """DJ mixer page"""
    if 'access_token' not in session or 'current_playlist_id' not in session:
        return redirect(url_for('mood'))
    
    return render_template('dj.html')

@app.route('/api/playlist/<playlist_id>')
def api_get_playlist(playlist_id):
    """Get playlist tracks"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        playlist = spotify.get_playlist(playlist_id)
        
        return jsonify({
            'id': playlist['id'],
            'name': playlist['name'],
            'tracks': [
                {
                    'id': track['track']['id'],
                    'name': track['track']['name'],
                    'artists': ', '.join([a['name'] for a in track['track'].get('artists', [])]),
                    'uri': track['track']['uri'],
                    'position': idx
                }
                for idx, track in enumerate(playlist.get('tracks', {}).get('items', []))
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playlist/<playlist_id>/add', methods=['POST'])
def api_add_track(playlist_id):
    """Add track to playlist"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    track_uri = data.get('track_uri')
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        spotify.add_tracks_to_playlist(playlist_id, [track_uri])
        return jsonify({'status': 'added'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playlist/<playlist_id>/remove', methods=['POST'])
def api_remove_track(playlist_id):
    """Remove track from playlist"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    track_uri = data.get('track_uri')
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        spotify.remove_tracks_from_playlist(playlist_id, [track_uri])
        return jsonify({'status': 'removed'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/playlist/<playlist_id>/reorder', methods=['POST'])
def api_reorder_tracks(playlist_id):
    """Reorder tracks in playlist"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    range_start = data.get('range_start')
    insert_before = data.get('insert_before')
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        spotify.reorder_playlist_tracks(playlist_id, range_start, insert_before)
        return jsonify({'status': 'reordered'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search')
def api_search():
    """Search for tracks"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    query = request.args.get('q', '')
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        tracks = spotify.search(query, limit=10)
        
        return jsonify({
            'tracks': [
                {
                    'id': track['id'],
                    'name': track['name'],
                    'artists': ', '.join([a['name'] for a in track.get('artists', [])]),
                    'uri': track['uri'],
                    'image': track.get('album', {}).get('images', [{}])[0].get('url', '')
                }
                for track in tracks
            ]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== Location Detection ====================

@app.route('/api/detect-location', methods=['POST'])
def api_detect_location():
    """Analyze image and detect user's location/surroundings"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        # Check if image was uploaded
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        # Analyze the image
        from backend.location_detector import LocationDetector
        detector = LocationDetector()
        result = detector.analyze_image(image_file)
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': f'Image analysis failed: {str(e)}'}), 500

# ==================== Playlist Management ====================

@app.route('/api/remix-playlist', methods=['POST'])
def api_remix_playlist():
    """Remix playlist with new tracks based on context"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    playlist_id = data.get('playlist_id')
    context = data.get('context', 'home')
    
    try:
        playlist_logic = PlaylistLogic(session['access_token'])
        user_genres = session.get('user_genres', ['pop'])
        
        # Generate new tracks for the context
        new_tracks = playlist_logic.search_and_filter_tracks(
            context, 
            user_genres,
            limit=20
        )
        
        if not new_tracks:
            return jsonify({'error': 'Could not generate new tracks'}), 400
        
        # Clear existing playlist and add new tracks
        spotify = SpotifyAPI(session['access_token'])
        
        # Get current tracks to remove
        playlist = spotify.get_playlist(playlist_id)
        current_track_uris = [
            t['track']['uri'] 
            for t in playlist.get('tracks', {}).get('items', [])
        ]
        
        # Remove old tracks if any
        if current_track_uris:
            spotify.remove_tracks_from_playlist(playlist_id, current_track_uris)
        
        # Add new tracks
        new_track_uris = [track['uri'] for track in new_tracks[:20]]
        if new_track_uris:
            spotify.add_tracks_to_playlist(playlist_id, new_track_uris)
        
        return jsonify({
            'status': 'remixed',
            'tracks': [
                {
                    'id': track['id'],
                    'name': track['name'],
                    'artists': ', '.join([a['name'] for a in track.get('artists', [])]),
                    'uri': track['uri']
                }
                for track in new_tracks[:20]
            ]
        })
        
    except Exception as e:
        return jsonify({'error': f'Remix failed: {str(e)}'}), 500

@app.route('/api/save-playlist', methods=['POST'])
def api_save_playlist():
    """Save or update playlist"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json
    mode = data.get('mode', 'update')  # 'update' or 'new'
    tracks = data.get('tracks', [])
    context = data.get('context', 'home')
    playlist_id = data.get('playlist_id')
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        
        if mode == 'update' and playlist_id:
            # Update existing playlist
            playlist_name = data.get('playlist_name', f'MoodWave - {context.title()}')
            
            # Replace tracks
            current_playlist = spotify.get_playlist(playlist_id)
            current_uris = [
                t['track']['uri'] 
                for t in current_playlist.get('tracks', {}).get('items', [])
            ]
            
            if current_uris:
                spotify.remove_tracks_from_playlist(playlist_id, current_uris)
            
            new_uris = [track['uri'] for track in tracks if 'uri' in track]
            if new_uris:
                spotify.add_tracks_to_playlist(playlist_id, new_uris)
            
            return jsonify({
                'status': 'updated',
                'playlist_id': playlist_id,
                'playlist_name': playlist_name,
                'tracks_count': len(new_uris)
            })
        
        else:
            # Create new playlist
            playlist_name = f'🎵 MoodWave - {context.title()} Mix'
            playlist_desc = f'Auto-curated by MoodWave based on {context} context'
            
            new_playlist = spotify.create_playlist(
                session['user_id'],
                playlist_name,
                playlist_desc
            )
            
            new_uris = [track['uri'] for track in tracks if 'uri' in track]
            if new_uris:
                spotify.add_tracks_to_playlist(new_playlist['id'], new_uris)
            
            return jsonify({
                'status': 'created',
                'playlist_id': new_playlist['id'],
                'playlist_name': playlist_name,
                'playlist_url': new_playlist['external_urls'].get('spotify', '#'),
                'tracks_count': len(new_uris)
            })
        
    except Exception as e:
        return jsonify({'error': f'Save failed: {str(e)}'}), 500

@app.route('/api/preview-playlist/<playlist_id>')
def api_preview_playlist(playlist_id):
    """Get top 10 tracks from playlist for preview"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        spotify = SpotifyAPI(session['access_token'])
        playlist = spotify.get_playlist(playlist_id)
        
        tracks = playlist.get('tracks', {}).get('items', [])[:10]
        
        return jsonify({
            'playlist_id': playlist_id,
            'playlist_name': playlist.get('name'),
            'preview_count': len(tracks),
            'tracks': [
                {
                    'id': track['track']['id'],
                    'name': track['track']['name'],
                    'artists': ', '.join([a['name'] for a in track['track'].get('artists', [])]),
                    'uri': track['track']['uri'],
                    'position': idx
                }
                for idx, track in enumerate(tracks)
            ]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== Session Management ====================

@app.route('/api/session/check-mood-checkin')
def api_check_mood_checkin():
    """Check if user needs to do mood check-in (1 hour rule)"""
    if 'access_token' not in session:
        return jsonify({'authenticated': False}), 401
    
    try:
        from datetime import datetime, timedelta
        
        last_checkin = session.get('last_mood_checkin')
        now = datetime.now()
        
        if not last_checkin:
            needs_checkin = True
        else:
            last_checkin_time = datetime.fromisoformat(last_checkin)
            needs_checkin = (now - last_checkin_time) > timedelta(hours=1)
        
        return jsonify({
            'authenticated': True,
            'needs_checkin': needs_checkin,
            'last_checkin': last_checkin
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/record-checkin', methods=['POST'])
def api_record_checkin():
    """Record that user completed mood check-in"""
    if 'access_token' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        from datetime import datetime
        session['last_mood_checkin'] = datetime.now().isoformat()
        
        return jsonify({'status': 'recorded'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== Home & Status ====================

@app.route('/')
def index():
    """Home page"""
    if 'access_token' in session:
        return redirect(url_for('mood'))
    return render_template('login.html')

@app.route('/api/status')
def api_status():
    """Get auth status"""
    return jsonify({
        'authenticated': 'access_token' in session,
        'user_id': session.get('user_id'),
        'onboarded': 'user_genres' in session
    })

if __name__ == '__main__':
    app.run(debug=True, port=Config.PORT)
