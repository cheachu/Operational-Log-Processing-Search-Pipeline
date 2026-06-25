import pandas as pd
import os

def load_json_logs(file_path: str) -> pd.DataFrame:

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Log file not found at {file_path}. Run generate_logs.py first.")
    
    df = pd.read_json(file_path, lines=True)
    return df