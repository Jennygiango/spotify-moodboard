/**
 * DJ.js - DJ Mixer interface functionality
 * Handles playlist management, remixing, and saving
 */

let mixerState = {
    volume: 70,
    bass: 50,
    mids: 50,
    treble: 50,
    playbackMode: 'shuffle',
    selectedTrack: null
};

/**
 * Update volume and display value
 */
function updateVolume() {
    const volumeSlider = document.getElementById('volumeSlider');
    const volumeValue = document.getElementById('volumeValue');
    
    if (volumeSlider && volumeValue) {
        mixerState.volume = volumeSlider.value;
        volumeValue.textContent = volumeSlider.value + '%';
    }
}

/**
 * Update equalizer settings
 */
function updateEQ(band) {
    const slider = document.getElementById(band + 'Slider');
    if (slider) {
        mixerState[band] = slider.value;
        console.log(`${band} EQ: ${slider.value}`);
    }
}

/**
 * Set playback mode (shuffle or loop)
 */
function setPlaybackMode(mode) {
    document.querySelectorAll('.toggle-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    event.target.classList.add('active');
    mixerState.playbackMode = mode;
    console.log(`Playback mode: ${mode}`);
}

/**
 * Select a track and display in "Now Playing"
 */
function selectTrack(trackId, element) {
    document.querySelectorAll('.track-item, .preview-track').forEach(el => {
        el.style.background = '';
    });
    
    element.style.background = 'rgba(99, 102, 241, 0.2)';
    mixerState.selectedTrack = trackId;
    
    // Display track info
    const trackName = element.querySelector('.track-name')?.textContent || 'Unknown';
    const trackArtist = element.querySelector('.track-artist')?.textContent || 'Unknown Artist';
    
    const nowPlayingDiv = document.getElementById('nowPlaying');
    if (nowPlayingDiv) {
        nowPlayingDiv.innerHTML = `
            <p style="margin-bottom: 0.5rem;">
                <strong>${trackName}</strong>
            </p>
            <p style="font-size: 0.85rem; color: var(--text-tertiary);">${trackArtist}</p>
        `;
    }
}

/**
 * Preview a track (opens in Spotify)
 */
function previewTrack(event, trackUri) {
    event.stopPropagation();
    
    // Open Spotify Web Player
    const spotifyUrl = `spotify:track:${trackUri.split(':').pop()}`;
    window.open(spotifyUrl, '_blank');
    
    showMessage('🎵 Opening preview in Spotify...', 'success');
}

/**
 * Remix the playlist with new songs
 */
async function remixPlaylist() {
    showLoading('✨ Remixing with fresh tracks...');
    
    try {
        const response = await fetch('/api/remix-playlist', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                playlist_id: currentPlaylist.playlist_id,
                context: currentContext
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            // Update playlist
            currentPlaylist.tracks = data.tracks;
            renderPlaylist();
            renderPreview();
            showMessage('✨ Playlist remixed! 20 fresh tracks loaded.', 'success');
        }
    } catch (err) {
        showMessage('Failed to remix: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

/**
 * Change the context/mood (go back to mood selection)
 */
function changeContext() {
    const confirmChange = confirm('🔄 Change context? Your current selections will be reset.');
    if (confirmChange) {
        localStorage.removeItem('current_playlist');
        window.location.href = '/mood';
    }
}

/**
 * Save playlist as update to existing one
 */
async function savePlaylistUpdate() {
    showLoading('💾 Saving to existing playlist...');
    
    try {
        const response = await fetch('/api/save-playlist', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                playlist_id: currentPlaylist.playlist_id,
                tracks: currentPlaylist.tracks,
                mode: 'update'
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            showMessage('✓ Playlist updated successfully!', 'success');
        }
    } catch (err) {
        showMessage('Failed to save: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

/**
 * Save playlist as new
 */
async function savePlaylistNew() {
    showLoading('✨ Creating new playlist...');
    
    try {
        const response = await fetch('/api/save-playlist', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                tracks: currentPlaylist.tracks,
                context: currentContext,
                mode: 'new'
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showMessage(data.error, 'error');
        } else {
            // Update current playlist info
            currentPlaylist.playlist_id = data.playlist_id;
            currentPlaylist.playlist_name = data.playlist_name;
            updatePlaylistInfo();
            
            showMessage('✨ New playlist created and saved!', 'success');
        }
    } catch (err) {
        showMessage('Failed to save: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

/**
 * Back to mood check-in
 */
function backToMood() {
    const confirmBack = confirm('← Go back to mood check-in? Your current playlist will be lost.');
    if (confirmBack) {
        localStorage.removeItem('current_playlist');
        window.location.href = '/mood';
    }
}

/**
 * Show loading overlay
 */
function showLoading(text = 'Loading...') {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        document.getElementById('loadingText').textContent = text;
        overlay.style.display = 'flex';
    }
}

/**
 * Hide loading overlay
 */
function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = 'none';
    }
}

/**
 * Show temporary message (success or error)
 */
function showMessage(text, type = 'success') {
    const messageDiv = type === 'error' ? 
        document.getElementById('errorMessage') : 
        document.getElementById('successMessage');
    
    const textEl = type === 'error' ? 
        document.getElementById('errorText') : 
        document.getElementById('successText');
    
    if (messageDiv && textEl) {
        textEl.textContent = text;
        messageDiv.style.display = 'block';
        
        // Auto-hide after 3 seconds
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 3000);
    }
}
