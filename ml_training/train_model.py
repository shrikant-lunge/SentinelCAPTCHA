"""
Machine Learning Model Trainer for Bot Detection
Uses Random Forest Classifier with feature importance analysis
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import pickle
import matplotlib.pyplot as plt
import seaborn as sns


def load_and_prepare_data(filepath='training_data.csv'):
    """Load and prepare training data"""
    print("Loading training data...")
    df = pd.read_csv(filepath)

    # Separate features and labels
    X = df.drop('label', axis=1)
    y = df['label']

    print(f"Dataset shape: {X.shape}")
    print(f"Class distribution:\n{y.value_counts()}")

    return X, y


def train_model(X, y):
    """Train Random Forest classifier"""
    print("\nSplitting data (80% train, 20% test)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Feature scaling
    print("Scaling features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Train Random Forest
    print("\nTraining Random Forest Classifier...")
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight='balanced'  # Handle any imbalance
    )

    model.fit(X_train_scaled, y_train)

    # Cross-validation
    print("\nPerforming 5-fold cross-validation...")
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5)
    print(f"CV Scores: {cv_scores}")
    print(f"Mean CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

    # Evaluate on test set
    print("\nEvaluating on test set...")
    y_pred = model.predict(X_test_scaled)

    print(f"\nTest Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Human', 'Bot']))

    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(cm)
    print(f"  True Negatives (Human correctly): {cm[0][0]}")
    print(f"  False Positives (Human as Bot): {cm[0][1]}")
    print(f"  False Negatives (Bot as Human): {cm[1][0]}")
    print(f"  True Positives (Bot correctly): {cm[1][1]}")

    # Feature importance
    print("\nTop 10 Feature Importances:")
    feature_importance = pd.DataFrame({
        'feature': X.columns,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print(feature_importance.head(10))

    return model, scaler, feature_importance


def save_model(model, scaler, filepath='../backend/ml_model.pkl'):
    """Save trained model and scaler"""
    print(f"\nSaving model to {filepath}...")
    with open(filepath, 'wb') as f:
        pickle.dump({'model': model, 'scaler': scaler}, f)
    print("Model saved successfully!")


def visualize_importance(feature_importance, top_n=10):
    """Visualize feature importance"""
    plt.figure(figsize=(10, 6))
    top_features = feature_importance.head(top_n)

    sns.barplot(x='importance', y='feature', data=top_features, palette='viridis')
    plt.title('Top 10 Feature Importances for Bot Detection')
    plt.xlabel('Importance Score')
    plt.ylabel('Feature')
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300)
    print("\nFeature importance plot saved: feature_importance.png")


def main():
    print("=" * 60)
    print("ML-Based CAPTCHA: Model Training Pipeline")
    print("=" * 60)

    # Load data
    X, y = load_and_prepare_data()

    # Train model
    model, scaler, feature_importance = train_model(X, y)

    # Save model
    save_model(model, scaler)

    # Visualize (optional)
    try:
        visualize_importance(feature_importance)
    except Exception as e:
        print(f"Visualization skipped: {e}")

    print("\n" + "=" * 60)
    print("Training Complete!")
    print("=" * 60)
    print("\nModel ready for deployment in backend/ml_model.pkl")


if __name__ == "__main__":
    main()