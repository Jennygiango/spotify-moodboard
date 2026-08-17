"""
Location Detector: AI-powered image analysis to detect surroundings
and recommend music based on the detected context.

This module uses computer vision to classify images and map them to
music contexts (home, work, gym, commute, spa, out).
"""

import io
from PIL import Image
from typing import Dict, Tuple
import base64


class LocationDetector:
    """
    Analyzes images to detect user's surroundings and recommend music context.
    Uses visual features to classify the environment.
    """
    
    # Context mappings based on visual features
    CONTEXT_RULES = {
        'home': {
            'keywords': ['couch', 'sofa', 'bed', 'bedroom', 'living room', 'kitchen', 'apartment', 'house', 'indoors', 'comfortable'],
            'colors': ['warm', 'soft', 'dim', 'earth tones'],
            'confidence_boost': 0.2
        },
        'work': {
            'keywords': ['desk', 'office', 'computer', 'chair', 'meeting', 'conference', 'workspace', 'monitor', 'keyboard'],
            'colors': ['neutral', 'professional', 'bright'],
            'confidence_boost': 0.2
        },
        'gym': {
            'keywords': ['treadmill', 'weights', 'dumbbells', 'barbell', 'gym', 'exercise', 'fitness', 'equipment', 'muscular'],
            'colors': ['energetic', 'bright', 'red', 'black'],
            'confidence_boost': 0.25
        },
        'commute': {
            'keywords': ['car', 'train', 'bus', 'subway', 'road', 'highway', 'vehicle', 'transportation', 'driving', 'commute'],
            'colors': ['metallic', 'urban', 'grey'],
            'confidence_boost': 0.2
        },
        'spa': {
            'keywords': ['spa', 'candle', 'flowers', 'water', 'massage', 'relax', 'wellness', 'zen', 'peaceful', 'calm'],
            'colors': ['soft', 'pastel', 'warm', 'blue', 'white'],
            'confidence_boost': 0.25
        },
        'out': {
            'keywords': ['street', 'outdoor', 'nature', 'park', 'sky', 'people', 'crowd', 'city', 'beach', 'outside', 'ground'],
            'colors': ['vibrant', 'natural', 'varied'],
            'confidence_boost': 0.15
        }
    }
    
    # Music recommendations for each context
    MUSIC_RECOMMENDATIONS = {
        'home': {
            'description': 'Cozy home setting detected - playing relaxing, ambient music',
            'mood_keywords': ['chill', 'relaxed', 'ambient', 'acoustic'],
            'energy_level': 'low'
        },
        'work': {
            'description': 'Work environment detected - playing focus-friendly, instrumental music',
            'mood_keywords': ['focus', 'productivity', 'instrumental', 'upbeat'],
            'energy_level': 'medium'
        },
        'gym': {
            'description': 'Fitness location detected - playing energetic, high-intensity music',
            'mood_keywords': ['energetic', 'pump', 'intense', 'high-energy'],
            'energy_level': 'high'
        },
        'commute': {
            'description': 'On the move detected - playing upbeat, driving music',
            'mood_keywords': ['driving', 'road trip', 'upbeat', 'pop'],
            'energy_level': 'medium-high'
        },
        'spa': {
            'description': 'Relaxation environment detected - playing calming, meditative music',
            'mood_keywords': ['calm', 'relaxation', 'meditation', 'lofi'],
            'energy_level': 'very-low'
        },
        'out': {
            'description': 'Social/outdoor setting detected - playing party, upbeat music',
            'mood_keywords': ['party', 'dance', 'club', 'upbeat'],
            'energy_level': 'high'
        }
    }

    def __init__(self):
        """Initialize the location detector."""
        self.brightness_threshold = 100  # For dim vs bright lighting
        self.saturation_threshold = 50   # For vibrant vs muted colors

    def analyze_image(self, image_file) -> Dict:
        """
        Analyze an image and detect the user's surroundings.
        
        Args:
            image_file: A file-like object containing image data
            
        Returns:
            Dictionary containing:
                - detected_context: The detected environment type
                - confidence: Confidence score (0-1)
                - description: Human-readable description
                - music_keywords: Suggested music keywords
                - debug_info: Analysis details (for development)
        """
        try:
            # Load and validate image
            image = Image.open(image_file)
            image = image.convert('RGB')
            
            # Validate image size
            if image.size[0] < 100 or image.size[1] < 100:
                return {
                    'error': 'Image too small. Please use a larger image (at least 100x100px).'
                }
            
            # Analyze visual features
            brightness = self._analyze_brightness(image)
            saturation = self._analyze_saturation(image)
            color_distribution = self._analyze_colors(image)
            edge_density = self._analyze_edges(image)
            
            # Detect context based on features
            detected_context, confidence, debug_info = self._classify_context(
                brightness=brightness,
                saturation=saturation,
                color_distribution=color_distribution,
                edge_density=edge_density
            )
            
            # Get music recommendation
            music_rec = self.MUSIC_RECOMMENDATIONS.get(detected_context, {})
            
            return {
                'detected_context': detected_context,
                'confidence': confidence,
                'description': music_rec.get('description', 'Music recommended based on your surroundings'),
                'music_keywords': music_rec.get('mood_keywords', []),
                'energy_level': music_rec.get('energy_level', 'medium'),
                'debug_info': debug_info
            }
            
        except Exception as e:
            return {
                'error': f'Failed to analyze image: {str(e)}'
            }
    
    def _analyze_brightness(self, image: Image.Image) -> float:
        """
        Calculate average brightness of the image.
        Range: 0 (very dark) to 255 (very bright)
        """
        import numpy as np
        
        img_array = np.array(image, dtype=np.float32)
        brightness = np.mean(img_array)
        return brightness / 255.0  # Normalize to 0-1
    
    def _analyze_saturation(self, image: Image.Image) -> float:
        """
        Calculate average color saturation.
        Range: 0 (grayscale) to 1 (highly saturated)
        """
        import numpy as np
        from colorsys import rgb_to_hsv
        
        img_array = np.array(image, dtype=np.float32) / 255.0
        
        # Convert to HSV
        saturation_values = []
        for pixel in img_array.reshape(-1, 3):
            h, s, v = rgb_to_hsv(pixel[0], pixel[1], pixel[2])
            saturation_values.append(s)
        
        return np.mean(saturation_values)
    
    def _analyze_colors(self, image: Image.Image) -> Dict[str, float]:
        """
        Analyze color distribution in the image.
        Returns dominant color categories.
        """
        import numpy as np
        
        img_array = np.array(image, dtype=np.float32)
        
        # Analyze color channels
        red_avg = np.mean(img_array[:, :, 0])
        green_avg = np.mean(img_array[:, :, 1])
        blue_avg = np.mean(img_array[:, :, 2])
        
        # Determine color characteristics
        colors = {
            'warm': max(0, (red_avg - blue_avg) / 255.0),
            'cool': max(0, (blue_avg - red_avg) / 255.0),
            'bright': red_avg + green_avg + blue_avg > 600,
            'natural': abs(red_avg - green_avg) < 50 and abs(green_avg - blue_avg) < 50,
            'vibrant': np.std([red_avg, green_avg, blue_avg]) > 40
        }
        
        return colors
    
    def _analyze_edges(self, image: Image.Image) -> float:
        """
        Detect edge density (higher in complex/cluttered environments).
        Range: 0 (smooth, simple) to 1 (complex, detailed)
        """
        import numpy as np
        from PIL import ImageFilter
        
        # Convert to grayscale for edge detection
        gray = image.convert('L')
        
        # Apply Sobel-like edge detection using PIL
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_array = np.array(edges)
        
        # Calculate edge density (percentage of edge pixels)
        edge_density = np.mean(edge_array > 50) if edge_array.size > 0 else 0
        
        return edge_density
    
    def _classify_context(self, brightness: float, saturation: float, 
                         color_distribution: Dict, edge_density: float) -> Tuple[str, float, Dict]:
        """
        Classify the context based on visual features.
        
        Returns:
            Tuple of (detected_context, confidence_score, debug_info)
        """
        scores = {}
        
        # Score each context based on visual features
        for context, rules in self.CONTEXT_RULES.items():
            score = 0.0
            
            # Lighting analysis
            if context == 'home':
                # Homes tend to have warmer, dimmer lighting
                score += (1 - brightness) * 0.2 if brightness < 0.6 else 0
                score += color_distribution.get('warm', 0) * 0.15
            
            elif context == 'work':
                # Offices tend to be bright and neutral-toned
                score += brightness * 0.2 if brightness > 0.5 else 0
                score += color_distribution.get('natural', 0) * 0.15
                score += edge_density * 0.1 if edge_density > 0.3 else 0
            
            elif context == 'gym':
                # Gyms are bright with clear equipment edges
                score += brightness * 0.2 if brightness > 0.6 else 0
                score += edge_density * 0.2 if edge_density > 0.4 else 0
                score += color_distribution.get('vibrant', 0) * 0.15
            
            elif context == 'commute':
                # Vehicles show metallic/gray tones and window patterns
                score += edge_density * 0.15 if edge_density > 0.3 else 0
                score += saturation * 0.1 if saturation < 0.5 else 0
            
            elif context == 'spa':
                # Spas have soft, warm, calming colors
                score += color_distribution.get('warm', 0) * 0.2
                score += (1 - saturation) * 0.15 if saturation < 0.5 else 0
                score += (1 - brightness) * 0.1 if brightness < 0.7 else 0
            
            elif context == 'out':
                # Outdoor spaces have varied colors and high brightness
                score += brightness * 0.15 if brightness > 0.5 else 0
                score += color_distribution.get('vibrant', 0) * 0.2
            
            scores[context] = max(0, min(1, score))
        
        # Find top match
        detected_context = max(scores, key=scores.get)
        confidence = scores[detected_context]
        
        # Add confidence boost for strong indicators
        if confidence > 0.3:
            confidence = min(1.0, confidence + self.CONTEXT_RULES[detected_context]['confidence_boost'] * 0.3)
        
        # If confidence is too low, default to 'out'
        if confidence < 0.2:
            detected_context = 'out'
            confidence = 0.3
        
        debug_info = {
            'brightness': round(brightness, 2),
            'saturation': round(saturation, 2),
            'edge_density': round(edge_density, 2),
            'color_analysis': color_distribution,
            'all_scores': {k: round(v, 2) for k, v in scores.items()}
        }
        
        return detected_context, confidence, debug_info
