import pandas as pd

from core.app_settings import AppSettings
from core.http_client import HttpClient
from core.logger import LoggerFactory


def carregar_dados(logger: LoggerFactory, settings: AppSettings) -> pd.DataFrame:
    """Busca usuários da API e retorna como DataFrame."""
    try:
        client = HttpClient(base_url=settings.api_url, api_key=settings.api_key)
        logger.info("Buscando usuários na API", url=settings.api_url)

        usuarios = client.get("/users")

        df = pd.DataFrame([
            {
                "id":     u["id"],
                "nome":   u["name"],
                "email":  u["email"],
                "cidade": u["address"]["city"],
                "empresa": u["company"]["name"],
            }
            for u in usuarios
        ])

        logger.info(f"Dados carregados: {len(df)} registros")
        return df

    except Exception as e:
        logger.exception(f"Erro ao carregar dados: {e}")
        return pd.DataFrame()
