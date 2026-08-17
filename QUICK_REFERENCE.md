# MoodWave - Quick Reference Guide

## 🎯 What Each File Does

### Frontend Files

**`templates/base.html`** 
- Parent template for all pages
- Provides: header, navigation, footer
- When to modify: Change navigation, add global elements

**`frontend/styles.css`**
- All styling: dark theme, animations, layouts
- 1200+ lines of CSS variables, components, responsiveness
- When to modify: Change colors, layouts, animations
- **TIP**: Use CSS variables in `:root` for global changes

**`templates/mood.html`**
- Mood selection page with image upload
- Shows 6 mood cards + drag-drop image area
- When to modify: Change mood cards, update text
- Depends on: base.html, styles.css, location.js

**`templates/dj.html`**
- DJ mixer with playlist + controls
- Playlist preview (top 10) + full track list
- Mixer panel on right side
- When to modify: Change layout, add controls
- Depends on: base.html, styles.css, dj.js

**`frontend/js/location.js`**
- Handles image upload + sends to backend
- Calls `/api/detect-location`
- Shows detection results
- When to modify: Change image handling, validation

**`frontend/js/dj.js`**
- Mixer controls (volume, EQ, playback mode)
- Playlist interactions (select track, preview)
- Save/Remix functions
- When to modify: Add mixer features, change save logic

**`frontend/js/utils.js`**
- Shared utilities (session, formatting, API, validation)
- Used by all pages
- When to modify: Add common functions

---

### Backend Files

**`backend/location_detector.py`**
- Image analysis engine
- Key method: `analyze_image(file)`
- Analyzes: brightness, saturation, colors, edges
- Returns: detected context + confidence score
- When to modify: Improve detection accuracy

**`backend/server.py`**
- Flask app with all routes
- New endpoints for: detect-location, remix, save, preview, session
- When to modify: Add endpoints, change response format

**`backend/playlist_logic.py`**
- Playlist generation logic
- Key method: `search_and_filter_tracks()`
- When to modify: Change track search algorithm

**`backend/requirements.txt`**
- Python dependencies
- Added: numpy (for image analysis)
- When to modify: Add Python packages

---

## 🔄 How Data Flows

### **User Flow 1: Direct Mood Selection**
```
User clicks mood card
  → selectMood(mood) in mood.html
  → fetch /api/mood
  → Backend creates playlist
  → Store in localStorage
  → Redirect to /dj
  → initializeDJ() loads from localStorage
```

### **User Flow 2: Image-Based Detection**
```
User uploads image
  → handleImageUpload() in location.js
  → analyzeImage(file)
  → fetch /api/detect-location
  → Backend LocationDetector.analyze_image()
  → Return detected context
  → Auto-create playlist
  → Redirect to /dj
```

### **User Flow 3: Remix Playlist**
```
User clicks Remix
  → remixPlaylist() in dj.js
  → fetch /api/remix-playlist
  → Backend searches new tracks
  → Update localStorage
  → Render new tracks
```

---

## 🎨 Layout Hierarchy

```
body (dark background)
├── header (sticky navbar)
│   └── nav (home, check-in, dj-mixer, logout)
├── main (content area)
│   └── section
│       └── content (mood cards, dj mixer, etc)
└── footer (branding)
```

---

## 📝 When Files Need to Be Modified

| Change | File(s) | Line Range |
|--------|---------|-----------|
| Add/remove mood categories | `config.py` MOOD_KEYWORDS + `mood.html` grid | config.py + mood.html |
| Change color scheme | `styles.css` :root variables | lines 1-55 |
| Change font | `styles.css` @import | line 8 |
| Modify navigation | `base.html` + `styles.css` | base.html 15-30 + styles.css 100-150 |
| Change mood card layout | `styles.css` .mood-grid + mood.html | styles.css 700-750 + mood.html 16 |
| Change DJ mixer layout | `styles.css` .dj-container + dj.html | styles.css 1050-1150 + dj.html 8-40 |
| Add mixer control | `dj.html` + `dj.js` + `styles.css` | All three |
| Improve image detection | `location_detector.py` | _classify_context() method |
| Change track count (20) | `server.py`, `playlist_logic.py`, `dj.html` | Multiple |
| Change save modes | `server.py` /api/save-playlist | save-playlist endpoint |

---

## 💡 Key Design Decisions

**Why localStorage instead of sessions?**
- Playlists data is large (20 tracks with metadata)
- Client-side storage reduces server memory
- Allows offline preview before saving

**Why separate location_detector.py?**
- Can be tested independently
- Can be replaced with ML models later
- Clean separation of concerns

