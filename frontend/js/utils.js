/**
 * Utils.js - Shared utility functions for MoodWave
 */

/**
 * Session management utilities
 */
const SessionManager = {
    /**
     * Check if user needs mood check-in (hasn't checked in for 1 hour)
     */
    shouldShowMoodCheckIn() {
        const lastCheckIn = localStorage.getItem('last_mood_checkin');
        if (!lastCheckIn) return true;
        
        const lastCheckInTime = parseInt(lastCheckIn);
        const currentTime = Date.now();
        const oneHour = 60 * 60 * 1000;
        
        return (currentTime - lastCheckInTime) > oneHour;
    },
    
    /**
     * Record mood check-in time
     */
    recordMoodCheckIn() {
        localStorage.setItem('last_mood_checkin', Date.now().toString());
    },
    
    /**
     * Check if user has completed onboarding
     */
    hasCompletedOnboarding() {
        return !!localStorage.getItem('user_genres');
    },
    
    /**
     * Clear all session data
     */
    clearSession() {
        localStorage.removeItem('current_playlist');
        localStorage.removeItem('selected_mood');
        localStorage.removeItem('detected_context');
        localStorage.removeItem('detection_confidence');
    }
};

/**
 * Formatting utilities
 */
const Formatter = {
    /**
     * Format milliseconds to MM:SS
     */
    formatDuration(ms) {
        const totalSeconds = Math.floor(ms / 1000);
        const minutes = Math.floor(totalSeconds / 60);
        const seconds = totalSeconds % 60;
        return `${minutes}:${seconds.toString().padStart(2, '0')}`;
    },
    
    /**
     * Format large numbers (1000 -> 1K)
     */
    formatNumber(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    },
    
    /**
     * Capitalize first letter
     */
    capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    },
    
    /**
     * Format artist names from array
     */
    formatArtists(artists) {
        if (Array.isArray(artists)) {
            return artists.map(a => a.name || a).join(', ');
        }
        return artists || 'Unknown Artist';
    }
};

/**
 * API utilities
 */
const API = {
    /**
     * Make authenticated API call
     */
    async call(endpoint, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json'
            }
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        try {
            const response = await fetch(endpoint, options);
            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'API request failed');
            }
            
            return result;
        } catch (error) {
            console.error(`API Error (${endpoint}):`, error);
            throw error;
        }
    },
    
    /**
     * Get current playlist
     */
    getPlaylist() {
        const stored = localStorage.getItem('current_playlist');
        return stored ? JSON.parse(stored) : null;
    },
    
    /**
     * Get current mood/context
     */
    getCurrentMood() {
        return localStorage.getItem('selected_mood') || 'home';
    },
    
    /**
     * Get detected context from image analysis
     */
    getDetectedContext() {
        return localStorage.getItem('detected_context') || null;
    }
};

/**
 * Theme utilities
 */
const Theme = {
    /**
     * Get CSS variable value
     */
    getCSSVar(varName) {
        return getComputedStyle(document.documentElement)
            .getPropertyValue(`--${varName}`)
            .trim();
    },
    
    /**
     * Apply theme animation
     */
    animate(element, animationClass, duration = 600) {
        element.classList.add(animationClass);
        
        setTimeout(() => {
            element.classList.remove(animationClass);
        }, duration);
    }
};

/**
 * Validation utilities
 */
const Validator = {
    /**
     * Validate Spotify URI
     */
    isValidSpotifyURI(uri) {
        return /^spotify:track:[a-zA-Z0-9]+$/.test(uri);
    },
    
    /**
     * Validate playlist name
     */
    isValidPlaylistName(name) {
        return name && name.length > 0 && name.length <= 256;
    },
    
    /**
     * Validate image file
     */
    isValidImageFile(file) {
        const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
        const maxSize = 5 * 1024 * 1024;
        
        return validTypes.includes(file.type) && file.size <= maxSize;
    }
};

/**
 * Debug utilities
 */
const Debug = {
    /**
     * Log with timestamp
     */
    log(message, data = null) {
        const timestamp = new Date().toLocaleTimeString();
        console.log(`[${timestamp}] ${message}`, data || '');
    },
    
    /**
     * Log error with timestamp
     */
    error(message, error = null) {
        const timestamp = new Date().toLocaleTimeString();
        console.error(`[${timestamp}] ERROR: ${message}`, error || '');
    },
    
    /**
     * Performance timing
     */
    time(label) {
        console.time(label);
    },
    
    timeEnd(label) {
        console.timeEnd(label);
    }
};

/**
 * Initialize utilities on page load
 */
document.addEventListener('DOMContentLoaded', function() {
    Debug.log('MoodWave utilities loaded');
    
    // Check if user needs mood check-in
    const isMoodPage = window.location.pathname === '/mood';
    if (!isMoodPage && SessionManager.shouldShowMoodCheckIn()) {
        console.info('Mood check-in reminder: User may want to check in again');
    }
});
