import os
from openai import OpenAI

class CriticAgent:
    def __init__(self):
        print("🔍 Critic is putting on its glasses...")
        self.client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
        self.model = "llama3"

    def find_gaps(self, query, papers):
        context = "\n\n".join([f"Title: {p['title']}\nAbstract: {p.get('abstract', 'N/A')}" for p in papers])
        sys_prompt = "You are a Skeptical Research Critic. Identify RESEARCH GAPS. Tell the user what is MISSING or UNDERSERVED based ONLY on the provided text."
        user_prompt = f"User Query: {query}\n\nResearch Context:\n{context}\n\nWhat are the research gaps?"

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
            temperature=0.7
        )
        return response.choices[0].message.content

    def generate_refined_query(self, original_query, current_findings):
        titles = [p['title'] for p in current_findings]
        prompt = f"The original search for '{original_query}' returned papers about: {titles}.\nThese are too general. Generate a highly specific, 3-5 word search query to find papers that specifically bridge the gap for '{original_query}'. Return ONLY the new query string."
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5
        )
        return response.choices[0].message.content.strip('"').strip()