from datetime import datetime
from pathlib import Path

from core.app_settings import AppSettings
from core.logger import LoggerFactory


def criar_estrutura_pastas(logger: LoggerFactory, settings: AppSettings) -> dict:
    """Cria estrutura de pastas de execução baseada na data atual.

    Estrutura gerada:
        files/YYYY/MM/DDMMYYYY/input/
        files/YYYY/MM/DDMMYYYY/output/
    """
    try:
        hoje = datetime.now()
        base = Path("files") / str(hoje.year) / f"{hoje.month:02d}" / hoje.strftime("%d%m%Y")
        pasta_input = base / "input"
        pasta_output = base / "output"

        pasta_input.mkdir(parents=True, exist_ok=True)
        pasta_output.mkdir(parents=True, exist_ok=True)

        logger.info("Estrutura de pastas criada", base=str(base))
        return {
            "base": base,
            "input": pasta_input,
            "output": pasta_output,
        }
    except Exception as e:
        logger.exception(f"Erro ao criar pastas: {e}")
        return {}
