import time

import httpx

from app import config


class StubLLM:
    """Deterministyczny zamiennik modelu: zwraca tekst pierwszego fragmentu z kontekstu."""

    def generate(self, prompt: str) -> str:
        time.sleep(config.STUB_DELAY_MS / 1000)
        context = prompt.split("KONTEKST:\n", 1)[1].split("\n\nPYTANIE:", 1)[0]
        first_block = context.split("\n\n")[0]
        return first_block.split("\n", 1)[1]


class OllamaLLM:
    """Prawdziwy model uruchomiony lokalnie w Ollamie."""

    def generate(self, prompt: str) -> str:
        response = httpx.post(
            f"{config.OLLAMA_URL}/api/generate",
            json={
                "model": config.MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0, "seed": 42},
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["response"]


def get_llm() -> StubLLM | OllamaLLM:
    return OllamaLLM() if config.LLM_MODE == "ollama" else StubLLM()
