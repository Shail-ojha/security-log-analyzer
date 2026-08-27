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





