import os
from typing import Optional


class LLMClient:
    def __init__(self, provider: str = "openai", model: str = "gpt-4", 
                 temperature: float = 0.7, max_tokens: int = 500):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None
        self._initialize_client()
    
    def _initialize_client(self):
        if self.provider == "openai":
            try:
                from openai import OpenAI
                api_key = os.getenv("OPENAI_API_KEY")
                if api_key:
                    self._client = OpenAI(api_key=api_key)
            except ImportError:
                pass
        elif self.provider == "anthropic":
            try:
                from anthropic import Anthropic
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if api_key:
                    self._client = Anthropic(api_key=api_key)
            except ImportError:
                pass
    
    def generate(self, prompt: str) -> Optional[str]:
        if not self._client:
            return self._mock_response(prompt)
        
        try:
            if self.provider == "openai":
                response = self._client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                return response.choices[0].message.content
            elif self.provider == "anthropic":
                response = self._client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
        except Exception as e:
            print(f"LLM generation error: {e}")
            return self._mock_response(prompt)
        
        return None
    
    def _mock_response(self, prompt: str) -> str:
        if "literal" in prompt.lower() or "recall" in prompt.lower():
            return "What happened in this part of the story?"
        elif "inferential" in prompt.lower() or "why" in prompt.lower():
            return "Why do you think the character made that choice?"
        elif "vocabulary" in prompt.lower() or "word" in prompt.lower():
            return "What does the word mean in this context?"
        elif "prediction" in prompt.lower() or "next" in prompt.lower():
            return "What do you think will happen next?"
        elif "evaluate" in prompt.lower():
            return '{"score": 0.7, "correctness": 0.7, "completeness": 0.7, "insight": 0.6, "effort": 0.8, "reasoning": "Good answer", "feedback": "Great job!"}'
        else:
            return "This is a mock response for testing purposes."
