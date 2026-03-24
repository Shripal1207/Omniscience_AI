import json, re, os
def clean_text(text):
    text = re.sub(r'\s+', ' ', text.replace('\n', ' ')).strip()
    return text

def preprocess():
    infile = 'data/raw/arxiv-metadata-oai-snapshot.json'
    outfile = 'data/processed/cs_papers_100k.jsonl'
    os.makedirs('data/processed', exist_ok=True)
    count = 0
    with open(infile, 'r') as f, open(outfile, 'w') as out:
        for line in f:
            paper = json.loads(line)
            if 'cs.' in paper.get('categories', ''):
                paper_data = {
                    "id": paper['id'],
                    "title": clean_text(paper['title']),
                    "abstract": clean_text(paper['abstract']),
                    "categories": paper['categories']
                }
                out.write(json.dumps(paper_data) + '\n')
                count += 1
                if count >= 100000: break
    print(f"Done! {count} papers extracted.")

if __name__ == "__main__": preprocess()