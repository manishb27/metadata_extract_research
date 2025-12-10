import os
import json
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LLMProcessor:
    def __init__(self, api_key=None, model="llama-3.3-70b-versatile"):
        """
        Initialize the Groq client.
        If api_key is provided, use it. Otherwise, try to load from environment.
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found. Please set it in your .env file or pass it explicitly.")
        
        self.client = Groq(api_key=self.api_key)
        self.model = model

    def _call_llm(self, prompt: str, json_mode: bool = True) -> dict:
        """Helper to call Groq API with JSON output enforcement."""
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that outputs JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model=self.model,
                response_format={"type": "json_object"} if json_mode else None,
                temperature=0  # Deterministic output
            )
            content = completion.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            return {"error": str(e)}

    def extract_entities(self, chunk_text: str) -> dict:
        """
        Identify financial entities (amounts, dates, companies, etc.)
        
        Output format:
        {
          "entities": {
            "organizations": [],
            "dates": [],
            "amounts": [],
            "currencies": []
          }
        }
        """
        prompt = f"""
        Extract financial entities from the following text.
        Return a JSON object with keys: 'organizations', 'dates', 'amounts' (values only), 'currencies'.
        
        Text:
        {chunk_text}
        """
        return self._call_llm(prompt)

    def llm_compare_chunks(self, old_text: str, new_text: str) -> dict:
        """
        Compare two text chunks for semantic differences.
        
        Output format:
        {
          "semantic_change_score": 0.0 to 1.0,
          "summary": "Description of change"
        }
        """
        prompt = f"""
        Compare the following two text chunks. 
        Determine if there is a meaningful semantic change (affecting obligations, amounts, dates, or meaning).
        Ignore minor wording changes or formatting.
        
        Old Text:
        {old_text}
        
        New Text:
        {new_text}
        
        Return a JSON with:
        - "semantic_change_score": float between 0.0 (no change) and 1.0 (major change).
        - "summary": concise description of the difference.
        """
        return self._call_llm(prompt)
