"""
Ollama LLM provider implementation.

Connects to a local or remote Ollama instance and provides
access to locally-hosted open-source language models.
"""

import json
import urllib.request
import urllib.error
from typing import List, Dict, Optional, Any

from .base import BaseLLMProvider, ProviderError, ProviderUnavailableError


class OllamaProvider(BaseLLMProvider):
    """
    Provider for Ollama - local LLM serving platform.
    
    Communicates with Ollama's HTTP API to generate completions
    and manage conversations with local models.
    """
    
    def __init__(self, 
                 base_url: str = "http://localhost:11434",
                 default_model: str = "llama2",
                 timeout: int = 120,
                 **kwargs):
        """
        Initialize Ollama provider.
        
        Args:
            base_url: Ollama API base URL (default: http://localhost:11434)
            default_model: Model to use when none specified
            timeout: Request timeout in seconds
        """
        super().__init__(config=kwargs)
        self.base_url = base_url.rstrip('/')
        self.default_model = default_model
        self.timeout = timeout
    
    def generate(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
        """
        Generate completion from prompt using Ollama.
        
        Args:
            prompt: Input prompt text
            model: Model name (uses default if None)
            **kwargs: Additional Ollama parameters (temperature, etc.)
        
        Returns:
            Generated completion text
        """
        model = model or self.default_model
        
        endpoint = f"{self.base_url}/api/generate"
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,  # No streaming in Phase 5.2
            **kwargs
        }
        
        try:
            response_data = self._make_request(endpoint, payload)
            return response_data.get('response', '')
        except Exception as e:
            raise ProviderError(f"Ollama generate failed: {e}")
    
    def chat(self, messages: List[Dict[str, str]], model: Optional[str] = None, **kwargs) -> str:
        """
        Multi-turn chat completion using Ollama.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name (uses default if None)
            **kwargs: Additional Ollama parameters
        
        Returns:
            Assistant's response text
        """
        model = model or self.default_model
        
        endpoint = f"{self.base_url}/api/chat"
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            **kwargs
        }
        
        try:
            response_data = self._make_request(endpoint, payload)
            message = response_data.get('message', {})
            return message.get('content', '')
        except Exception as e:
            raise ProviderError(f"Ollama chat failed: {e}")
    
    def get_models(self) -> List[str]:
        """
        List all available Ollama models.
        
        Returns:
            List of model names
        """
        endpoint = f"{self.base_url}/api/tags"
        
        try:
            response_data = self._make_request(endpoint, method='GET')
            models = response_data.get('models', [])
            return [model['name'] for model in models]
        except Exception as e:
            raise ProviderError(f"Failed to list Ollama models: {e}")
    
    def is_available(self) -> bool:
        """
        Check if Ollama is running and accessible.
        
        Returns:
            True if Ollama is reachable, False otherwise
        """
        try:
            endpoint = f"{self.base_url}/api/tags"
            self._make_request(endpoint, method='GET', timeout=5)
            return True
        except Exception:
            return False
    
    def _make_request(self, 
                      endpoint: str, 
                      payload: Optional[Dict] = None,
                      method: str = 'POST',
                      timeout: Optional[int] = None) -> Dict[str, Any]:
        """
        Make HTTP request to Ollama API.
        
        Args:
            endpoint: Full API endpoint URL
            payload: Request body (for POST)
            method: HTTP method (GET or POST)
            timeout: Request timeout (uses instance default if None)
        
        Returns:
            Parsed JSON response
        
        Raises:
            ProviderUnavailableError: If Ollama is not accessible
            ProviderError: If request fails
        """
        timeout = timeout or self.timeout
        
        try:
            if method == 'GET':
                req = urllib.request.Request(endpoint, method='GET')
            else:
                data = json.dumps(payload).encode('utf-8')
                req = urllib.request.Request(
                    endpoint,
                    data=data,
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
            
            with urllib.request.urlopen(req, timeout=timeout) as response:
                response_text = response.read().decode('utf-8')
                return json.loads(response_text)
        
        except urllib.error.URLError as e:
            if hasattr(e, 'reason'):
                raise ProviderUnavailableError(
                    f"Cannot connect to Ollama at {self.base_url}. "
                    f"Is Ollama running? Run 'ollama serve' to start it."
                )
            elif hasattr(e, 'code'):
                raise ProviderError(
                    f"Ollama API error (HTTP {e.code}): {e.reason}"
                )
            else:
                raise ProviderError(f"Ollama request failed: {e}")
        
        except json.JSONDecodeError as e:
            raise ProviderError(f"Invalid JSON response from Ollama: {e}")
        
        except Exception as e:
            raise ProviderError(f"Unexpected error communicating with Ollama: {e}")
