import pandas as pd
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from config.settings import ES_HOST, ES_INDEX_NAME
from src.search.embedder import LogEmbedder
from src.search.faiss_client import FaissClient
from src.search.es_client import EsClient 

class PipelineLoader:
    def __init__(self):
        """Initializes storage connections for Elastic and FAISS."""
        # Initialize clients
        self.es_client = EsClient()
        self.es = self.es_client.es
        
        self.es_client.create_index_with_mapping()
        
        self.embedder = LogEmbedder()
        self.faiss_client = FaissClient()

    def _generate_es_actions(self, df: pd.DataFrame):
        """Generates formatting dictionary payloads required by Elasticsearch bulk helper."""
        for idx, row in df.iterrows():
            doc = row.to_dict()
            if 'text_for_embedding' in doc:
                del doc['text_for_embedding']
            
            doc['timestamp'] = row['timestamp'].strftime("%Y-%m-%dT%H:%M:%SZ")

            yield {
                "_index": ES_INDEX_NAME,
                "_id": str(idx),
                "_source": doc
            }

    def load_data(self, df: pd.DataFrame, batch_size: int = 5000):
        """Loads the structured DataFrame into Elasticsearch and FAISS in chunks."""
        total_records = len(df)
        print(f"Starting data load for {total_records} records...")

        # --- BULK INDEX INTO ELASTICSEARCH ---
        print("Indexing documents into Elasticsearch...")
        success_count, errors = bulk(self.es, self._generate_es_actions(df), chunk_size=batch_size)
        print(f"Successfully indexed {success_count} documents into Elasticsearch index '{ES_INDEX_NAME}'.")
        if errors:
            print(f"Encountered errors during ES ingestion: {errors}")

        # --- BATCH EMBED & INDEX INTO FAISS ---
        print("Generating embeddings and indexing into FAISS...")
        for start_idx in range(0, total_records, batch_size):
            end_idx = min(start_idx + batch_size, total_records)
            batch_df = df.iloc[start_idx:end_idx]
            
            texts_to_embed = batch_df['text_for_embedding'].tolist()
            vectors = self.embedder.generate_embeddings(texts_to_embed)
            self.faiss_client.add_vectors(vectors)
            
            print(f"Processed FAISS batch: {start_idx} to {end_idx}")

        print("Data Pipeline loading phase completed successfully!")