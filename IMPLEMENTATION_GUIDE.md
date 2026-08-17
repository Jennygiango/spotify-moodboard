# MoodWave Enhancement Documentation

## Overview
This document outlines all the changes made to implement the enhanced MoodWave platform with:
- **Location Detection**: Image analysis to detect user surroundings and recommend music
- **DJ Mixer Interface**: Interactive playlist management with live mixing controls
- **Dark Theme UI**: Holographic design with indigo and cyber-green accents
- **Session Management**: 1-hour mood check-in reminders
- **Playlist Management**: Save to existing or create new playlists, remix functionality

---

## 📁 File Structure & Changes

### **FRONTEND FILES**

#### 1. **templates/base.html** (NEW)
- **Purpose**: Base template extending to all pages
- **Features**:
  - Header with navigation
  - Footer with branding
  - Sticky header with auth status
  - Responsive mobile design
- **Used By**: All HTML pages (mood.html, dj.html, index.html, etc.)
- **Dependencies**: styles.css, JS utilities

#### 2. **frontend/styles.css** (COMPLETELY REWRITTEN)
- **Changes**: 
  - Complete dark theme implementation
  - CSS variables for holographic colors (indigo, cyan, green)
  - Plus Jakarta Sans font integration
  - Animations: EQ pulse, fade-in, slide-in effects
  - Grid layouts for mood cards, DJ mixer, track lists
- **Key Classes**:
  - `.mood-card` - Interactive mood selection cards
  - `.dj-container` - Main DJ mixer layout
  - `.mixer-panel` - Control panel on the right
  - `.track-list` - Scrollable playlist display
  - `.preview-tracks` - Top 10 track preview grid
  - `.location-detector` - Image upload section
- **Responsive**: Fully responsive for mobile, tablet, desktop

#### 3. **templates/mood.html** (COMPLETELY REWRITTEN)
- **Previous**: Basic mood selection
- **Now**:
  - Extends base.html template
  - Six mood category cards (home, work, gym, commute, spa, out)
  - Image upload section with drag-and-drop
  - Real-time image preview
  - Location detection result display
  - Integrated loading and error states
- **JavaScript**: Inline script handles:
  - `selectMood(mood)` - Select mood and create playlist
  - `handleImageUpload()` - Process uploaded images
  - `analyzeLocation(file)` - Send image to backend
  - `displayDetectionResult(data)` - Show detection results
- **Assets**: Calls location.js for image handling
- **Session**: Stores selected mood in localStorage

#### 4. **templates/dj.html** (COMPLETELY REWRITTEN)
- **Previous**: Basic DJ interface
- **Now**: 
  - Extends base.html template
  - Two-column layout: Playlist (left) + Mixer Panel (right)
  - Playlist header with context info and action buttons
  - **Preview Section**: Shows top 10 tracks in grid
  - **Full Track List**: Scrollable list of all 20 tracks
  - **Mixer Panel** (right side):
    - Now Playing display
    - Master Volume slider
    - 3-band Equalizer (Bass, Mids, Treble)
    - Playback Mode toggle (Shuffle/Loop)
    - Save options (Replace / New)
    - Quick Actions
- **JavaScript**: 
  - `initializeDJ()` - Load playlist from localStorage
  - `renderPlaylist()` - Display all tracks
  - `renderPreview()` - Show top 10 preview
  - `selectTrack()` - Select and display track info
  - `remixPlaylist()` - Call API to remix
  - `savePlaylistUpdate()` - Save to existing
  - `savePlaylistNew()` - Save as new
  - `backToMood()` - Return to mood selection
- **Responsive**: Grid changes to single column on mobile

#### 5. **frontend/js/location.js** (NEW)
- **Purpose**: Image upload and location detection
- **Functions**:
  - `initializeLocationDetector()` - Setup upload area
  - `handleImageUpload(file)` - Process image file
  - `analyzeImage(file)` - Send to backend /api/detect-location
  - `displayDetectionResult(data)` - Show results with confidence
  - `createPlaylistFromDetection(data)` - Auto-create playlist after detection
