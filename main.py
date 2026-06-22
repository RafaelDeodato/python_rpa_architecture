import os
import time
import warnings
from dotenv import load_dotenv
from core.logger import LoggerFactory
from core.app_settings import AppSettings
from workflows.example_workflow.example_workflow import ExampleWorkflow

warnings.filterwarnings("ignore", category=DeprecationWarning)

load_dotenv()

WORKFLOWS = {
    "example_workflow": ExampleWorkflow,
}


def main():
    logger = LoggerFactory()
    settings = AppSettings()

    workflow_name = os.getenv("_WORKFLOW", "example_workflow")

    if workflow_name not in WORKFLOWS:
        logger.error(
            f"Workflow '{workflow_name}' não encontrado. "
            f"Disponíveis: {list(WORKFLOWS.keys())}"
        )
        return

    logger.info(f"Iniciando workflow: {workflow_name}", mes_referencia=settings.mes_referencia)
    inicio = time.time()

    try:
        workflow = WORKFLOWS[workflow_name](logger=logger, settings=settings)
        workflow.execute()
    except Exception as e:
        logger.exception(f"Workflow '{workflow_name}' falhou: {e}")
    finally:
        duracao = time.time() - inicio
        logger.info(f"Workflow '{workflow_name}' finalizado em {duracao:.2f}s")


if __name__ == "__main__":
    main()
