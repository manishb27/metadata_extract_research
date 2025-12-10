import unittest
import os
from dedupl.llm import LLMProcessor
from dotenv import load_dotenv

load_dotenv()

class TestLLMProcessor(unittest.TestCase):
    def setUp(self):
        # Skip tests if no API key
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            self.skipTest("GROQ_API_KEY not found in environment")
        self.processor = LLMProcessor()

    def test_extract_entities(self):
        text = "Apple Inc. reported a revenue of $100,000 on 2024-01-01."
        result = self.processor.extract_entities(text)
        
        # Check structure
        self.assertIn("organizations", result.get("entities", result)) # Handling potential "entities" wrapper or direct keys depending on model quirk
        # Note: Llama3 usually follows instructions well, but we should be robust
        
        # Let's inspect the simpler structure direct result often returned
        # If the model returns { "organizations": ... } directly vs { "entities": { ... } }
        # The prompt asked for specific keys, but sometimes models wrap it.
        # Let's assume the model might return either top level keys or wrapped.
        
        data = result.get("entities", result)
        self.assertTrue(isinstance(data.get("organizations"), list))
        self.assertTrue(isinstance(data.get("amounts"), list))

    def test_llm_compare_chunks_no_change(self):
        t1 = "The budget is 500 USD."
        t2 = "The budget is 500 USD."
        result = self.processor.llm_compare_chunks(t1, t2)
        
        score = result.get("semantic_change_score")
        self.assertIsNotNone(score)
        self.assertLess(score, 0.2) # Should be low

    def test_llm_compare_chunks_major_change(self):
        t1 = "The budget is 500 USD."
        t2 = "The budget is 9000 USD."
        result = self.processor.llm_compare_chunks(t1, t2)
        
        score = result.get("semantic_change_score")
        self.assertIsNotNone(score)
        self.assertGreater(score, 0.5) # Should be high

if __name__ == "__main__":
    unittest.main()