- **Features**:
  - Drag-and-drop upload
  - File size validation (max 5MB)
  - Image preview display
  - Auto-playlist creation after analysis
  - Error handling and user feedback
- **Dependencies**: None (vanilla JS)

#### 6. **frontend/js/dj.js** (REWRITTEN)
- **Purpose**: DJ mixer functionality
- **Variables**: `mixerState` object tracks:
  - volume, bass, mids, treble, playbackMode, selectedTrack
- **Functions**:
  - `updateVolume()` - Volume slider handler
  - `updateEQ(band)` - Equalizer slider handler
  - `setPlaybackMode(mode)` - Shuffle/Loop toggle
  - `selectTrack(trackId, element)` - Select track for display
  - `previewTrack(event, trackUri)` - Open in Spotify
  - `remixPlaylist()` - Call /api/remix-playlist
  - `savePlaylistUpdate()` - Call /api/save-playlist with mode:'update'
  - `savePlaylistNew()` - Call /api/save-playlist with mode:'new'
  - UI helpers: showLoading(), hideLoading(), showMessage()
- **Dependencies**: Backend API endpoints

#### 7. **frontend/js/utils.js** (NEW)
- **Purpose**: Shared utility functions
- **Modules**:
  - **SessionManager**: 
    - `shouldShowMoodCheckIn()` - 1-hour check-in logic
    - `recordMoodCheckIn()` - Timestamp recording
    - `hasCompletedOnboarding()` - Onboarding check
    - `clearSession()` - Logout clearing
  - **Formatter**: Format durations, numbers, names
  - **API**: Centralized API calls
  - **Theme**: CSS variable access
  - **Validator**: File and data validation
  - **Debug**: Logging with timestamps
- **Dependencies**: None (vanilla JS utilities)

---

### **BACKEND FILES**

#### 1. **backend/location_detector.py** (NEW)
- **Purpose**: AI-powered image analysis for context detection
- **Class**: `LocationDetector`
- **Key Methods**:
  - `analyze_image(image_file)` - Main analysis entry point
    - Returns: `{detected_context, confidence, description, music_keywords, energy_level, debug_info}`
  - `_analyze_brightness(image)` - Calculate image brightness (0-1)
  - `_analyze_saturation(image)` - Calculate color saturation (0-1)
  - `_analyze_colors(image)` - Analyze color distribution
  - `_analyze_edges(image)` - Detect edge density for complexity
  - `_classify_context()` - ML-like classification based on features
- **Context Mappings**:
  ```
  home  → Warm, dim, cozy → Relaxing music
  work  → Bright, neutral, structured → Focus music
  gym   → Bright, high energy, equipment edges → Energetic music
  commute → Metallic, uniform patterns → Upbeat music
  spa   → Soft, warm, calming colors → Meditation music
  out   → Natural, varied, bright → Party music
  ```
- **Dependencies**: PIL (Pillow), numpy
- **Visual Features Used**:
  - Brightness threshold
  - Color saturation levels
  - RGB channel analysis
  - Edge density (Sobel-like detection)

#### 2. **backend/server.py** (ENHANCED)
- **New Endpoints Added**:

##### Location Detection
```python
POST /api/detect-location
  Input: Form data with 'image' file
  Output: {detected_context, confidence, description, music_keywords, energy_level}
  Purpose: Analyze uploaded image and detect surroundings
```

##### Playlist Management
```python
POST /api/remix-playlist
  Input: {playlist_id, context}
  Output: {status, tracks[]}
  Purpose: Replace playlist tracks with new ones for context

POST /api/save-playlist
  Input: {mode, tracks, context, playlist_id?}
  Output: {status, playlist_id, playlist_name, tracks_count}
  Purpose: Save playlist (update existing or create new)
  
GET /api/preview-playlist/<playlist_id>
  Output: {playlist_id, playlist_name, preview_count, tracks[]}
  Purpose: Get top 10 tracks for preview
```

