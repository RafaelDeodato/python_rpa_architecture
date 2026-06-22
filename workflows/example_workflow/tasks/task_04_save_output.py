from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from core.app_settings import AppSettings
from core.logger import LoggerFactory


def salvar_resultado(
    logger: LoggerFactory,
    settings: AppSettings,
    resultado: pd.DataFrame,
    pastas: dict,
) -> list[str]:
    """Salva o resultado como arquivo Excel com formatação."""
    arquivos_gerados = []

    try:
        pasta_output: Path = pastas.get("output")
        if not pasta_output:
            logger.error("Pasta de output não informada")
            return []

        data_str = datetime.now().strftime("%Y%m%d")
        caminho = Path(pasta_output) / f"resultado_{data_str}.xlsx"

        if caminho.exists():
            caminho = Path(pasta_output) / f"resultado_{data_str}_WARNING.xlsx"
            logger.warning(f"Arquivo já existe. Salvando com sufixo _WARNING: {caminho.name}")

        resultado.to_excel(caminho, index=False)
        _formatar_excel(caminho)

        logger.info(f"Arquivo gerado: {caminho}")
        arquivos_gerados.append(str(caminho))

    except Exception as e:
        logger.exception(f"Erro ao salvar resultado: {e}")

    return arquivos_gerados


def _formatar_excel(caminho: Path) -> None:
    """Aplica cabeçalho formatado, colunas auto-ajustadas e primeira linha congelada."""
    wb = load_workbook(caminho)
    ws = wb.active

    fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    font = Font(color="FFFFFF", bold=True)

    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center")

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 50)

    ws.freeze_panes = "A2"
    wb.save(caminho)
