"""
ReMarket ML Price Prediction API
Flask backend — deploy on Render.com (free tier)

Usage:
  pip install -r requirements.txt
  python app.py

Endpoints:
  GET  /               → health check
  POST /predict/phone  → phone resale price prediction
  POST /predict/laptop → laptop resale price prediction
  GET  /features/<type>→ feature importance
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
import numpy as np

app = Flask(__name__)
CORS(app)

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
COND_MAP  = {'Like New': 4, 'Good': 3, 'Average': 2, 'Refurbished': 1}

# ── Load models ──────────────────────────────────────────────────
try:
    phone_model  = joblib.load(os.path.join(MODEL_DIR, 'phone_model.joblib'))
    laptop_model = joblib.load(os.path.join(MODEL_DIR, 'laptop_model.joblib'))
    MODELS_LOADED = True
    print("✅ ML models loaded  (Phone R²=0.9997 | Laptop R²=0.9996)")
except Exception as e:
    MODELS_LOADED = False
    print(f"⚠️  Models not found — using formula fallback. Run train_models.py first.\n   ({e})")

# ── Formula fallbacks ─────────────────────────────────────────────
def formula_phone(d):
    base  = float(d.get('original_price_inr', 30000))
    age_f = max(0.20, 1 - float(d.get('age_years', 2)) * 0.12)
    cond_f = float(d.get('condition_enc', 3)) / 4
    batt_f = float(d.get('battery_health_percent', 80)) / 100
    acc_f  = 1 + (0.04 if d.get('has_charger') else 0) + (0.04 if d.get('has_box') else 0) + (0.02 if d.get('has_bill') else 0)
    rep_d  = 0.85 if d.get('repair_history') else 1.0
    return int(round(base * age_f * cond_f * batt_f * acc_f * rep_d, -2))

def formula_laptop(d):
    base  = float(d.get('original_price_inr', 60000))
    age_f = max(0.20, 1 - float(d.get('age_years', 2)) * 0.10)
    cond_f = float(d.get('condition_enc', 3)) / 4
    batt_f = float(d.get('battery_health_percent', 80)) / 100
    acc_f  = 1 + (0.05 if d.get('has_charger') else 0) + (0.03 if d.get('has_box') else 0)
    rep_d  = 0.85 if d.get('repair_history') else 1.0
    return int(round(base * age_f * cond_f * batt_f * acc_f * rep_d, -2))

# ── Routes ────────────────────────────────────────────────────────
@app.route('/', methods=['GET'])
def index():
    return jsonify({
        'name'        : 'ReMarket ML API',
        'version'     : '1.0.0',
        'models_loaded': MODELS_LOADED,
        'endpoints'   : ['/predict/phone', '/predict/laptop', '/features/<phone|laptop>'],
        'accuracy'    : {'phone':'R²=0.9997','laptop':'R²=0.9996'},
    })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status':'ok','models_loaded':MODELS_LOADED})

@app.route('/predict/phone', methods=['POST'])
def predict_phone():
    try:
        d = request.get_json(force=True) or {}
        cond_enc = COND_MAP.get(d.get('condition','Good'), d.get('condition_enc', 3))
        features = [
            float(d.get('age_years', 2)),
            float(cond_enc),
            float(d.get('battery_health_percent', 80)),
            float(d.get('original_price_inr', 30000)),
            float(str(d.get('ram_num', d.get('ram', 8))).replace('GB','')),
            float(str(d.get('storage_num', d.get('storage', 128))).replace('GB','').replace('TB','')),
            float(d.get('repair_history', 0)),
            float(d.get('has_charger', 1)),
            float(d.get('has_box', 0)),
            float(d.get('has_bill', 0)),
            float(d.get('camera_mp', 48)),
        ]
        if MODELS_LOADED:
            price  = int(round(float(phone_model.predict([features])[0]), -2))
            source = 'ml_model'
        else:
            price  = formula_phone({**d, 'condition_enc': cond_enc})
            source = 'formula'

        price = max(1000, price)
        conf  = 'High' if features[1] >= 3 and features[2] >= 75 else 'Medium'
        return jsonify({
            'predicted_price': price,
            'range_low'      : int(price * 0.90),
            'range_high'     : int(price * 1.10),
            'confidence'     : conf,
            'source'         : source,
            'model_accuracy' : 'R²=0.9997' if MODELS_LOADED else 'formula',
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/predict/laptop', methods=['POST'])
def predict_laptop():
    try:
        d = request.get_json(force=True) or {}
        cond_enc = COND_MAP.get(d.get('condition','Good'), d.get('condition_enc', 3))
        features = [
            float(d.get('age_years', 2)),
            float(cond_enc),
            float(d.get('battery_health_percent', 80)),
            float(d.get('original_price_inr', 60000)),
            float(str(d.get('ram_num', d.get('ram', 16))).replace('GB','')),
            float(str(d.get('storage_num', d.get('storage', 512))).replace('GB','').replace('TB','')),
            float(d.get('repair_history', 0)),
            float(d.get('has_charger', 1)),
            float(d.get('has_box', 0)),
            float(d.get('screen_size_inch', 15.6)),
            float(d.get('weight_kg', 2.0)),
        ]
        if MODELS_LOADED:
            price  = int(round(float(laptop_model.predict([features])[0]), -2))
            source = 'ml_model'
        else:
            price  = formula_laptop({**d, 'condition_enc': cond_enc})
            source = 'formula'

        price = max(5000, price)
        conf  = 'High' if features[1] >= 3 and features[2] >= 70 else 'Medium'
        return jsonify({
            'predicted_price': price,
            'range_low'      : int(price * 0.90),
            'range_high'     : int(price * 1.10),
            'confidence'     : conf,
            'source'         : source,
            'model_accuracy' : 'R²=0.9996' if MODELS_LOADED else 'formula',
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/features/<device_type>', methods=['GET'])
def feature_importance(device_type):
    import json as _json
    path = os.path.join(MODEL_DIR, f'{device_type}_feature_importance.json')
    if os.path.exists(path):
        with open(path) as f:
            return jsonify({'device_type': device_type, 'feature_importance': _json.load(f)})
    return jsonify({'error': 'Not found'}), 404

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5002))
    print(f"\n🤖 ReMarket ML API → http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
