"""
Abstract base class for all LLM providers.

Defines the interface that all provider implementations must follow.
This enables clean provider swapping and future extensibility.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    
    All provider implementations (Ollama, OpenAI, Anthropic, etc.)
    must inherit from this class and implement all abstract methods.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the provider with optional configuration.
        
        Args:
            config: Provider-specific configuration dict
        """
        self.config = config or {}
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate a completion from a single prompt.
        
        Args:
            prompt: The input prompt text
            **kwargs: Provider-specific parameters (temperature, max_tokens, etc.)
        
        Returns:
            Generated completion text
        
        Raises:
            ProviderError: If generation fails
        """
        pass
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        Multi-turn chat completion.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
                     Example: [
                         {"role": "user", "content": "Hello"},
                         {"role": "assistant", "content": "Hi there!"},
                         {"role": "user", "content": "How are you?"}
                     ]
            **kwargs: Provider-specific parameters
        
        Returns:
            Assistant's response text
        
        Raises:
            ProviderError: If chat completion fails
        """
        pass
    
    @abstractmethod
    def get_models(self) -> List[str]:
        """
        List all available models for this provider.
        
        Returns:
            List of model names/identifiers
        
        Raises:
            ProviderError: If model listing fails
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the provider is currently accessible.
        
        Returns:
            True if provider is reachable and ready, False otherwise
        """
        pass
    
    def has_model(self, model_name: str) -> bool:
        """
        Check if a specific model is available from this provider.
        
        Args:
            model_name: Name of the model to check
        
        Returns:
            True if model is available, False otherwise
        """
        try:
            available_models = self.get_models()
            return model_name in available_models
        except Exception:
            return False
    
    def get_name(self) -> str:
        """
        Get the provider's name.
        
        Returns:
            Human-readable provider name (e.g., "Ollama", "OpenAI")
        """
        return self.__class__.__name__.replace("Provider", "")


class ProviderError(Exception):
    """Base exception for all provider-related errors."""
    pass


class ModelNotFoundError(ProviderError):
    """Raised when a requested model is not available."""
    pass


class ProviderUnavailableError(ProviderError):
    """Raised when a provider is not accessible."""
    pass
