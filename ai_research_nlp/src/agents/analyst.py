import os
from openai import OpenAI

class AnalystAgent:
    def __init__(self):
        print("📝 Analyst is sharpening its pen...")
        self.client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
        self.model = "llama3"

    def summarize(self, query, papers):
        context = "\n\n".join([f"Title: {p['title']}\nAbstract: {p.get('abstract', 'N/A')}" for p in papers])
        sys_prompt = "You are a Senior Research Analyst. Provide a concise, high-level summary of the research papers provided. Focus specifically on how they answer the user's query."
        user_prompt = f"User Query: {query}\n\nResearch Context:\n{context}\n\nPlease summarize the key findings:"

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.3
        )
        return response.choices[0].message.content