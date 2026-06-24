import argparse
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
    parser = argparse.ArgumentParser(description="Executor de workflows RPA")
    parser.add_argument(
        "workflow",
        choices=list(WORKFLOWS.keys()),
        help="Nome do workflow a executar",
    )
    args = parser.parse_args()

    logger = LoggerFactory()
    settings = AppSettings()

    logger.info(f"Iniciando workflow: {args.workflow}", mes_referencia=settings.mes_referencia)
    inicio = time.time()

    try:
        workflow = WORKFLOWS[args.workflow](logger=logger, settings=settings)
        workflow.execute()
    except Exception as e:
        logger.exception(f"Workflow '{args.workflow}' falhou: {e}")
    finally:
        duracao = time.time() - inicio
        logger.info(f"Workflow '{args.workflow}' finalizado em {duracao:.2f}s")


if __name__ == "__main__":
    main()
