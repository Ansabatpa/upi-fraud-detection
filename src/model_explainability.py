import shap
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import warnings
warnings.filterwarnings('ignore')

class ModelExplainer:
    def __init__(self):
        print("📦 Loading model for explainability...")
        
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(script_dir)
        model_path = os.path.join(self.project_root, 'models', 'saved_models')
        
        model_file = os.path.join(model_path, 'fraud_model_ensemble.pkl')
        if not os.path.exists(model_file):
            raise FileNotFoundError(f"Model not found at: {model_file}")
        
        self.model = joblib.load(model_file)
        self.scaler = joblib.load(os.path.join(model_path, 'scaler.pkl'))
        feature_names_loaded = joblib.load(os.path.join(model_path, 'feature_names.pkl'))
        
        # Ensure feature_names is a list
        if isinstance(feature_names_loaded, np.ndarray):
            self.feature_names = feature_names_loaded.tolist()
        else:
            self.feature_names = list(feature_names_loaded)
        
        print("✅ Model loaded successfully!")
        
    def explain_prediction(self, transaction_data):
        """Explain a single prediction using SHAP"""
        print("\n🔍 Generating explanation...")
        
        X = pd.DataFrame([transaction_data], columns=self.feature_names)
        X_scaled = self.scaler.transform(X)
        
        prediction = self.model.predict(X_scaled)[0]
        probability = self.model.predict_proba(X_scaled)[0]
        
        print(f"\n🎯 Prediction: {'🚨 FRAUD' if prediction == 1 else '✅ LEGITIMATE'}")
        print(f"   Fraud Probability: {probability[1]*100:.2f}%")
        
        print("\n📊 Computing SHAP values...")
        explainer = shap.TreeExplainer(self.model.estimators_[0][1])
        shap_values = explainer.shap_values(X_scaled)
        
        # Extract SHAP values for fraud class and flatten
        if isinstance(shap_values, list):
            shap_values_fraud = np.array(shap_values[1]).flatten()
        else:
            shap_values_fraud = np.array(shap_values).flatten()
        
        # Ensure we have the right number of values
        if len(shap_values_fraud) != len(self.feature_names):
            shap_values_fraud = shap_values_fraud[:len(self.feature_names)]
        
        # Create feature importance list
        feature_importance_list = []
        for feature, shap_val in zip(self.feature_names, shap_values_fraud):
            feature_importance_list.append({
                'feature': feature,
                'shap_value': float(shap_val),
                'abs_shap': abs(float(shap_val))
            })
        
        # Sort by absolute SHAP value
        feature_importance_list.sort(key=lambda x: x['abs_shap'], reverse=True)
        top_10 = feature_importance_list[:10]
        
        # Create plot
        plt.figure(figsize=(10, 6))
        features = [item['feature'] for item in top_10]
        shap_vals = [item['shap_value'] for item in top_10]
        colors = ['#ff6b6b' if v > 0 else '#4ecdc4' for v in shap_vals]
        
        plt.barh(features, shap_vals, color=colors)
        plt.xlabel('SHAP Value (impact on prediction)')
        plt.title(f'Top 10 Feature Contributions\n{"FRAUD" if prediction == 1 else "LEGITIMATE"} - {probability[prediction]*100:.1f}% confidence')
        plt.axvline(x=0, color='black', linestyle='-', linewidth=0.5)
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        
        save_path = os.path.join(self.project_root, 'models', 'explainability', 'shap_explanation.png')
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✅ SHAP explanation saved to: {save_path}")
        
        # Return sorted importance
        sorted_importance = [(item['feature'], item['shap_value']) for item in feature_importance_list]
        
        return sorted_importance, prediction, probability
    
    def generate_global_explanations(self, X_sample):
        """Generate global feature importance"""
        print("\n🌍 Generating global explanations...")
        
        X_scaled = self.scaler.transform(X_sample)
        explainer = shap.TreeExplainer(self.model.estimators_[0][1])
        shap_values = explainer.shap_values(X_scaled)
        
        if isinstance(shap_values, list):
            shap_values_plot = shap_values[1]
        else:
            shap_values_plot = shap_values
        
        # Calculate mean absolute SHAP values - ensure 1D
        mean_shap = np.abs(shap_values_plot).mean(axis=0)
        
        # Flatten if needed
        if len(mean_shap.shape) > 1:
            mean_shap = mean_shap.flatten()
        
        # Ensure we have the right length
        if len(mean_shap) != len(self.feature_names):
            mean_shap = mean_shap[:len(self.feature_names)]
        
        # Create sorted list
        feature_importance_list = []
        for i, feature in enumerate(self.feature_names):
            feature_importance_list.append({
                'feature': feature,
                'importance': float(mean_shap[i])
            })
        
        feature_importance_list.sort(key=lambda x: x['importance'])
        
        plt.figure(figsize=(10, 8))
        features = [item['feature'] for item in feature_importance_list]
        importances = [item['importance'] for item in feature_importance_list]
        
        plt.barh(features, importances, color='#667eea')
        plt.xlabel('Mean |SHAP Value|')
        plt.title('Global Feature Importance (across 1000 samples)')
        plt.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        
        save_path = os.path.join(self.project_root, 'models', 'explainability', 'shap_summary.png')
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"✅ Global SHAP summary saved to: {save_path}")

