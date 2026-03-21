"""
ReMarket ML Training Script
Run once to train and save models: python train_models.py
"""
import pandas as pd
import numpy as np
import joblib
import json
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import LabelEncoder

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
MODEL_DIR = os.path.dirname(__file__)

COND_MAP = {'Like New': 4, 'Good': 3, 'Average': 2, 'Refurbished': 1}

def parse_gb(val):
    try:
        return int(str(val).replace('GB','').replace('TB','').strip().split()[0])
    except:
        return 0

def train_phone_model(csv_path):
    print("\n📱 Training Phone Price Prediction Model...")
    df = pd.read_csv(csv_path)
    df['ram_num']     = df['ram'].apply(parse_gb)
    df['storage_num'] = df['storage'].apply(parse_gb)
    df['condition_enc'] = df['condition'].map(COND_MAP)

    features = [
        'age_years','condition_enc','battery_health_percent','original_price_inr',
        'ram_num','storage_num','repair_history','has_charger','has_box','has_bill','camera_mp'
    ]
    X = df[features].fillna(0)
    y = df['expected_resale_price_inr']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=150, random_state=42, n_jobs=-1, max_depth=20)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    r2  = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    print(f"   R² Score : {r2:.4f}")
    print(f"   MAE      : ₹{mae:,.0f}")

    # Save
    joblib.dump(model, os.path.join(MODEL_DIR, 'phone_model.joblib'))
    print(f"   Model saved to phone_model.joblib")

    fi = dict(sorted(zip(features, model.feature_importances_.tolist()), key=lambda x: -x[1]))
    with open(os.path.join(MODEL_DIR, 'phone_feature_importance.json'), 'w') as f:
        json.dump(fi, f, indent=2)
    print("   Feature importance saved")
    return model, features

def train_laptop_model(csv_path):
    print("\n💻 Training Laptop Price Prediction Model...")
    df = pd.read_csv(csv_path)
    df['ram_num']     = df['ram'].apply(parse_gb)
    df['storage_num'] = df['storage'].apply(parse_gb)
    df['condition_enc'] = df['condition'].map(COND_MAP)

    features = [
        'age_years','condition_enc','battery_health_percent','original_price_inr',
        'ram_num','storage_num','repair_history','has_charger','has_box',
        'screen_size_inch','weight_kg'
    ]
    X = df[features].fillna(0)
    y = df['expected_resale_price_inr']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=150, random_state=42, n_jobs=-1, max_depth=20)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    r2  = r2_score(y_test, preds)
    mae = mean_absolute_error(y_test, preds)
    print(f"   R² Score : {r2:.4f}")
    print(f"   MAE      : ₹{mae:,.0f}")

    joblib.dump(model, os.path.join(MODEL_DIR, 'laptop_model.joblib'))
    print(f"   Model saved to laptop_model.joblib")

    fi = dict(sorted(zip(features, model.feature_importances_.tolist()), key=lambda x: -x[1]))
    with open(os.path.join(MODEL_DIR, 'laptop_feature_importance.json'), 'w') as f:
        json.dump(fi, f, indent=2)
    print("   Feature importance saved")
    return model, features

if __name__ == '__main__':
    base = os.path.join(os.path.dirname(__file__), '..')
    phone_csv  = os.path.join(base, 'data', 'used_phones_ml_dataset_5000.csv')
    laptop_csv = os.path.join(base, 'data', 'used_laptops_ml_dataset_5000.csv')

    if not os.path.exists(phone_csv):
        phone_csv = os.path.join(base, 'client', 'src', 'data', 'used_phones.json')
        print("⚠️  CSV not found. Place the original CSV files in /data/ folder.")
    else:
        train_phone_model(phone_csv)
        train_laptop_model(laptop_csv)
        print("\n✅ Both models trained and saved successfully!")
        print("   Now run: python app.py")
