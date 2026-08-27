
import pandas as pd
import os

def load_logs(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    if os.path.getsize(path) == 0:
        raise ValueError("Log file is empty")

    if path.endswith(".csv"):
        return pd.read_csv(path)
    elif path.endswith(".log"):
        try:
            return pd.read_csv(path, sep="\t", engine="python", on_bad_lines="skip")
        except:
            return pd.read_csv(path, sep=",", engine="python", on_bad_lines="skip")
    else:
        raise ValueError("Unsupported file format")
