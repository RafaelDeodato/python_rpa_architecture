import pandas as pd

from core.app_settings import AppSettings
from core.logger import LoggerFactory

_COLUNAS_OUTPUT = ["id", "nome", "email", "cidade", "empresa", "nome_normalizado"]


def processar_dados(
    logger: LoggerFactory,
    settings: AppSettings,
    dados: pd.DataFrame,
) -> pd.DataFrame:
    """Aplica transformações e regras de negócio ao DataFrame de entrada."""
    try:
        logger.info(f"Iniciando processamento: {len(dados)} registros")
        df = dados.copy()

        df["nome_normalizado"] = df["nome"].str.upper().str.strip()

        df = df.reindex(columns=_COLUNAS_OUTPUT)

        logger.info(f"Processamento concluído: {len(df)} registros no resultado")
        return df

    except Exception as e:
        logger.exception(f"Erro no processamento: {e}")
        return pd.DataFrame()
