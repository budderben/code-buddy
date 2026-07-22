"""
Chat engine package managing Ollama API connectivity, background streaming worker threads, and model selection.
"""
from .ollama_client import OllamaClient, OllamaWorkerThread

__all__ = ["OllamaClient", "OllamaWorkerThread"]
