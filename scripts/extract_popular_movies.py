import argparse
import sys
from pathlib import Path

# Localiza a raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Adciona src ao caminho de importação
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extraction.movie_extractor import MovieExtractor

def main():
      parser = argparse.ArgumentParser(
            description="Extrai filmes populares da API TMDB."
      )
      
      parser.add_argument(
            "--max-pages",
            type=int,
            default=3,
            help="Quantidade máxima de páginas (padrão: 3)."
      )
      
      parser.add_argument(
            "--language",
            type=str,
            default="pt-BR",
            help="Idioma dos dados (padrão: pt-BR)."
      )
      
      args = parser.parse_args()
      
      try:
            extractor = MovieExtractor()
            
            result = extractor.extract_popular_movies(
                  max_pages=args.max_pages,
                  language=args.language
            )
            
            print("\nExtração finalizada!")
            print(f"Identificador: {result['extraction_id']}")
            print(f"Páginas extraídas: {result['pages_extracted']}")
            print(f"Filmes coletados: {result['movies_extracted']}")
            print(f"Total informado pela API: {result['api_total_results']}")
            print(f"Diretório: {result['output_directory']}")
            
            if result["complete"]:
                  print("Status: todas as páginas acessíveis foram extraídas.")
            else:
                  print("Status: extração parcial, limitada pela configuração.")
                  
      except (ValueError, RuntimeError) as error:
            print(f"\nErro durante a extração {error}")
            raise SystemExit(1)
      
if __name__ == "__main__":
      main()