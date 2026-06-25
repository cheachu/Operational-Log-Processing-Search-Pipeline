import faiss
import os
import numpy as np
from config.settings import FAISS_INDEX_PATH

class FaissClient:
    def __init__(self, dimension: int = 384):
        """
        Manages the local FAISS index file.
        """
        self.dimension = dimension
        self.index = None
        self.load_or_create_index()

    def load_or_create_index(self):
        """Loads index from disk if it exists, otherwise initializes a new IndexFlatL2."""
        if os.path.exists(FAISS_INDEX_PATH):
            print(f"Loading existing FAISS index from {FAISS_INDEX_PATH}...")
            self.index = faiss.read_index(FAISS_INDEX_PATH)
        else:
            print("Creating a new FAISS IndexFlatL2 instance...")
            self.index = faiss.IndexFlatL2(self.dimension)

    def add_vectors(self, embeddings: np.ndarray):
        """Adds vectorized embeddings to the index and flushes them to disk."""
        if embeddings.shape[1] != self.dimension:
            raise ValueError(f"Vector dimension mismatch. Expected {self.dimension}, got {embeddings.shape[1]}")
        
        self.index.add(embeddings)
        faiss.write_index(self.index, FAISS_INDEX_PATH)
        print(f"Successfully added {embeddings.shape[0]} vectors to FAISS. Total size: {self.index.ntotal}")

    def search_vectors(self, query_vector: np.ndarray, top_k: int = 5):
        """
        Searches the index for the closest vector matches.
        
        Returns:
            distances: How close the matches are (lower is closer/better)
            indices: The positional row indices corresponding to our matched items
        """
        if len(query_vector.shape) == 1:
            query_vector = np.expand_dims(query_vector, axis=0)
            
        distances, indices = self.index.search(query_vector, top_k)
        return distances[0], indices[0]