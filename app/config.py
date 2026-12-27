import os

LLM_MODE = os.getenv("LLM_MODE", "stub")  # "stub" lub "ollama"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL_NAME = os.getenv("MODEL_NAME", "gemma3:4b")
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v1")
STUB_DELAY_MS = int(os.getenv("STUB_DELAY_MS", "0"))
