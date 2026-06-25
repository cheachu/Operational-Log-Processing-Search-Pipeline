from sentence_transformers import SentenceTransformer
import numpy as np
from config.settings import EMBEDDING_MODEL_NAME

class LogEmbedder:
    def __init__(self):
        """
        Initializes the SentenceTransformer model.
        The model downloads locally on its first invocation and caches itself.
        """
        print(f"Initializing embedding model: {EMBEDDING_MODEL_NAME}...")
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        print("Model loaded successfully.")

    def generate_embeddings(self, texts: list[str]) -> np.ndarray:
        """
        Converts a list of text strings into a 2D NumPy array of vector embeddings.
        
        Args:
            texts: List of log messages/strings.
            
        Returns:
            A float32 NumPy array with shape (len(texts), 384)
        """
        if not texts:
            return np.empty((0, 384), dtype=np.float32)
        
        # Sentence Transformers outputs vectors as float32 by default
        embeddings = self.model.encode(
            texts, 
            show_progress_bar=True, 
            batch_size=64
        )
        
        return np.array(embeddings, dtype=np.float32)