"""
Dataset Generator for ML-Based CAPTCHA Training
Generates synthetic behavioral data for human and bot interactions
"""

import pandas as pd
import numpy as np
import random


def generate_human_behavior(num_samples=500):
    """Generate realistic human behavioral patterns"""
    data = []

    for _ in range(num_samples):
        # Human characteristics: varied, somewhat random, natural pauses
        mouse_move_count = np.random.randint(50, 300)
        mouse_velocity_avg = np.random.uniform(100, 400)  # pixels/sec
        mouse_velocity_std = np.random.uniform(50, 150)

        click_count = np.random.randint(3, 15)
        click_interval_avg = np.random.uniform(0.5, 3.0)  # seconds
        click_interval_std = np.random.uniform(0.2, 1.0)

        keystroke_count = np.random.randint(10, 100)
        keystroke_interval_avg = np.random.uniform(0.1, 0.4)
        keystroke_interval_std = np.random.uniform(0.05, 0.2)

        scroll_count = np.random.randint(5, 30)
        scroll_velocity_avg = np.random.uniform(200, 800)

        focus_change_count = np.random.randint(2, 10)
        time_on_page = np.random.uniform(10, 60)  # seconds

        # Calculated features
        mouse_linearity = np.random.uniform(0.3, 0.7)  # Humans are less linear
        action_timing_entropy = np.random.uniform(0.6, 0.9)  # Higher entropy

        data.append({
            'mouse_move_count': mouse_move_count,
            'mouse_velocity_avg': mouse_velocity_avg,
            'mouse_velocity_std': mouse_velocity_std,
            'click_count': click_count,
            'click_interval_avg': click_interval_avg,
            'click_interval_std': click_interval_std,
            'keystroke_count': keystroke_count,
            'keystroke_interval_avg': keystroke_interval_avg,
            'keystroke_interval_std': keystroke_interval_std,
            'scroll_count': scroll_count,
            'scroll_velocity_avg': scroll_velocity_avg,
            'focus_change_count': focus_change_count,
            'time_on_page': time_on_page,
            'mouse_linearity': mouse_linearity,
            'action_timing_entropy': action_timing_entropy,
            'label': 0  # 0 = Human
        })

    return data


def generate_bot_behavior(num_samples=500):
    """Generate bot-like behavioral patterns"""
    data = []

    for _ in range(num_samples):
        # Bot characteristics: linear, consistent, fast, minimal variance
        mouse_move_count = np.random.randint(0, 50)  # Minimal mouse movement
        mouse_velocity_avg = np.random.uniform(500, 1500)  # Very fast/constant
        mouse_velocity_std = np.random.uniform(0, 30)  # Low variance

        click_count = np.random.randint(1, 5)  # Precise, minimal clicks
        click_interval_avg = np.random.uniform(0.05, 0.3)  # Very consistent
        click_interval_std = np.random.uniform(0, 0.1)  # Almost no variance

        keystroke_count = np.random.randint(0, 30)
        keystroke_interval_avg = np.random.uniform(0.01, 0.1)  # Machine speed
        keystroke_interval_std = np.random.uniform(0, 0.05)

        scroll_count = np.random.randint(0, 10)
        scroll_velocity_avg = np.random.uniform(1000, 3000)  # Instant scrolls

        focus_change_count = np.random.randint(0, 3)
        time_on_page = np.random.uniform(0.5, 5)  # Very quick

        # Calculated features
        mouse_linearity = np.random.uniform(0.8, 1.0)  # Perfectly linear
        action_timing_entropy = np.random.uniform(0.1, 0.4)  # Low entropy

        data.append({
            'mouse_move_count': mouse_move_count,
            'mouse_velocity_avg': mouse_velocity_avg,
            'mouse_velocity_std': mouse_velocity_std,
            'click_count': click_count,
            'click_interval_avg': click_interval_avg,
            'click_interval_std': click_interval_std,
            'keystroke_count': keystroke_count,
            'keystroke_interval_avg': keystroke_interval_avg,
            'keystroke_interval_std': keystroke_interval_std,
            'scroll_count': scroll_count,
            'scroll_velocity_avg': scroll_velocity_avg,
            'focus_change_count': focus_change_count,
            'time_on_page': time_on_page,
            'mouse_linearity': mouse_linearity,
            'action_timing_entropy': action_timing_entropy,
            'label': 1  # 1 = Bot
        })

    return data


def main():
    print("Generating synthetic training dataset...")

    # Generate balanced dataset
    human_data = generate_human_behavior(500)
    bot_data = generate_bot_behavior(500)

    # Combine and shuffle
    all_data = human_data + bot_data
    random.shuffle(all_data)

    # Create DataFrame
    df = pd.DataFrame(all_data)

    # Save to CSV
    df.to_csv('training_data.csv', index=False)

    print(f"Dataset generated: {len(df)} samples")
    print(f"  - Humans: {(df['label'] == 0).sum()}")
    print(f"  - Bots: {(df['label'] == 1).sum()}")
    print("\nFeatures:")
    for col in df.columns:
        if col != 'label':
            print(f"  - {col}")
    print("\nSaved to: training_data.csv")


if __name__ == "__main__":
    main()