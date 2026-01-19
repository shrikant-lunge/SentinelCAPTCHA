"""
Flask Backend API for ML-Based CAPTCHA System
Handles behavior analysis and bot detection
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
from backend.feature_extractor import BehaviorFeatureExtractor
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Load trained ML model
MODEL_PATH = 'ml_model.pkl'
model_data = None
extractor = BehaviorFeatureExtractor()


def load_model():
    """Load the trained ML model"""
    global model_data
    try:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, 'rb') as f:
                model_data = pickle.load(f)
            print("✓ ML model loaded successfully")
            return True
        else:
            print(f"✗ Model file not found: {MODEL_PATH}")
            print("  Run ml_training/train_model.py first!")
            return False
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return False


# Rule-based heuristics for additional validation
class RuleBasedDetector:
    """Rule-based bot detection logic"""

    @staticmethod
    def check_suspicious_patterns(data, features):
        """
        Apply rule-based checks for obvious bot behavior
        Returns: (is_suspicious, reason, confidence_penalty)
        """
        flags = []

        # Rule 1: Too fast completion (< 2 seconds)
        if data.get('timeOnPage', 0) < 2000:
            flags.append(("Extremely fast completion", 0.3))

        # Rule 2: No mouse movement
        if len(data.get('mouseMoves', [])) < 5:
            flags.append(("Minimal mouse movement", 0.2))

        # Rule 3: Perfect click timing (too consistent)
        clicks = data.get('clicks', [])
        if len(clicks) > 2:
            intervals = []
            for i in range(1, len(clicks)):
                dt = clicks[i]['timestamp'] - clicks[i - 1]['timestamp']
                intervals.append(dt)

            if intervals and np.std(intervals) < 10:  # Less than 10ms variance
                flags.append(("Robotic click timing", 0.25))

        # Rule 4: Straight-line mouse movement (too linear)
        mouse_linearity = features[0][13]  # Index of mouse_linearity
        if mouse_linearity > 0.95 and len(data.get('mouseMoves', [])) > 10:
            flags.append(("Perfectly linear mouse movement", 0.2))

        # Rule 5: Superhuman typing speed
        keystrokes = data.get('keystrokes', [])
        if len(keystrokes) > 5:
            intervals = []
            for i in range(1, len(keystrokes)):
                dt = keystrokes[i]['timestamp'] - keystrokes[i - 1]['timestamp']
                intervals.append(dt)

            if intervals and np.mean(intervals) < 50:  # < 50ms per keystroke
                flags.append(("Superhuman typing speed", 0.3))

        if flags:
            reasons = [f[0] for f in flags]
            total_penalty = sum([f[1] for f in flags])
            return True, reasons, min(total_penalty, 0.9)

        return False, [], 0.0


@app.route('/api/verify', methods=['POST'])
def verify_behavior():
    """
    Main endpoint for behavior verification
    Accepts behavioral data and returns bot/human verdict
    """
    try:
        # Get JSON data
        data = request.get_json()

        if not data:
            return jsonify({
                'error': 'No data provided',
                'success': False
            }), 400

        # Validate data structure
        is_valid, message = extractor.validate_data(data)
        if not is_valid:
            return jsonify({
                'error': f'Invalid data: {message}',
                'success': False
            }), 400

        # Extract features
        features = extractor.extract_features(data)

        # Apply rule-based detection first
        rule_detector = RuleBasedDetector()
        is_suspicious, reasons, confidence_penalty = rule_detector.check_suspicious_patterns(data, features)

        # ML Model prediction
        if model_data:
            scaler = model_data['scaler']
            model = model_data['model']

            # Scale features
            features_scaled = scaler.transform(features)

            # Predict
            prediction = model.predict(features_scaled)[0]
            prediction_proba = model.predict_proba(features_scaled)[0]

            # Confidence score (probability of being human)
            human_confidence = prediction_proba[0]
            bot_confidence = prediction_proba[1]

            # Adjust confidence based on rules
            if is_suspicious:
                bot_confidence = min(bot_confidence + confidence_penalty, 1.0)
                human_confidence = max(human_confidence - confidence_penalty, 0.0)

            # Final decision
            is_bot = bot_confidence > 0.5

            response = {
                'success': True,
                'isBot': bool(is_bot),
                'isHuman': not is_bot,
                'confidence': float(bot_confidence if is_bot else human_confidence),
                'details': {
                    'ml_prediction': 'bot' if prediction == 1 else 'human',
                    'ml_confidence': {
                        'human': float(prediction_proba[0]),
                        'bot': float(prediction_proba[1])
                    },
                    'rule_based_flags': reasons if is_suspicious else [],
                    'metrics_summary': {
                        'mouse_moves': len(data.get('mouseMoves', [])),
                        'clicks': len(data.get('clicks', [])),
                        'keystrokes': len(data.get('keystrokes', [])),
                        'time_spent': data.get('timeOnPage', 0) / 1000.0
                    }
                }
            }

        else:
            # Fallback to rule-based only
            response = {
                'success': True,
                'isBot': is_suspicious,
                'isHuman': not is_suspicious,
                'confidence': 0.7 if is_suspicious else 0.6,
                'details': {
                    'ml_prediction': 'unavailable',
                    'rule_based_flags': reasons,
                    'note': 'ML model not loaded, using rule-based detection only'
                }
            }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}',
            'success': False
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'ml_model_loaded': model_data is not None,
        'version': '1.0.0'
    }), 200


@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'service': 'ML-Based CAPTCHA API',
        'version': '1.0.0',
        'endpoints': {
            '/api/verify': 'POST - Verify behavioral data',
            '/api/health': 'GET - Health check'
        }
    }), 200


if __name__ == '__main__':
    print("=" * 60)
    print("Starting ML-Based CAPTCHA Backend Server")
    print("=" * 60)

    # Load ML model
    load_model()

    print("\nServer Configuration:")
    print("  - Host: 0.0.0.0")
    print("  - Port: 5000")
    print("  - Debug: True")
    print("\nEndpoints:")
    print("  - POST /api/verify    - Behavior verification")
    print("  - GET  /api/health    - Health check")
    print("\n" + "=" * 60)

    # Start Flask server
    app.run(host='0.0.0.0', port=5000, debug=True)