##### Session Management
```python
GET /api/session/check-mood-checkin
  Output: {authenticated, needs_checkin, last_checkin}
  Purpose: Check if 1-hour mood check-in is needed

POST /api/session/record-checkin
  Purpose: Record that user completed check-in
```

- **Existing Endpoints** (still present):
  - POST /api/mood - Create mood playlist
  - POST /api/onboard - Handle onboarding
  - GET /api/status - Get auth status
  - GET /api/search - Search tracks
  - GET/POST /api/playlist/* - Playlist operations

#### 3. **backend/playlist_logic.py** (ENHANCED)
- **Enhanced Methods**:
  - `search_and_filter_tracks(context, user_genres, limit)` 
    - Now accepts context instead of query string
    - Better error handling and fallback searches
    - Limit up to 20 tracks
  - `create_mood_playlist(mood, genres, user_id)`
    - Improved formatting
    - Better track organization
    - Returns properly formatted track list
  - `remix_playlist_with_mood(playlist_id, mood, genres)` (NEW)
    - Gets new tracks for remixing
- **Unchanged**:
  - `extract_genres_from_top_tracks()`
  - `get_user_genres()`
  - `build_search_query()`

#### 4. **backend/config.py** (REFERENCE)
- **Mood Mappings** (used by location detector):
  ```python
  MOOD_KEYWORDS = {
      'home': ['chill', 'relaxed', 'ambient', 'acoustic', ...],
      'work': ['focus', 'productivity', 'upbeat', 'instrumental'],
      'gym': ['energetic', 'pump', 'intense', 'high-energy'],
      'commute': ['driving', 'road trip', 'upbeat', 'pop'],
      'spa': ['calm', 'relaxation', 'meditation', 'lofi'],
      'Out': ['party', 'dance', 'club', 'upbeat']
  }
  ```
- **No Changes** to config file itself

#### 5. **backend/requirements.txt** (UPDATED)
- **Added**:
  - `numpy==1.24.0` - For image analysis
- **Already Present**:
  - Flask, requests, python-dotenv, Pillow

---

## 🎨 UI/UX Changes When Layout is Modified

### **If You Change Mood Card Styling**
**Files Affected**: 
1. `frontend/styles.css` - `.mood-card` class (line ~690)
2. `templates/mood.html` - `.mood-grid` container (line ~16)

**Elements Modified**:
- Card size, colors, hover effects
- Grid layout (auto-fit grid)

---

### **If You Change DJ Mixer Layout**
**Files Affected**:
1. `frontend/styles.css` - `.dj-container`, `.mixer-panel`, `.playlist-section` (lines ~1050-1150)
2. `templates/dj.html` - Main layout structure (line ~8-40)
3. `frontend/js/dj.js` - May need to update element selectors if HTML changes

**Elements Modified**:
- Two-column grid (1fr 350px)
- Mixer panel styling and positioning
- Track list scrolling

---

### **If You Change Color Scheme**
**Files Affected**:
1. `frontend/styles.css` - CSS root variables (lines ~1-55):
   ```css
   --accent-indigo: #6366f1
   --accent-green: #00ff88
   --accent-cyan: #0ea5e9
   ```
2. All component classes that use these variables

**How to Change**:
- Update hex codes in `:root` CSS variables
- All components automatically use new colors

---

### **If You Change Header/Navigation**
**Files Affected**:
1. `templates/base.html` - Header section (lines ~10-35)
2. `frontend/styles.css` - `.header`, `.navbar`, `.nav-link` (lines ~100-150)

**To Modify**:
- Edit navigation links in base.html
- Update styling in styles.css
- Header appears on all pages

---

## 🔄 Data Flow Diagrams

### **Mood Selection → Playlist Creation**
```
User clicks mood card (mood.html)
  ↓
selectMood(mood) function
  ↓
fetch POST /api/mood {mood}
  ↓
Backend creates playlist via Spotify API
  ↓
Response includes 20 tracks
  ↓
Store in localStorage['current_playlist']
  ↓
Redirect to /dj (DJ mixer page)
  ↓
initializeDJ() loads from localStorage
  ↓
Display playlist with preview + full list
```

### **Image Upload → Location Detection → Playlist**
```
User uploads image (mood.html - location-detector)
  ↓
handleImageUpload(file) - validate & preview
  ↓
analyzeImage(file)
  ↓
fetch POST /api/detect-location (FormData with image)
  ↓
Backend LocationDetector.analyze_image()
  ↓
Analyze: brightness, saturation, colors, edges
  ↓
Classify context: home/work/gym/commute/spa/out
  ↓
Return {detected_context, confidence, music_keywords}
  ↓
Display result with confidence percentage
  ↓
Auto-create playlist for detected context
  ↓
Redirect to /dj
```

### **DJ Mixer - Remix Flow**
```
User clicks "Remix" button (dj.html)
  ↓
remixPlaylist()
  ↓
fetch POST /api/remix-playlist {playlist_id, context}
  ↓
Backend:
  1. Get new tracks for context
  2. Clear old tracks from playlist
  3. Add new tracks (20)
  ↓
Response: {status: 'remixed', tracks[]}
  ↓
Update currentPlaylist.tracks in memory
  ↓
renderPlaylist() & renderPreview()
  ↓
Display new tracks
  ↓
Show success message
```

### **DJ Mixer - Save Flow**
```
User clicks "Save as New" (dj.html)
  ↓
savePlaylistNew()
  ↓
fetch POST /api/save-playlist {
  tracks: currentPlaylist.tracks,
  context: currentContext,
  mode: 'new'
}
  ↓
Backend:
  1. Create new playlist on Spotify
  2. Add tracks to new playlist
  ↓
Response: {playlist_id, playlist_name, playlist_url}
  ↓
Update currentPlaylist with new ID
  ↓
Show success message
```

---

## 🛠️ Installation & Setup

### **1. Install Dependencies**
```bash
cd spotify-moodboard/backend
pip install -r requirements.txt
```

### **2. Environment Variables** (.env)
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:5000/callback
FLASK_SECRET=your_secret_key
PORT=5000
```

### **3. Run Server**
```bash
python -m backend.server
```

### **4. Access Application**
```
http://localhost:5000
```

---

## 📝 Key Features Summary

| Feature | Location | Implementation |
|---------|----------|-----------------|
| Dark Theme | styles.css | CSS variables + color classes |
| Image Upload | mood.html, location.js | Drag-drop + file input |
| Location Detection | location_detector.py | Computer vision analysis |
| DJ Mixer | dj.html | Interactive UI with localStorage |
| Playlist Preview | dj.html | Top 10 track grid display |
| Remix | dj.js → /api/remix-playlist | Replace tracks with new ones |
| Save Options | dj.js | Update existing or create new |
| Session Mgmt | server.py | 1-hour check-in logic |

---

## 🚀 Future Enhancements

1. **Spotify Web Playback SDK**: Actual audio playback in mixer
2. **Advanced Image ML**: Use TensorFlow/PyTorch for better detection
3. **User Preferences**: Learn from thumbs up/down ratings
4. **Collaborative Playlists**: Share with friends
5. **Mood Analytics**: Track mood patterns over time
6. **Mobile App**: React Native companion app
7. **Real-time Playback**: Actual volume/EQ control during playback

---

## 🐛 Troubleshooting

### **Images not analyzing**
- Check numpy installed: `pip install numpy`
- Verify PIL/Pillow version: `pip install --upgrade Pillow`
- Check image size > 100x100px

### **Playlists not creating**
- Verify Spotify API credentials
- Check user has playlist creation scopes
- Ensure valid genres in Config.MOOD_KEYWORDS

### **DJ mixer not loading**
- Check localStorage has 'current_playlist'
- Verify /api/mood returned tracks
- Check browser console for JS errors

### **Style issues**
- Clear browser cache
- Verify Plus Jakarta Sans font loads
- Check CSS variables in :root

---

## 📞 Support

For issues or questions:
1. Check browser console for errors
2. Check Flask server logs
3. Verify Spotify API credentials
4. Review this documentation
