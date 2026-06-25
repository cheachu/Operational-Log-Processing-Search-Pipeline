from elasticsearch import Elasticsearch
from config.settings import ES_HOST, ES_INDEX_NAME

class EsClient:
    def __init__(self):
        """Initializes the low-level Elasticsearch client connection."""
        self.es = Elasticsearch(ES_HOST)

    def create_index_with_mapping(self):
        """
        Creates the Elasticsearch index with optimized schema mappings.
        If the index already exists, it skips creation.
        """

        mapping = {
            "mappings": {
                "properties": {
                    "timestamp":        {"type": "date", "format": "strict_date_optional_time||epoch_millis"},
                    "request_id":       {"type": "keyword"},
                    "user_id":          {"type": "integer"},
                    "level":            {"type": "keyword"}, # Keyword type enables exact matches & Kibana metrics
                    "service":          {"type": "keyword"}, # Keyword type enables exact matches & Kibana metrics
                    "client_ip":        {"type": "ip"},      # IP type allows subnet searching (e.g., 192.168.1.*)
                    "status_code":      {"type": "short"},   # Short integer uses less space than standard long integers
                    "response_time_ms": {"type": "integer"}, # Numeric type for metric mathematical calculations
                    "message":          {"type": "text", "analyzer": "standard"} # Text type enables BM25 tokenized keyword search
                }
            }
        }

        if self.es.indices.exists(index=ES_INDEX_NAME):
            print(f"Index '{ES_INDEX_NAME}' already exists. Skipping explicit schema initialization.")
        else:
            print(f"Creating index '{ES_INDEX_NAME}' with custom production mappings...")
            self.es.indices.create(index=ES_INDEX_NAME, body=mapping)
            print(f"Index '{ES_INDEX_NAME}' created successfully.")

    def keyword_search(self, query_text: str, top_k: int = 5) -> list[dict]:
        """
        Performs a classic text-based search (BM25) against the 'message' field.
        """
        search_query = {
            "query": {
                "match": {
                    "message": query_text
                }
            },
            "size": top_k
        }
        
        response = self.es.search(index=ES_INDEX_NAME, body=search_query)
        
        results = []
        for hit in response['hits']['hits']:
            results.append({
                "id": hit["_id"],
                "score": hit["_score"],
                "source": hit["_source"]
            })
        return results