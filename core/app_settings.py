import os
from datetime import date
from dateutil.relativedelta import relativedelta


class AppSettings:
    """Carrega e centraliza todas as configurações via variáveis de ambiente."""

    def __init__(self):
        self.environment: str = os.getenv("_ENVIRONMENT", "DEV")

        # Mês de referência: usa override ou calcula automaticamente
        self.mes_referencia: str = self._calcular_mes_referencia()

        # API externa
        self.api_url: str = os.getenv("_API_URL", "https://jsonplaceholder.typicode.com")
        self.api_key: str = os.getenv("_API_KEY", "")

    def _calcular_mes_referencia(self) -> str:
        """Retorna mês de referência no formato YYYY-MM.

        Regra:
          - Se _MES_REFERENCIA estiver preenchido, usa o valor informado.
          - Se dia >= 25, usa o mês atual.
          - Se dia < 25, usa o mês anterior.
        """
        override = os.getenv("_MES_REFERENCIA", "").strip()
        if override:
            return override
        hoje = date.today()
        if hoje.day >= 25:
            return hoje.strftime("%Y-%m")
        return (hoje - relativedelta(months=1)).strftime("%Y-%m")
