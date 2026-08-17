/**
 * Location.js - Image upload and location detection handling
 * Manages image uploads, sends to backend for analysis, and displays results
 */

// Initialize location detector on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeLocationDetector();
});

function initializeLocationDetector() {
    const uploadArea = document.getElementById('uploadArea');
    const imageInput = document.getElementById('imageInput');
    
    if (!uploadArea || !imageInput) return;
    
    // Click to upload
    uploadArea.addEventListener('click', () => imageInput.click());
    
    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.background = 'rgba(99, 102, 241, 0.2)';
        uploadArea.style.borderColor = 'var(--accent-indigo)';
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.background = 'rgba(99, 102, 241, 0.05)';
        uploadArea.style.borderColor = 'var(--border-color)';
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.background = 'rgba(99, 102, 241, 0.05)';
        uploadArea.style.borderColor = 'var(--border-color)';
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            if (file.type.startsWith('image/')) {
                handleImageUpload(file);
            } else {
                showError('Please upload an image file');
            }
        }
    });
    
    // File input change
    imageInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleImageUpload(e.target.files[0]);
        }
    });
}

/**
 * Handle image upload and preview
 */
function handleImageUpload(file) {
    // Validate file size (max 5MB)
    const maxSize = 5 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('Image must be smaller than 5MB');
        return;
    }
    
    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        const imagePreview = document.getElementById('imagePreview');
        imagePreview.src = e.target.result;
        document.getElementById('imagePreviewContainer').style.display = 'block';
        
        // Analyze the image
        analyzeImage(file);
    };
    
    reader.onerror = () => {
        showError('Failed to read image file');
    };
    
    reader.readAsDataURL(file);
}

/**
 * Send image to backend for analysis
 */
async function analyzeImage(file) {
    const formData = new FormData();
    formData.append('image', file);
    
    showLoading('🔍 Analyzing your surroundings...');
    
    try {
        const response = await fetch('/api/detect-location', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        hideLoading();
        
        if (data.error) {
            showError(data.error);
        } else {
            displayDetectionResult(data);
            localStorage.setItem('detected_context', data.detected_context);
            localStorage.setItem('detection_confidence', data.confidence);
            
            // Auto-create playlist after a short delay
            setTimeout(() => {
                createPlaylistFromDetection(data);
            }, 1500);
        }
    } catch (err) {
        hideLoading();
        showError('Failed to analyze image: ' + err.message);
    }
}

/**
 * Display detection result to user
 */
function displayDetectionResult(data) {
    const resultDiv = document.getElementById('detectionResult');
    const confidencePercent = Math.round(data.confidence * 100);
    
    resultDiv.innerHTML = `
        <div style="margin-top: 1.5rem; padding: 1.5rem; background: rgba(0, 255, 136, 0.1); border: 1px solid var(--accent-green); border-radius: 0.5rem;">
            <h4 style="color: var(--accent-green); margin-bottom: 1rem; font-size: 1.1rem;">
                ✓ Detected: <strong>${capitalizeContext(data.detected_context)}</strong>
            </h4>
            <p style="color: var(--text-secondary); margin-bottom: 1rem;">
                Confidence: ${confidencePercent}%
            </p>
            <p style="color: var(--text-secondary); font-size: 0.9rem; margin-bottom: 1rem;">
                ${data.description}
            </p>
            <div style="background: rgba(99, 102, 241, 0.1); padding: 1rem; border-radius: 0.4rem; font-size: 0.85rem;">
                <p style="color: var(--text-tertiary); margin-bottom: 0.5rem;"><strong>Music Keywords:</strong></p>
                <div style="display: flex; gap: 0.5rem; flex-wrap: wrap;">
                    ${(data.music_keywords || []).map(keyword => `
                        <span style="background: var(--accent-indigo); color: var(--bg-dark); padding: 0.25rem 0.75rem; border-radius: 1rem; font-size: 0.8rem;">
                            ${keyword}
                        </span>
                    `).join('')}
                </div>
            </div>
        </div>
    `;
    
    resultDiv.style.display = 'block';
}

/**
 * Create playlist based on detected context
 */
async function createPlaylistFromDetection(detectionData) {
    showLoading(`🎵 Creating playlist for ${capitalizeContext(detectionData.detected_context)}...`);
    
    try {
        const response = await fetch('/api/mood', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                mood: detectionData.detected_context,
                detected_from_image: true,
                confidence: detectionData.confidence
            })
        });
        
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
        } else {
            localStorage.setItem('current_playlist', JSON.stringify(data));
            localStorage.setItem('selected_mood', detectionData.detected_context);
            
            // Redirect to DJ mixer
            setTimeout(() => {
                window.location.href = '/dj';
            }, 500);
        }
    } catch (err) {
        hideLoading();
        showError('Failed to create playlist: ' + err.message);
    }
}

/**
 * Utility: Capitalize context string
 */
function capitalizeContext(context) {
    return context.charAt(0).toUpperCase() + context.slice(1);
}

/**
 * Show loading state
 */
function showLoading(text = 'Processing...') {
    const loadingState = document.getElementById('loadingState');
    if (loadingState) {
        document.getElementById('loadingText').textContent = text;
        loadingState.style.display = 'block';
        document.getElementById('errorState').style.display = 'none';
    }
}

/**
 * Hide loading state
 */
function hideLoading() {
    const loadingState = document.getElementById('loadingState');
    if (loadingState) {
        loadingState.style.display = 'none';
    }
}

/**
 * Show error message
 */
function showError(message) {
    const errorState = document.getElementById('errorState');
    if (errorState) {
        document.getElementById('errorText').textContent = message;
        errorState.style.display = 'block';
        document.getElementById('loadingState').style.display = 'none';
    }
}
