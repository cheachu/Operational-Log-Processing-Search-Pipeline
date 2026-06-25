import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = os.path.join(BASE_DIR, "data")

# This is the line that was missing or mismatched!
RAW_DATA_PATH = os.path.join(DATA_DIR, "operational_logs.json") 

FAISS_INDEX_DIR = os.path.join(DATA_DIR, "indices")

# Infrastructure Connections
ES_HOST = "http://localhost:9200"
ES_INDEX_NAME = "operational-logs"

# ML / Vector Embedding Model Config
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2" 
FAISS_INDEX_PATH = os.path.join(FAISS_INDEX_DIR, "logs_vector.index")

# Ensure index folder exists
os.makedirs(FAISS_INDEX_DIR, exist_ok=True)