"""
Jasper Providers Package - LLM provider abstraction layer.

This package provides a unified interface for interacting with
various LLM providers (Ollama, OpenAI, Anthropic, etc.).
"""

from .base import (
    BaseLLMProvider,
    ProviderError,
    ModelNotFoundError,
    ProviderUnavailableError,
)
from .ollama import OllamaProvider
from .manager import ProviderManager, get_manager

__all__ = [
    # Base classes and exceptions
    'BaseLLMProvider',
    'ProviderError',
    'ModelNotFoundError',
    'ProviderUnavailableError',
    
    # Provider implementations
    'OllamaProvider',
    
    # Manager
    'ProviderManager',
    'get_manager',
]
