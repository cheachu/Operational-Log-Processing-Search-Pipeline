import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import RAW_DATA_PATH
from src.pipeline.extractor import load_json_logs
from src.pipeline.transform import transform_logs
from src.pipeline.loader import PipelineLoader

def run_pipeline():
    print("=== STARTING OPERATIONAL LOG PIPELINE ===")
    
    # 1. Extraction
    raw_df = load_json_logs(RAW_DATA_PATH)
    
    # 2. Transformation
    print("Transforming unstructured log fields via Pandas...")
    clean_df = transform_logs(raw_df)
    
    # 3. Loading
    loader = PipelineLoader()
    loader.load_data(clean_df)

    print("=== PIPELINE RUN EXECUTED SUCCESSFULLY ===")

if __name__ == "__main__":
    run_pipeline()