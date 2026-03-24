import faiss
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# --- ROBUST PATH LOGIC ---
# 1. Get the directory of the current file (src/agents/)
# 2. Go up two levels to reach the project root (ai_research_nlp/)
ROOT_DIR = Path(__file__).resolve().parent.parent.parent

# 3. Define the data paths relative to the root
DATA_DIR = ROOT_DIR / 'data'
INDEX_PATH = DATA_DIR / 'embeddings' / 'arxiv_cs.index'
METADATA_PATH = DATA_DIR / 'embeddings' / 'metadata.json'
MODEL_NAME = 'all-MiniLM-L6-v2'

class LibrarianAgent:
    def __init__(self):
        print("📚 Librarian is waking up...")
        
        # Verify that the files exist before trying to load them
        if not INDEX_PATH.exists():
            raise FileNotFoundError(f"FAISS index not found at: {INDEX_PATH.absolute()}\nDid you run embedder.py?")
        if not METADATA_PATH.exists():
            raise FileNotFoundError(f"Metadata not found at: {METADATA_PATH.absolute()}")

        # Load the Embedding Model
        self.model = SentenceTransformer(MODEL_NAME)

        # Load the FAISS Index
        self.index = faiss.read_index(str(INDEX_PATH))
        
        # Load the Metadata (Titles, IDs, and Abstracts)
        with open(METADATA_PATH, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
            
        print(f"📚 Librarian is ready! (Indexed {len(self.metadata)} papers)")

    def search(self, query, top_k=5):
        """
        Retrieves top_k papers AND returns the query vector for visualization.
        """
        # 1. Vectorize the user query
        query_vector = self.model.encode([query]).astype('float32')
        
        # 2. Search the FAISS index for the nearest neighbors
        distances, indices = self.index.search(query_vector, top_k)
        
        # 3. Map indices back to metadata and retrieve paper vectors
        results = []
        for i in range(len(indices[0])):
            idx = indices[0][i]
            if idx != -1: # Ensure a valid match was found
                # Create a copy of the metadata to avoid accidental mutations
                res = self.metadata[idx].copy()
                res['distance'] = float(distances[0][i])
                
                # RECONSTRUCT: Pull the original 384D vector out of FAISS for the PCA plot
                paper_vector = self.index.reconstruct(int(idx))
                res['vector'] = paper_vector
                
                # Ensure abstract is handled if missing
                res['abstract'] = res.get('abstract', 'No abstract available.')
                
                results.append(res)
        
        # Return results and the raw query vector
        return results, query_vector[0]

# --- Quick Test ---
if __name__ == "__main__":
    try:
        librarian = LibrarianAgent()
        test_query = "Deep learning for computer vision"
        findings, q_vec = librarian.search(test_query)
        
        print(f"\n🔎 Test Search: '{test_query}'")
        for i, paper in enumerate(findings):
            print(f"{i+1}. [{paper['id']}] {paper['title']}")
    except Exception as e:
        print(f"❌ Error during initialization: {e}")