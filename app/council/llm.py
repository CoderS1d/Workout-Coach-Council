"""LLM client abstraction layer."""
import os
import requests
from typing import List, Optional
from dotenv import load_dotenv

from .schema import Message, LLMResult

# Load environment variables
load_dotenv()


class LLMClient:
    """Client for interacting with LLM backends."""
    
    def __init__(
        self,
        provider: str = "ollama",
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        """
        Initialize LLM client.
        
        Args:
            provider: LLM provider ('ollama' currently supported)
            base_url: Base URL for Ollama API
            model: Default model name
        """
        self.provider = provider
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.default_model = model or os.getenv("DEFAULT_MODEL_OLLAMA", "llama3.1:8b")
        
    def chat(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        temperature: float = 0.3
    ) -> LLMResult:
        """
        Send chat messages to LLM and get response.
        
        Args:
            messages: List of Message objects with role and content
            model: Model name (uses default if not provided)
            temperature: Sampling temperature (0.0-1.0)
            
        Returns:
            LLMResult with generated content and metadata
            
        Raises:
            Exception: If Ollama is not running or request fails
        """
        if self.provider != "ollama":
            raise NotImplementedError(f"Provider '{self.provider}' not yet implemented")
        
        model = model or self.default_model
        endpoint = f"{self.base_url}/api/chat"
        
        # Convert Message objects to dict format
        messages_dict = [{"role": msg.role, "content": msg.content} for msg in messages]
        
        payload = {
            "model": model,
            "messages": messages_dict,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        
        try:
            response = requests.post(endpoint, json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
            
            content = data.get("message", {}).get("content", "")
            
            return LLMResult(
                content=content,
                provider=self.provider,
                model=model,
                meta={
                    "total_duration": data.get("total_duration"),
                    "load_duration": data.get("load_duration"),
                    "prompt_eval_count": data.get("prompt_eval_count"),
                    "eval_count": data.get("eval_count")
                }
            )
            
        except requests.exceptions.ConnectionError:
            raise Exception(
                f"❌ Cannot connect to Ollama at {self.base_url}. "
                "Please ensure Ollama is running (try: 'ollama serve' in terminal)"
            )
        except requests.exceptions.Timeout:
            raise Exception(
                f"⏱️ Request timed out after 120 seconds. "
                "The model might be loading for the first time."
            )
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                raise Exception(
                    f"❌ Model '{model}' not found. "
                    f"Please pull it first: ollama pull {model}"
                )
            raise Exception(f"❌ HTTP error: {e}")
        except Exception as e:
            raise Exception(f"❌ Unexpected error: {str(e)}")
    
    def self_test(self, model: Optional[str] = None) -> str:
        """
        Test LLM connection with a simple query.
        
        Args:
            model: Model name to test (uses default if not provided)
            
        Returns:
            Response content (should be "OK")
        """
        messages = [
            Message(role="user", content="Say ONLY: OK")
        ]
        
        result = self.chat(messages=messages, model=model, temperature=0.0)
        return result.content.strip()
