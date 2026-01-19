"""
Feature Extraction Engine
Converts raw behavioral data into ML features
"""

import numpy as np
from scipy.stats import entropy


class BehaviorFeatureExtractor:
    """Extract features from raw behavioral data"""

    def __init__(self):
        self.feature_names = [
            'mouse_move_count',
            'mouse_velocity_avg',
            'mouse_velocity_std',
            'click_count',
            'click_interval_avg',
            'click_interval_std',
            'keystroke_count',
            'keystroke_interval_avg',
            'keystroke_interval_std',
            'scroll_count',
            'scroll_velocity_avg',
            'focus_change_count',
            'time_on_page',
            'mouse_linearity',
            'action_timing_entropy'
        ]

    def extract_features(self, data):
        """
        Extract features from raw behavioral data

        Args:
            data (dict): Raw behavioral metrics from frontend

        Returns:
            np.array: Feature vector for ML model
        """
        features = {}

        # Mouse movement features
        mouse_moves = data.get('mouseMoves', [])
        features['mouse_move_count'] = len(mouse_moves)

        if len(mouse_moves) > 1:
            velocities = self._calculate_velocities(mouse_moves)
            features['mouse_velocity_avg'] = np.mean(velocities) if velocities else 0
            features['mouse_velocity_std'] = np.std(velocities) if velocities else 0
            features['mouse_linearity'] = self._calculate_linearity(mouse_moves)
        else:
            features['mouse_velocity_avg'] = 0
            features['mouse_velocity_std'] = 0
            features['mouse_linearity'] = 1.0  # Perfectly linear (suspicious)

        # Click features
        clicks = data.get('clicks', [])
        features['click_count'] = len(clicks)

        if len(clicks) > 1:
            click_intervals = self._calculate_intervals(clicks)
            features['click_interval_avg'] = np.mean(click_intervals)
            features['click_interval_std'] = np.std(click_intervals)
        else:
            features['click_interval_avg'] = 0
            features['click_interval_std'] = 0

        # Keystroke features
        keystrokes = data.get('keystrokes', [])
        features['keystroke_count'] = len(keystrokes)

        if len(keystrokes) > 1:
            key_intervals = self._calculate_intervals(keystrokes)
            features['keystroke_interval_avg'] = np.mean(key_intervals)
            features['keystroke_interval_std'] = np.std(key_intervals)
        else:
            features['keystroke_interval_avg'] = 0
            features['keystroke_interval_std'] = 0

        # Scroll features
        scrolls = data.get('scrolls', [])
        features['scroll_count'] = len(scrolls)

        if len(scrolls) > 1:
            scroll_velocities = [abs(s.get('deltaY', 0)) for s in scrolls]
            features['scroll_velocity_avg'] = np.mean(scroll_velocities)
        else:
            features['scroll_velocity_avg'] = 0

        # Focus/blur features
        features['focus_change_count'] = data.get('focusChangeCount', 0)

        # Time features
        features['time_on_page'] = data.get('timeOnPage', 0) / 1000.0  # Convert to seconds

        # Action timing entropy (measure of randomness)
        all_events = clicks + keystrokes + scrolls
        features['action_timing_entropy'] = self._calculate_timing_entropy(all_events)

        # Convert to ordered array
        feature_vector = [features.get(name, 0) for name in self.feature_names]

        return np.array(feature_vector).reshape(1, -1)

    def _calculate_velocities(self, moves):
        """Calculate mouse movement velocities"""
        velocities = []
        for i in range(1, len(moves)):
            dx = moves[i]['x'] - moves[i - 1]['x']
            dy = moves[i]['y'] - moves[i - 1]['y']
            dt = (moves[i]['timestamp'] - moves[i - 1]['timestamp']) / 1000.0  # to seconds

            if dt > 0:
                distance = np.sqrt(dx ** 2 + dy ** 2)
                velocity = distance / dt
                velocities.append(velocity)

        return velocities

    def _calculate_linearity(self, moves):
        """
        Calculate mouse movement linearity
        0 = completely random, 1 = perfectly linear (bot-like)
        """
        if len(moves) < 3:
            return 1.0

        # Calculate total path length vs straight-line distance
        path_length = 0
        for i in range(1, len(moves)):
            dx = moves[i]['x'] - moves[i - 1]['x']
            dy = moves[i]['y'] - moves[i - 1]['y']
            path_length += np.sqrt(dx ** 2 + dy ** 2)

        # Straight-line distance from start to end
        dx_total = moves[-1]['x'] - moves[0]['x']
        dy_total = moves[-1]['y'] - moves[0]['y']
        straight_distance = np.sqrt(dx_total ** 2 + dy_total ** 2)

        if path_length == 0:
            return 1.0

        linearity = straight_distance / path_length
        return linearity

    def _calculate_intervals(self, events):
        """Calculate time intervals between events"""
        intervals = []
        for i in range(1, len(events)):
            dt = (events[i]['timestamp'] - events[i - 1]['timestamp']) / 1000.0
            intervals.append(dt)
        return intervals

    def _calculate_timing_entropy(self, events):
        """
        Calculate entropy of action timing
        Higher entropy = more randomness (human-like)
        """
        if len(events) < 2:
            return 0.0

        # Sort events by timestamp
        sorted_events = sorted(events, key=lambda x: x.get('timestamp', 0))

        # Calculate intervals
        intervals = []
        for i in range(1, len(sorted_events)):
            dt = sorted_events[i].get('timestamp', 0) - sorted_events[i - 1].get('timestamp', 0)
            intervals.append(dt)

        if not intervals:
            return 0.0

        # Bin intervals into histogram
        hist, _ = np.histogram(intervals, bins=10)

        # Calculate entropy
        hist = hist + 1e-10  # Avoid log(0)
        return entropy(hist)

    def validate_data(self, data):
        """Validate incoming data structure"""
        required_fields = ['mouseMoves', 'clicks', 'keystrokes', 'scrolls', 'timeOnPage']

        for field in required_fields:
            if field not in data:
                return False, f"Missing required field: {field}"

        return True, "Valid"