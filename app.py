import streamlit as st
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder

# ---------------------------
# Load Logs Function
# ---------------------------
def load_logs(uploaded_file):
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            return pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith(".log"):
            try:
                return pd.read_csv(uploaded_file, sep="\t", engine="python", on_bad_lines="skip")
            except:
                return pd.read_csv(uploaded_file, sep=",", engine="python", on_bad_lines="skip")
    return pd.DataFrame()

# ---------------------------
# Summarize Logs Function
# ---------------------------
def summarize_logs(logs):
    summary = {
        "Total Logs": len(logs),
        "Unique Users": logs['user'].nunique() if 'user' in logs.columns else 0,
        "Error Count": (logs['level'] == "ERROR").sum() if 'level' in logs.columns else 0,
        "Warning Count": (logs['level'] == "WARNING").sum() if 'level' in logs.columns else 0,
        "Success Count": (logs['level'] == "INFO").sum() if 'level' in logs.columns else 0,
        "Top 5 Event Codes": logs['event'].value_counts().head(5).to_dict() if 'event' in logs.columns else {}
    }
    return summary

# ---------------------------
# Detect Anomalies Function
# ---------------------------
def detect_anomalies(logs):
    if all(col in logs.columns for col in ['event', 'user', 'src_ip']):
        features = logs[['event', 'user', 'src_ip']].copy()
        for col in features.columns:
            if features[col].dtype == 'object':
                le = LabelEncoder()
                features[col] = le.fit_transform(features[col].astype(str))
        model = IsolationForest(contamination=0.05, random_state=42)
        preds = model.fit_predict(features)
        logs = logs.copy()
        logs['anomaly_flag'] = preds
        anomalies = logs[logs['anomaly_flag'] == -1]
        return anomalies
    return pd.DataFrame()

# ---------------------------
# Streamlit UI
# ---------------------------
st.title("🔒 GenAI-Based Cloud Security Log Analyzer")

uploaded_file = st.file_uploader("Upload Security Log (CSV or LOG)", type=["csv", "log"])

logs = load_logs(uploaded_file)

# Raw Logs
st.subheader("📜 Raw Logs")
if not logs.empty:
    st.write(logs.head(50))
else:
    st.warning("No logs available to display. Please upload a file.")

# Anomaly Detection
st.subheader("🚨 Anomaly Detection")
if not logs.empty:
    anomalies = detect_anomalies(logs)
    if not anomalies.empty:
        st.write(anomalies)
    else:
        st.info("No anomalies detected.")
else:
    st.info("Upload logs to run anomaly detection.")

# AI Summary
st.subheader("🧠 AI Summary")
if not logs.empty:
    summary = summarize_logs(logs)

    # Metrics Cards
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Logs", summary["Total Logs"])
    col2.metric("Unique Users", summary["Unique Users"])
    col3.metric("Warnings", summary["Warning Count"])

    col4, col5 = st.columns(2)
    col4.metric("Errors", summary["Error Count"])
    col5.metric("Success", summary["Success Count"])

    # Top Event Codes
    st.subheader("📊 Top Event Codes")
    if summary["Top 5 Event Codes"]:
        st.bar_chart(pd.Series(summary["Top 5 Event Codes"]))
    else:
        st.info("No event codes available.")

    # AI Insights
    st.subheader("🤖 AI Insights")
    if 'event' in logs.columns:
        st.write(f"Most frequent event: {logs['event'].mode()[0]} "
                 f"with {logs['event'].value_counts().max()} occurrences.")
    if 'user' in logs.columns and logs['user'].nunique() > 0:
        st.write(f"Most active user: {logs['user'].mode()[0]}")
else:
    st.info("Upload logs to generate summary.")