if __name__ == "__main__":
    print("="*60)
    print("🔍 Model Explainability - SHAP Analysis")
    print("="*60)
    print()
    
    try:
        explainer = ModelExplainer()
        
        print("\n📋 Example #1: High-Risk Transaction")
        suspicious = {
            'amount': 75000, 'hour': 23, 'day_of_week': 6, 'is_weekend': 1, 'is_night': 1,
            'user_avg_amount': 5000, 'user_std_amount': 2000, 'user_txn_count': 150,
            'amount_deviation': 35, 'transaction_type_encoded': 1, 'channel_encoded': 0,
            'location_lat': 28.6139, 'location_lon': 77.2090
        }
        
        importance, pred, prob = explainer.explain_prediction(suspicious)
        
        print("\n🎯 Top 5 Contributing Features:")
        for i, (feature, value) in enumerate(importance[:5], 1):
            direction = "↑ increases" if value > 0 else "↓ decreases"
            print(f"  {i}. {feature:25s}: {value:+.4f} ({direction} fraud risk)")
        
        print("\n" + "="*60)
        print("\n📋 Example #2: Low-Risk Transaction")
        normal = {
            'amount': 2500, 'hour': 14, 'day_of_week': 2, 'is_weekend': 0, 'is_night': 0,
            'user_avg_amount': 3000, 'user_std_amount': 1000, 'user_txn_count': 200,
            'amount_deviation': 0.5, 'transaction_type_encoded': 0, 'channel_encoded': 1,
            'location_lat': 28.6139, 'location_lon': 77.2090
        }
        
        importance2, pred2, prob2 = explainer.explain_prediction(normal)
        
        print("\n🎯 Top 5 Contributing Features:")
        for i, (feature, value) in enumerate(importance2[:5], 1):
            direction = "↑ increases" if value > 0 else "↓ decreases"
            print(f"  {i}. {feature:25s}: {value:+.4f} ({direction} fraud risk)")
        
        print("\n" + "="*60)
        print("\n📊 Generating Global Feature Importance...")
        
        data_path = os.path.join(explainer.project_root, 'data', 'upi_transactions_advanced.csv')
        if os.path.exists(data_path):
            df_sample = pd.read_csv(data_path, nrows=1000)
            X_sample = df_sample[explainer.feature_names]
            explainer.generate_global_explanations(X_sample)
        else:
            print("⚠️  Dataset not found - skipping global analysis")
        
        print("\n" + "="*60)
        print("✅ Explainability Analysis Complete!")
        print("="*60)
        print("\n📁 Generated files:")
        print("  • models/explainability/shap_explanation.png")
        print("  • models/explainability/shap_summary.png")
        print("\n🚀 Next step: python src/api/main.py (Start API server)")
        print()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
