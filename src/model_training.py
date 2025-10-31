import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
import xgboost as xgb
import lightgbm as lgb
from catboost import CatBoostClassifier
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class AdvancedFraudDetectionModel:
    def __init__(self, model_type='ensemble'):
        self.model_type = model_type
        self.scaler = StandardScaler()
        self.model = None
        self.feature_names = None
        
        # Get project root directory
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(self.script_dir)
        
    def load_and_prepare_data(self, filepath='data/upi_transactions_advanced.csv'):
        """Load and prepare data for training"""
        print("📂 Loading dataset...")
        
        # Create full path relative to project root
        full_path = os.path.join(self.project_root, filepath)
        
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Dataset not found at: {full_path}\nPlease run data_generation.py first!")
        
        df = pd.read_csv(full_path)
        
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}")
        
        # Select features
        feature_cols = [
            'amount', 'hour', 'day_of_week', 'is_weekend', 'is_night',
            'user_avg_amount', 'user_std_amount', 'user_txn_count',
            'amount_deviation', 'transaction_type_encoded', 'channel_encoded',
            'location_lat', 'location_lon'
        ]
        
        self.feature_names = feature_cols
        X = df[feature_cols]
        y = df['is_fraud']
        
        print(f"\nFeatures selected: {len(feature_cols)}")
        print(f"Target distribution:\n{y.value_counts()}")
        
        return train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    def build_ensemble_model(self):
        """Build stacking ensemble with multiple algorithms"""
        print("🤖 Building ensemble model...")
        
        # Individual models
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            min_samples_split=10,
            random_state=42,
            n_jobs=-1,
            verbose=0
        )
        
        xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=10,
            learning_rate=0.1,
            random_state=42,
            eval_metric='logloss',
            verbosity=0
        )
        
        lgb_model = lgb.LGBMClassifier(
            n_estimators=100,
            max_depth=10,
            learning_rate=0.1,
            random_state=42,
            verbose=-1
        )
        
        cat_model = CatBoostClassifier(
            iterations=100,
            depth=10,
            learning_rate=0.1,
            random_state=42,
            verbose=0
        )
        
        # Voting ensemble
        self.model = VotingClassifier(
            estimators=[
                ('rf', rf),
                ('xgb', xgb_model),
                ('lgb', lgb_model),
                ('cat', cat_model)
            ],
            voting='soft',
            n_jobs=-1
        )
        
        return self.model
    
    def train(self, X_train, y_train):
        """Train the model"""
        print("🎯 Training model...")
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Train model
        if self.model_type == 'ensemble':
            self.model = self.build_ensemble_model()
        
        self.model.fit(X_train_scaled, y_train)
        print("✅ Training complete!")
        
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        print("\n📊 Evaluating model...")
        
        X_test_scaled = self.scaler.transform(X_test)
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Metrics
        print("\n" + "="*60)
        print("CLASSIFICATION REPORT")
        print("="*60)
        print(classification_report(y_test, y_pred))
        
        print("\nCONFUSION MATRIX")
        cm = confusion_matrix(y_test, y_pred)
        print(cm)
        
        roc_score = roc_auc_score(y_test, y_pred_proba)
        print(f"\nROC-AUC Score: {roc_score:.4f}")
        
        # Plot ROC curve
        self._plot_roc_curve(y_test, y_pred_proba)
        
        # Plot confusion matrix
        self._plot_confusion_matrix(cm)
        
    def _plot_roc_curve(self, y_test, y_pred_proba):
        """Plot ROC curve"""
        fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
        
        plt.figure(figsize=(10, 6))
        plt.plot(fpr, tpr, linewidth=2, label=f'ROC (AUC = {roc_auc_score(y_test, y_pred_proba):.4f})')
        plt.plot([0, 1], [0, 1], 'k--', linewidth=1)
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curve - Fraud Detection Model')
        plt.legend()
        plt.grid(alpha=0.3)
        
        # Save to project root models directory
        save_path = os.path.join(self.project_root, 'models', 'roc_curve.png')
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"📈 ROC curve saved to {save_path}")
        
    def _plot_confusion_matrix(self, cm):
        """Plot confusion matrix"""
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True)
        plt.xlabel('Predicted')
        plt.ylabel('Actual')
        plt.title('Confusion Matrix')
        
        # Save to project root models directory
        save_path = os.path.join(self.project_root, 'models', 'confusion_matrix.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"📊 Confusion matrix saved to {save_path}")
        
    def save_model(self, model_path='models/saved_models/'):
        """Save trained model"""
        print(f"\n💾 Saving model...")
        
        # Create full path
        full_path = os.path.join(self.project_root, model_path)
        os.makedirs(full_path, exist_ok=True)
        
        joblib.dump(self.model, os.path.join(full_path, 'fraud_model_ensemble.pkl'))
        joblib.dump(self.scaler, os.path.join(full_path, 'scaler.pkl'))
        joblib.dump(self.feature_names, os.path.join(full_path, 'feature_names.pkl'))
        
        print(f"✅ Model saved to {full_path}")
        print(f"   - fraud_model_ensemble.pkl")
        print(f"   - scaler.pkl")
        print(f"   - feature_names.pkl")

if __name__ == "__main__":
    print("="*60)
    print("🚀 Advanced UPI Fraud Detection - Model Training")
    print("="*60)
    print()
    
    # Train model
    trainer = AdvancedFraudDetectionModel(model_type='ensemble')
    
    try:
        X_train, X_test, y_train, y_test = trainer.load_and_prepare_data()
        trainer.train(X_train, y_train)
        trainer.evaluate(X_test, y_test)
        trainer.save_model()
        
        print("\n" + "="*60)
        print("✅ Model training complete!")
        print("="*60)
        print("\nNext steps:")
        print("1. python src/model_explainability.py  (Generate SHAP explanations)")
        print("2. python src/api/main.py  (Start API server)")
        print()
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease run: python src/data_generation.py")
        print()
