from core.logger import LoggerFactory
from core.app_settings import AppSettings
from .tasks.task_01_setup import criar_estrutura_pastas
from .tasks.task_02_load_data import carregar_dados
from .tasks.task_03_process_data import processar_dados
from .tasks.task_04_save_output import salvar_resultado


class ExampleWorkflow:
    """Workflow de exemplo que demonstra o padrão de orquestração de tarefas."""

    def __init__(self, logger: LoggerFactory, settings: AppSettings):
        self.logger = logger
        self.settings = settings

    def execute(self):
        self.logger.info("ExampleWorkflow: iniciando execução")

        pastas = criar_estrutura_pastas(self.logger, self.settings)
        if not pastas:
            self.logger.error("Falha ao criar estrutura de pastas. Abortando.")
            return

        dados = carregar_dados(self.logger, self.settings)
        if dados is None or dados.empty:
            self.logger.warning("Nenhum dado carregado. Abortando.")
            return

        resultado = processar_dados(self.logger, self.settings, dados)
        if resultado is None or resultado.empty:
            self.logger.warning("Processamento retornou resultado vazio. Abortando.")
            return

        arquivos = salvar_resultado(self.logger, self.settings, resultado, pastas)

        self.logger.info(
            "ExampleWorkflow: execução concluída",
            arquivos_gerados=len(arquivos),
        )