**Why dark theme as primary?**
- DJ/music apps typically use dark UI
- Less eye strain during long sessions
- Holographic aesthetic fits music theme

**Why 20 tracks?**
- Balance between variety and not overwhelming
- Allows 10-track preview
- Common playlist size recommendation

**Why 1-hour check-in reminder?**
- Users might leave browser open
- Ensures fresh context for new sessions
- Optional (can be disabled)

---

## 🔧 Common Tasks

### Add a new mood category
1. Add to `config.py` MOOD_KEYWORDS
2. Add card to `templates/mood.html` mood-grid
3. Update location_detector.py CONTEXT_RULES

### Change master color
1. Edit `frontend/styles.css` line ~7
   ```css
   --accent-indigo: #NEW_COLOR;  /* Change this */
   ```

### Add mixer control (e.g., Pan/Balance)
1. Add HTML in `templates/dj.html` mixer-section
2. Add slider input
3. Add handler in `frontend/js/dj.js`
4. Add CSS styling in `frontend/styles.css`

### Improve image detection
1. Edit `backend/location_detector.py`
2. Modify `_classify_context()` method
3. Add new analysis methods if needed
4. Test with various images

---

## 🐛 Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| Images not uploading | File too large or wrong type | Check file < 5MB, is image |
| Location detection fails | numpy not installed | `pip install numpy` |
| DJ mixer shows empty | localStorage not set | Create playlist via mood first |
| Colors look wrong | CSS cache | Clear browser cache, hard refresh |
| Navigation missing | base.html not extends | Verify `{% extends "base.html" %}` |
| Styles not applying | Stylesheet not linked | Check `<link rel="stylesheet" href=...>` |

---

## 🚀 Performance Tips

1. **Image upload**: Compress large images before sending
2. **Playlists**: 20 tracks is optimal (not too many)
3. **API calls**: Debounce mixer control changes
4. **CSS**: Use CSS variables for dynamic theming
5. **JS**: Minimize rerendering of track lists

---

## 📱 Mobile Considerations

- Breakpoint 768px switches to single-column layout
- Touch-friendly buttons (min 44px)
- Scrollable track list on small screens
- Responsive image upload area
- Mobile-optimized navigation

---

## 🔐 Security Checklist

- [x] All API endpoints check `session['access_token']`
- [x] Images not stored (deleted after analysis)
- [x] User ID required for playlist creation
- [x] Spotify API credentials in .env
- [x] CORS/CSRF not needed (same-origin requests)

---

## 📚 File Size Reference

| File | Size | Purpose |
|------|------|---------|
| styles.css | ~20KB | All styling |
| location_detector.py | ~8KB | Image analysis |
| server.py | ~15KB | Backend routes |
| dj.html | ~6KB | DJ interface |
| mood.html | ~5KB | Mood selection |

---

## 🎯 Testing Checklist

- [ ] Login with Spotify
- [ ] Complete onboarding
- [ ] Select mood → playlist created
- [ ] Upload image → detection works
- [ ] Preview shows top 10 tracks
- [ ] Remix generates new tracks
- [ ] Save to existing works
- [ ] Save as new works
- [ ] Mobile layout responsive
- [ ] Dark theme visible
- [ ] Navigation works
- [ ] Logout clears session

---

## 🆘 Debugging Tips

**Check browser console** for JS errors:
- Right-click → Inspect → Console tab
- Look for red error messages

**Check Flask server logs** for backend errors:
- Terminal where server is running
- Look for error stack traces

**Check network tab** for API issues:
- Inspect → Network tab
- Look at API responses

**localStorage for playlist data**:
- Inspect → Application → localStorage
- Look for `current_playlist` key

---

## 📖 Full Documentation

For detailed information:
1. See `IMPLEMENTATION_GUIDE.md` for architectural details
2. See `CHANGELOG.md` for complete file listing
3. See code comments in Python/JS files
4. See CSS comments for styling details

---

## 🎉 Summary

**What Works:**
- ✅ User authentication
- ✅ Mood-based playlist creation
- ✅ Image-based context detection
- ✅ DJ mixer interface
- ✅ Playlist remix
- ✅ Playlist save (2 modes)
- ✅ Dark holographic UI
- ✅ Session management
- ✅ Mobile responsiveness

**Integration Points:**
- Spotify API (via spotify.py)
- Flask backend (via server.py)
- Frontend JS (via location.js, dj.js, utils.js)
- Image analysis (via location_detector.py)

**Ready for:**
- Testing with friends (5 users max in dev mode)
- Deployment
- Feature enhancements
- User feedback
