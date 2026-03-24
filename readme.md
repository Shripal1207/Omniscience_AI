# 🎓 Omniscience AI: Research Paper Gap Finder

Omniscience AI is a multi-agent RAG (Retrieval-Augmented Generation) system designed to navigate 100,000+ ArXiv Computer Science papers. It doesn't just summarize research; it uses a **Skeptical Critic Agent** to identify research gaps and a **Recursive Search** logic to self-correct low-relevance results.



## 🚀 Quick Start Guide

### 1. Prerequisites
* **Python 3.12+**
* **Ollama**: [Download here](https://ollama.com/) and run `ollama pull llama3`.
* **Dataset**: Download the [ArXiv Dataset from Kaggle](https://www.kaggle.com/datasets/Cornell-University/arxiv).

### 2. Project Structure
Ensure your data folders exist. The scripts expect the raw Kaggle JSON file in the `data/raw` folder.

```text
ai_research_nlp/
├── data/
│   ├── raw/
│   │   └── arxiv-metadata-oai-snapshot.json  <-- PLACE DATASET HERE
│   ├── processed/
│   └── embeddings/
├── src/
│   ├── agents/
│   │   ├── librarian.py
│   │   ├── analyst.py
│   │   ├── critic.py
│   │   └── evaluator.py
│   └── app.py
└── requirements.txt
3. Installation
Bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
4. The Build Pipeline (Run in Order)
You must build the database before launching the UI.

Step A: Preprocess the data (Extracts 100k CS papers)

Bash
python src/preprocess.py
Step B: Generate Embeddings (Creates the Vector DB - takes ~15-20 mins)

Bash
python src/embedder.py
5. Launch the Dashboard
Bash
cd src
streamlit run app.py
🤖 Agentic Architecture
Omniscience AI uses a coordinated "Team of Agents" to process your queries:

The Librarian: Converts your query into a vector and performs a similarity search in the FAISS index.

The Analyst: Synthesizes the retrieved abstracts into a cohesive research summary.

The Evaluator: Audits the Analyst's work for "Faithfulness" (accuracy) and "Relevance."

The Critic: Identifies what the current papers don't solve and provides a refined query if the Evaluator finds low relevance.

🤝 Contributing
Contributions are what make the open-source community such an amazing place to learn, inspire, and create. Any contributions you make are greatly appreciated.

Fork the Project

Create your Feature Branch (git checkout -b feature/AmazingFeature)

Commit your Changes (git commit -m 'Add some AmazingFeature')

Push to the Branch (git push origin feature/AmazingFeature)

Open a Pull Request

📜 License
Distributed under the MIT License. See LICENSE for more information.

MIT License
Copyright (c) 2026 [Your Name/GitHub Handle]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


---

### **Next Step: Final Git Sync**
Once you've saved that README, you can finish your project upload with:

```bash
git add README.md
git commit -m "Finalize project documentation with MIT License"
git push origin main
