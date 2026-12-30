import argparse
import logging
import sys
import time
from pathlib import Path

# Localiza a raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Adiciona src ao caminho de importação
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extraction.movie_extractor import MovieExtractor
from transformation.movie_transformer import MovieTransformer
from loading.movie_loader import MovieLoader

# Configuração dos logs
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "pipeline.log"

logging.basicConfig(
      level=logging.INFO,
      format="%(asctime)s | %(levelname)s | %(message)s",
      handlers=[
            logging.StreamHandler(),
            logging.FileHandler(LOG_FILE, encoding="utf-8")
      ]
)

logger = logging.getLogger("dataflow.pipeline")

def run_pipeline(max_pages=3, language="pt-BR"):
      """Executa as etapas de extração, transformação e carga."""
      
      start_time = time.perf_counter()
      
      logger.info("=" * 55)
      logger.info("INICIANDO PIPELINE DATAFLOW ANALYTICS")
      logger.info("=" * 55)
      
      # 1. Extração
      logger.info("ETAPA 1/3: iniciando extração...")
      
      extractor = MovieExtractor()
      
      extraction_result = extractor.extract_popular_movies(
            max_pages= max_pages,
            language=language
      )
      
      raw_directory = extraction_result["output_directory"]
      
      logger.info(
            "Extração concluída: %s filmes coletados.",
            extraction_result["movies_extracted"]
      )
      
      # 2. Transformação
      logger.info("ETAPA 2/3: iniciando transformação...")
      
      transformer = MovieTransformer()
      
      transformation_result = transformer.transform_directory(raw_directory)
      
      csv_file = transformation_result["output_file"]
      
      logger.info(
            "Transformação concluída: %s registros processados.",
            transformation_result["processed_records"]
      )
      
      # 3. Carga
      logger.info("ETAPA 3/3: iniciando carga no MySQL...")
      
      loader = MovieLoader()
      
      loading_result = loader.load_csv(csv_file)
      
      logger.info(
            "Carga concluída: %s registros enviados.",
            loading_result["records_loaded"]
      )
      
      # Resumo final
      elapsed_time = time.perf_counter()  - start_time
      
      logger.info("=" * 55)
      logger.info("PIPELINE FINALIZADO COM SUCESSO")
      logger.info(
            "Filmes extraídos: %s",
            extraction_result["movies_extracted"]
      )
      logger.info(
            "Registros processados: %s",
            transformation_result["processed_records"]
      )
      logger.info(
            "Registros carregados: %s",
            loading_result["records_loaded"]
      )
      logger.info(
            "Total de filmes no MySQL: %s",
            loading_result["table_total_records"]
      )
      logger.info("Tempo total: %.2f segundos", elapsed_time)
      logger.info(f"Arquivo CSV: {csv_file}")
      logger.info(f"Log salvo em {LOG_FILE}")
      logger.info("=" * 55)
      
      return {
            "extraction": extraction_result,
            "transformation": transformation_result,
            "loading": loading_result,
            "elapsed_seconds": elapsed_time
      }
      
def main():
      parser = argparse.ArgumentParser(
            description="Executa o pipeline ETL do DataFlow AnaLytics."
      )
      
      parser.add_argument(
            "--max-pages",
            type=int,
            default=3,
            help="Quantidade máxima de páginas do TMDB (padrão: 3)."
      )
      
      parser.add_argument(
            "--language",
            type=str,
            default="pt-BR",
            help="Idioma dos dados (padrão: pt-BR)."
      )
      
      args = parser.parse_args()
      
      try:
            run_pipeline(
                  max_pages=args.max_pages,
                  language=args.language
            )
      
      except Exception:
            logger.exception("O pipeline foi interrompido por uma falha.")
            raise SystemExit(1)

if __name__ == "__main__":
      main()

