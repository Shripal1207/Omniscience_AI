import os
import json
from openai import OpenAI

class EvaluatorAgent:
    def __init__(self):
        print("📊 Evaluator is verifying the integrity of the results...")
        self.client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
        self.model = "llama3"

    def evaluate(self, query, summary, papers):
        context = "\n\n".join([f"Title: {p['title']}\nAbstract: {p.get('abstract', 'N/A')}" for p in papers])
        eval_prompt = f"""
        ### ROLE: RAG Quality Auditor
        ### TASK: Compare the SUMMARY against the RESEARCH CONTEXT provided below.
        USER QUERY: {query}
        SUMMARY: {summary}
        RESEARCH CONTEXT: {context}
        
        ### SCORING CRITERIA (Scale 0.0 to 1.0):
        1. Faithfulness: Is every claim made in the summary explicitly supported by the research context? 
        2. Relevance: How well does the summary answer the specific user query?
        
        ### OUTPUT FORMAT:
        Return ONLY a raw JSON object. Do not include conversational filler.
        Example: {{"faithfulness": 0.95, "relevance": 0.8, "reasoning": "Brief explanation of the scores."}}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a strict technical auditor. You output ONLY JSON."},
                    {"role": "user", "content": eval_prompt}
                ],
                temperature=0, 
                response_format={ "type": "json_object" }
            )

            raw_content = response.choices[0].message.content.strip()
            if "```json" in raw_content:
                raw_content = raw_content.split("```json")[1].split("```")[0]
            elif "```" in raw_content:
                raw_content = raw_content.split("```")[1].split("```")[0]

            return raw_content.strip()
        except Exception as e:
            return json.dumps({"faithfulness": 0.0, "relevance": 0.0, "reasoning": f"Audit failed: {str(e)}"})