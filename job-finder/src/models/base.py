import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class ModelUnavailableError(Exception):
    pass


class OllamaClient:
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        timeout_generate: int = 30,
        timeout_embed: int = 10,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout_generate = timeout_generate
        self.timeout_embed = timeout_embed

    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def ping(self) -> bool:
        try:
            response = httpx.get(self._url(""), timeout=5)
            return response.status_code == 200
        except (httpx.ConnectError, httpx.TimeoutException):
            return False

    def _build_generate_payload(self, prompt: str, model: str, temperature: float, max_tokens: int):
        return {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=2, max=10),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
        reraise=True,
    )
    def generate(
        self,
        prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
    ) -> str:
        if not model:
            model = "gemma3:4b"
        payload = self._build_generate_payload(prompt, model, temperature, max_tokens)
        try:
            response = httpx.post(
                self._url("api/generate"),
                json=payload,
                timeout=self.timeout_generate,
            )
            if response.status_code != 200:
                raise ModelUnavailableError(
                    f"Ollama generate failed: {response.status_code} {response.text}"
                )
            data = response.json()
            return data.get("response", "")
        except httpx.TimeoutException:
            raise
        except httpx.ConnectError:
            raise
        except Exception as e:
            raise ModelUnavailableError(f"Ollama generate failed: {e}") from e

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=2, min=2, max=10),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
        reraise=True,
    )
    def embed(self, text: str, model: str | None = None) -> list[float]:
        if not model:
            model = "gemma3:4b"
        payload = {
            "model": model,
            "prompt": text,
        }
        try:
            response = httpx.post(
                self._url("api/embeddings"),
                json=payload,
                timeout=self.timeout_embed,
            )
            if response.status_code != 200:
                raise ModelUnavailableError(
                    f"Ollama embed failed: {response.status_code} {response.text}"
                )
            data = response.json()
            return data.get("embedding", [])
        except httpx.TimeoutException:
            raise
        except httpx.ConnectError:
            raise
        except Exception as e:
            raise ModelUnavailableError(f"Ollama embed failed: {e}") from e
