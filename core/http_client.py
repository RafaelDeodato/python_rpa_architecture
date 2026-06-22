import requests


class HttpClient:
    """Cliente HTTP reutilizável com sessão persistente e autenticação opcional.

    Sirva de base para clientes de APIs específicas do projeto.

    Exemplo de uso:
        client = HttpClient(base_url="https://jsonplaceholder.typicode.com")
        users = client.get("/users")

    Exemplo com autenticação:
        client = HttpClient(base_url="https://api.exemplo.com", api_key="minha-chave")
        data = client.get("/endpoint-protegido")
    """

    def __init__(self, base_url: str, api_key: str = ""):
        self.base_url = base_url.rstrip("/")
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})
        if api_key:
            self._session.headers.update({"Authorization": f"Bearer {api_key}"})

    def get(self, path: str, params: dict | None = None) -> list | dict:
        """Executa GET e retorna o JSON da resposta."""
        response = self._session.get(f"{self.base_url}/{path.lstrip('/')}", params=params)
        response.raise_for_status()
        return response.json()

    def post(self, path: str, payload: dict) -> dict:
        """Executa POST com corpo JSON e retorna o JSON da resposta."""
        response = self._session.post(f"{self.base_url}/{path.lstrip('/')}", json=payload)
        response.raise_for_status()
        return response.json()
