import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from loading.movie_loader import MovieLoader

def find_latest_csv():
      """Localiza o CSV processado mais recentemente."""
      
      processed_dir = (
            PROJECT_ROOT
            / "data"
            / "processed"
            / "tmdb"
            / "popular_movies"
      )
      
      if not processed_dir.exists():
            raise FileNotFoundError(
                  "Diretório de dados processados não encontrado."
            )
            
      csv_files = list(
            processed_dir.glob("*/popular_movies.csv")
      )
      
      if not csv_files:
            raise FileNotFoundError(
                  "Nenhum CSV processado foi encontrado."
            )
      
      return max(
            csv_files,
            key=lambda file: file.stat().st_mtime
      )

def main():
      parser = argparse.ArgumentParser(
            description="Carrega filmes processados no MySQL."
      )
      
      parser.add_argument(
            "--input-file",
            type=Path,
            default=None,
            help="Caminho do CSV. Por padrão, utiliza o mais recente."
      )
      
      args = parser.parse_args()
      
      try:
            csv_file = args.input_file or find_latest_csv()
            
            loader = MovieLoader()
            
            print("Iniciando carga dos filmes no MySQL...")
            print(f"Arquivo de entrada: {csv_file}")
            
            result = loader.load_csv(csv_file)
            
            print("\nCarga finalizada com sucesso!")
            print(f"Regsitros enviados: {result['records_loaded']}")
            print(f"Linhas afetadas: {result['affected_rows']}")
            print(
                  "Total de filmes na tabelas: "
                  f"{result['table_total_records']}"
            )
      
      except (FileNotFoundError, ValueError, RuntimeError) as error:
            print(f"\nErro durante a carga: {error}")
            raise SystemExit(1)

if __name__ == "__main__":
      main()