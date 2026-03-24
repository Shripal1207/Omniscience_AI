import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import json, faiss, numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

def create_db():
    model = SentenceTransformer('all-MiniLM-L6-v2')
    infile = Path('data/processed/cs_papers_100k.jsonl')
    out_dir = Path('data/embeddings')
    out_dir.mkdir(parents=True, exist_ok=True)
    
    index = faiss.IndexFlatL2(384)
    metadata = []
    batch = []
    
    with open(infile, 'r') as f:
        for i, line in enumerate(f):
            data = json.loads(line)
            batch.append(data['abstract'])
            metadata.append(data)
            if len(batch) >= 500:
                index.add(np.array(model.encode(batch)).astype('float32'))
                batch = []
                print(f"Embedded {i+1} papers...")
        if batch: index.add(np.array(model.encode(batch)).astype('float32'))

    faiss.write_index(index, str(out_dir / 'arxiv_cs.index'))
    with open(out_dir / 'metadata.json', 'w') as f: json.dump(metadata, f)
    print("Vector DB Created!")

if __name__ == "__main__": create_db()