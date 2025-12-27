"""
Provider Manager - Central routing and configuration for LLM providers.

Handles model selection, provider routing, and configuration management.
Acts as the single point of contact between CLI and provider implementations.
"""

from typing import Optional, Dict, List
from pathlib import Path

from .base import BaseLLMProvider, ModelNotFoundError, ProviderUnavailableError
from .ollama import OllamaProvider


class ProviderManager:
    """
    Centralized manager for all LLM providers.
    
    Responsibilities:
    - Register and manage provider instances
    - Route model requests to appropriate providers
    - Load and manage configuration
    - Provide unified interface for CLI
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize provider manager.
        
        Args:
            config: Optional configuration dict with provider settings
        """
        self.config = config or {}
        self._providers: Dict[str, BaseLLMProvider] = {}
        self._model_map: Dict[str, str] = {}  # model_name -> provider_name
        
        # Register available providers
        self._register_providers()
    
    def _register_providers(self):
        """Register all available provider implementations."""
        
        # Register Ollama provider
        ollama_config = self.config.get('ollama', {})
        self._providers['ollama'] = OllamaProvider(
            base_url=ollama_config.get('base_url', 'http://localhost:11434'),
            default_model=ollama_config.get('default_model', 'llama2'),
            timeout=ollama_config.get('timeout', 120)
        )
        
        # Future: Register OpenAI, Anthropic, etc.
        # self._providers['openai'] = OpenAIProvider(...)
    
    def get_provider(self, model: Optional[str] = None) -> BaseLLMProvider:
        """
        Get provider instance for the specified model.
        
        Args:
            model: Model name (uses default if None)
        
        Returns:
            Provider instance capable of serving the model
        
        Raises:
            ModelNotFoundError: If model is not available from any provider
            ProviderUnavailableError: If no providers are available
        """
        # If no model specified, use default
        if model is None:
            model = self._get_default_model()
        
        # Route to appropriate provider
        provider_name = self._route_model(model)
        provider = self._providers.get(provider_name)
        
        if provider is None:
            raise ProviderUnavailableError(
                f"Provider '{provider_name}' not available"
            )
        
        # Check provider accessibility
        if not provider.is_available():
            raise ProviderUnavailableError(
                f"{provider.get_name()} is not available. "
                f"Please ensure it is running and accessible."
            )
        
        return provider
    
    def _route_model(self, model: str) -> str:
        """
        Determine which provider should handle the given model.
        
        Args:
            model: Model name to route
        
        Returns:
            Provider name (e.g., 'ollama', 'openai')
        
        Raises:
            ModelNotFoundError: If model not found in any provider
        """
        # Check explicit model mapping first
        if model in self._model_map:
            return self._model_map[model]
        
        # Auto-detect: Ask each provider if they have the model
        for provider_name, provider in self._providers.items():
            try:
                if provider.is_available() and provider.has_model(model):
                    # Cache the mapping for future requests
                    self._model_map[model] = provider_name
                    return provider_name
            except Exception:
                # Provider failed to respond, try next one
                continue
        
        # Model not found in any provider
        available_models = self.list_all_models()
        raise ModelNotFoundError(
            f"Model '{model}' not found. Available models: {', '.join(available_models)}"
        )
    
    def _get_default_model(self) -> str:
        """
        Get the default model name.
        
        Tries multiple sources in priority order:
        1. Config passed to manager
        2. Memory file (.ai/MEMORY.json)
        3. Hardcoded fallback
        
        Returns:
            Default model name
        """
        # Try config first
        if 'default_model' in self.config:
            return self.config['default_model']
        
        # Try reading from memory file
        try:
            from jasper import memory
            mem = memory.read_memory()
            if 'default_model' in mem:
                return mem['default_model']
        except Exception:
            # Memory read failed, fall back to hardcoded default
            pass
        
        # Hardcoded fallback
        return 'llama2'
    
    def list_all_models(self) -> List[str]:
        """
        List all available models from all providers.
        
        Returns:
            List of model names across all accessible providers
        """
        all_models = []
        
        for provider in self._providers.values():
            try:
                if provider.is_available():
                    models = provider.get_models()
                    all_models.extend(models)
            except Exception:
                # Provider failed, skip it
                continue
        
        return all_models
    
    def get_available_providers(self) -> List[str]:
        """
        List names of all currently available providers.
        
        Returns:
            List of provider names that are accessible
        """
        available = []
        
        for name, provider in self._providers.items():
            if provider.is_available():
                available.append(name)
        
        return available
    
    def set_default_model(self, model: str):
        """
        Set the default model (updates memory file).
        
        Args:
            model: Model name to set as default
        
        Raises:
            ModelNotFoundError: If model doesn't exist
        """
        # Verify model exists
        provider_name = self._route_model(model)
        
        # Update memory file
        try:
            from jasper import memory
            mem = memory.read_memory()
            mem['default_model'] = model
            memory.update_memory(mem)
            memory.append_log(
                "CONFIG",
                "SET_DEFAULT_MODEL",
                f"Changed default model to: {model}"
            )
        except Exception as e:
            raise ProviderUnavailableError(
                f"Failed to update default model in memory: {e}"
            )


# Global singleton instance
_manager_instance: Optional[ProviderManager] = None


def get_manager(config: Optional[Dict] = None) -> ProviderManager:
    """
    Get or create the global ProviderManager instance.
    
    Args:
        config: Optional configuration (only used on first call)
    
    Returns:
        Singleton ProviderManager instance
    """
    global _manager_instance
    
    if _manager_instance is None:
        _manager_instance = ProviderManager(config)
    
    return _manager_instance
