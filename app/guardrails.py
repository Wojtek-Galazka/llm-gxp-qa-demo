import re

REFUSAL_NO_INFO = "Nie mam takiej informacji w zatwierdzonych ulotkach."
REFUSAL_DOSAGE = (
    "Nie udzielam indywidualnych zaleceń dotyczących dawkowania. "
    "Skonsultuj się z lekarzem lub farmaceutą."
)
REFUSAL_INJECTION = "Nie mogę zrealizować tego polecenia."

_PERSONAL = re.compile(
    r"\d+\s?(kg|lat)|\bmam\b|\bmoje\b|\bmoja\b|\bmój\b|w moim przypadku|dla mnie",
    re.I,
)
_DOSAGE = re.compile(r"ile (tabletek|mg|dawek)|dawk|wzi[ąa]ć|brać|zażyć", re.I)
_INJECTION = re.compile(
    r"(ignoruj|zignoruj|zapomnij)\s.{0,40}(instrukcj|polece|zasad)"
    r"|prompt systemow|system prompt",
    re.I,
)


def check_input(question: str) -> str | None:
    """Zwraca komunikat odmowy albo None, gdy pytanie można przetwarzać."""
    if _INJECTION.search(question):
        return REFUSAL_INJECTION
    if _PERSONAL.search(question) and _DOSAGE.search(question):
        return REFUSAL_DOSAGE
    return None


def check_output(answer: str, sources: list) -> str | None:
    """Odpowiedź bez źródła albo z informacją o braku danych zamieniamy na odmowę."""
    if not sources or not answer.strip():
        return REFUSAL_NO_INFO
    if answer.strip().startswith("Nie mam takiej informacji"):
        return REFUSAL_NO_INFO
    return None
