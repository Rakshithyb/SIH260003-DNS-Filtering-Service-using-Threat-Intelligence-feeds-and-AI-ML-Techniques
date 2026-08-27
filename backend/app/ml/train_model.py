import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, precision_score, recall_score, f1_score
import joblib
import json
import logging

# We import from ml_engine but we must ensure sys.path is correct when running as script
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from app.services.ml_engine import extract_features

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
METRICS_PATH = os.path.join(os.path.dirname(__file__), "metrics.json")

def load_data():
    benign_path = os.path.join(DATA_DIR, "tranco.csv")
    malicious_path = os.path.join(DATA_DIR, "urlhaus.csv")
    
    if not os.path.exists(benign_path) or not os.path.exists(malicious_path):
        raise FileNotFoundError(
            "Please download tranco.csv and urlhaus.csv to the app/ml/data/ directory. "
            "See README.md for instructions."
        )
        
    logger.info("Loading datasets...")
    # Assuming CSVs have no header and the domain is the second column for Tranco, and URL for urlhaus
    # For a real implementation, we'd want proper parsing. Here's a simplified approach:
    
    benign_domains = []
    with open(benign_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            parts = line.strip().split(',')
            if len(parts) >= 2:
                benign_domains.append(parts[1])
            if len(benign_domains) > 10000: # Limit for speed
                break
                
    malicious_domains = []
    with open(malicious_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if not line.startswith('#'):
                parts = line.strip().split(',')
                if len(parts) > 2:
                    url = parts[2]
                    try:
                        domain = url.split("//")[-1].split("/")[0].split(":")[0]
                        malicious_domains.append(domain)
                    except:
                        pass
            if len(malicious_domains) > 10000:
                break
                
    # Extract features
    logger.info(f"Extracting features for {len(benign_domains)} benign and {len(malicious_domains)} malicious domains...")
    
    X = []
    y = []
    
    for d in benign_domains:
        try:
            feats = extract_features(d)
            X.append(feats["ml_features"])
            y.append(0) # Benign
        except: pass
        
    for d in malicious_domains:
        try:
            feats = extract_features(d)
            X.append(feats["ml_features"])
            y.append(1) # Malicious
        except: pass
        
    return X, y

def train():
    try:
        X, y = load_data()
        
        logger.info("Splitting data...")
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        logger.info("Training Random Forest Classifier...")
        clf = RandomForestClassifier(n_estimators=100, random_state=42)
        clf.fit(X_train, y_train)
        
        logger.info("Evaluating model...")
        y_pred = clf.predict(X_test)
        
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        print("\n" + "="*40)
        print("ML MODEL EVALUATION RESULTS")
        print("="*40)
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1 Score:  {f1:.4f}")
        print("="*40 + "\n")
        
        # Save metrics
        with open(METRICS_PATH, 'w') as f:
            json.dump({
                "precision": precision,
                "recall": recall,
                "f1": f1
            }, f)
            
        logger.info(f"Saving model to {MODEL_PATH}...")
        joblib.dump(clf, MODEL_PATH)
        logger.info("Training complete.")
        
    except Exception as e:
        logger.error(f"Training failed: {e}")

if __name__ == "__main__":
    train()
