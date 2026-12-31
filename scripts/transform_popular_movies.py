import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from transformation.movie_transformer import MovieTransformer

def find_latest_extraction():
      """Localiza a execução mais recente da extração TMDB."""

      raw_dir = (
            PROJECT_ROOT
            / "data"
            / "raw"
            / "tmdb"
            / "popular_movies"
      )

      if not raw_dir.exists():
            raise FileNotFoundError(
                  "Diretório de dados brutos não encontrado."
            )

      extraction_dirs = [
            directory
            for directory in raw_dir.iterdir()
            if directory.is_dir()
            and list(directory.glob("page_*.json"))
      ]

      if not extraction_dirs:
            raise FileNotFoundError(
                  "Nenhuma extração disponível para transformação."
            )

      return max(
            extraction_dirs,
            key=lambda directory: directory.name
      )

def main():
      parser = argparse.ArgumentParser(
            description="Transforma os dados brutos de filmes com Pandas."
      )

      parser.add_argument(
            "--input-dir",
            type=Path,
            default=None,
            help="Diretório da extração. Por padrão, utiliza a mais recente."
      )

      args = parser.parse_args()

      try:
            input_dir = args.input_dir or find_latest_extraction()

            transformer = MovieTransformer()

            print("Iniciando transformação dos dados...")

            result = transformer.transform_directory(input_dir)

            print("\nTransformação finalizada!")
            print(f"Arquivos lidos: {result['input_files']}")
            print(f"Registros brutos: {result['raw_records']}")
            print(f"Registros processados: {result['processed_records']}")
            print(
                  "Registros inválidos removidos: "
                  f"{result['invalid_records_removed']}"
            )
            print(
                  "Duplicidades removidas: "
                  f"{result['duplicate_records_removed']}"
            )

            print("\nGêneros inválidos:")

            if result["invalid_genres"]:
                  for column, count in result["invalid_genres"].items():
                        print(f"- {column}: {count}")
            else:
                  print("Nenhum gênero inválido encontrado.")

            print("\nValores numéricos inválidos:")

            if result["invalid_numeric_values"]:
                  for column, count in result["invalid_numeric_values"].items():
                        print(f"- {column}: {count}")
            else:
                  print("Nenhum valor numérico inválido encontrado.")

            print("\nDatas inválidas:")

            if result["invalid_dates"]:
                  for column, count in result["invalid_dates"].items():
                        print(f"- {column}: {count}")
            else:
                  print("Nenhuma data inválida encontrada.")

            print("\nValores ausentes por coluna:")

            if result["missing_values"]:
                  for column, count in result["missing_values"].items():
                        print(f"- {column}: {count}")
            else:
                  print("Nenhum valor ausente encontrado.")

      except (FileNotFoundError, ValueError) as error:
            print(f"\nErro durante a transformação: {error}")
            raise SystemExit(1)

if __name__ == "__main__":
      main()