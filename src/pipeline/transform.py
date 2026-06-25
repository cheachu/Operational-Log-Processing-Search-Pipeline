import pandas as pd

def transform_logs(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cleans and prepares data for Elasticsearch indexing and FAISS vector generation.
    """

    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df['status_code'] = df['status_code'].fillna(-1).astype(int)
    df['response_time_ms'] = df['response_time_ms'].fillna(0).astype(int)
    df['level'] = df['level'].astype('category')
    df['service'] = df['service'].astype('category')
    df['text_for_embedding'] = (
        "Service: " + df['service'].astype(str) + 
        " | Level: " + df['level'].astype(str) + 
        " | Message: " + df['message']
    )
    
    return df