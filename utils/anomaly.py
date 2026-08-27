from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder

def detect_anomalies(logs):
    # Step 1: Select relevant features
    if all(col in logs.columns for col in ['event_code', 'user_id']):
        features = logs[['event_code', 'user_id']].copy()
    else:
        raise ValueError("Required columns 'event_code' and 'user_id' not found in logs")

    # Step 2: Encode categorical values into numeric
    for col in features.columns:
        if features[col].dtype == 'object':
            le = LabelEncoder()
            features[col] = le.fit_transform(features[col].astype(str))

    # Step 3: Train IsolationForest
    model = IsolationForest(contamination=0.05, random_state=42)
    preds = model.fit_predict(features)

    # Step 4: Add anomaly flag to logs
    logs = logs.copy()
    logs['anomaly_flag'] = preds

    # Step 5: Extract anomalies
    anomalies = logs[logs['anomaly_flag'] == -1]

    return anomalies

