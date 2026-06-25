from fastapi import APIRouter, HTTPException
from src.api.schemas.search_schema import SearchRequest, SearchResponse, LogResult
from src.search.es_client import EsClient
from src.search.faiss_client import FaissClient
from src.search.embedder import LogEmbedder

router = APIRouter(prefix="/search", tags=["Search"])

# Initialize our search utilities
es_client = EsClient()
faiss_client = FaissClient()
embedder = LogEmbedder()

@router.post("/keyword", response_model=SearchResponse)
def keyword_search_endpoint(payload: SearchRequest):
    """Classic keyword search across log messages."""
    try:
        es_results = es_client.keyword_search(query_text=payload.query, top_k=payload.top_k)
        
        results = [
            LogResult(id=res["id"], score=res["score"], data=res["source"])
            for res in es_results
        ]
        return SearchResponse(query=payload.query, search_type="keyword", results=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/semantic", response_model=SearchResponse)
def semantic_search_endpoint(payload: SearchRequest):
    """Semantic vector search to find log anomalies by context and meaning."""
    try:
        # 1. Convert user's plain-text query into a vector embedding
        query_vector = embedder.generate_embeddings([payload.query])[0]
        
        # 2. Query FAISS to find the closest vector row IDs
        distances, indices = faiss_client.search_vectors(query_vector, top_k=payload.top_k)
        
        # 3. Pull the full rich document details from Elasticsearch using those IDs
        results = []
        for doc_id, dist in zip(indices, distances):
            if doc_id == -1:  # FAISS returns -1 if there aren't enough items indexed
                continue
                
            # Fetch document directly from Elastic by ID
            try:
                es_doc = es_client.es.get(index="operational-logs", id=str(doc_id))
                results.append(
                    LogResult(
                        id=str(doc_id),
                        score=float(dist), # L2 distance (lower means closer match)
                        data=es_doc["_source"]
                    )
                )
            except Exception:
                # Skip if a specific document ID wasn't found in Elastic
                continue
                
        return SearchResponse(query=payload.query, search_type="semantic", results=results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))