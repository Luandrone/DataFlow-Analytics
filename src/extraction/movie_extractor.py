import json
from datetime import datetime, timezone
from pathlib import Path

from extraction.tmdb_client import TMDBClient

class MovieExtractor:
      """Gerencia a extrtação de filmes populares da API TMDB."""
      
      MAX_API_PAGES = 500
      
      def __init__(self, client=None, output_dir=None):
            self.client = client or TMDBClient()
            
            project_root = Path(__file__).resolve().parents[2]
            
            self.output_dir = (
                  Path(output_dir)
                  if output_dir
                  else project_root / "data" / "raw" / "tmdb" / "popular_movies"
            )
      
      def extract_popular_movies(self, max_pages=3, language="pt-BR"):
            """
            Extrai páginas de filmes populares e salva as respostas originais.
            
            Args:
                  max_pages: quantidade máxima de páginas a consultar.
                  language: idioma solicitado à API.
                  
            Returns:
                  Resumo da extração realizada.
            """
            
            if not isinstance(max_pages, int) or isinstance(max_pages, bool):
                  raise ValueError("max_pages precisa ser um número inteiro.")
            
            if not 1 <= max_pages <= self.MAX_API_PAGES:
                  raise ValueError(
                        f"Max_pages deve estar entre 1 e {self.MAX_API_PAGES}."
                  )
                  
            # Identificador único para esta execução
            extraction_id = datetime.now(timezone.utc).strftime(
                  "%Y%m%dT%H%M%SZ"
            )
            
            # Cria a pasta da execução
            run_dir = self.output_dir / extraction_id
            run_dir.mkdir(parents=True, exist_ok=True)
            
            print("Iniciando extração de filmes populares...")
            
            # Primeira requsição para descobrir quantas páginas existem
            first_page = self.client.get_popular_movies(
                  page=1,
                  language=language
            )
            
            self._validate_response(first_page)
            
            total_pages = int(first_page.get("total_pages", 1))
            total_results = int(first_page.get("total_results", 0))
            
            # Respeita o limite definido pelo usuário e pela API
            pages_to_extract = min(
                  max_pages,
                  total_pages,
                  self.MAX_API_PAGES
            )
            
            extracted_movies = 0
            saved_files = []
            
            # Percorre as páginas e salva cada resposta
            for page_number in range(1, pages_to_extract + 1):
                  
                  if page_number == 1:
                        page_data = first_page
                  else:
                        page_data = self.client.get_popular_movies(
                              page=page_number,
                              language=language
                        )
                  
                  self._validate_response(page_data)
                  
                  movies = page_data["results"]
                  
                  file_path = run_dir / f"page_{page_number:03d}.json"
                  
                  with file_path.open("w", encoding="utf-8") as file:
                        json.dump(
                              page_data,
                              file,
                              ensure_ascii=False,
                              indent=4
                        )
                  
                  extracted_movies += len(movies)
                  saved_files.append(str(file_path))
                  
                  print(
                        f"Página {page_number}/{pages_to_extract} salva "
                        f"({len(movies)} filmes)."
                  )
                  
            return {
                  "extraction_id": extraction_id,
                  "pages_extracted": pages_to_extract,
                  "movies_extracted": extracted_movies,
                  "api_total_pages": total_pages,
                  "api_total_results": total_results,
                  "complete": pages_to_extract >= min(
                        total_pages,
                        self.MAX_API_PAGES
                  ),
                  "output_directory": str(run_dir),
                  "files": saved_files
            }
      @staticmethod
      def _validate_response(response):
            """Verifica a estrutura mínima esperada da resposta."""
            
            if not isinstance(response, dict):
                  raise ValueError("A resposta da API não é um objeto JSON válido.")

            if not isinstance(response.get("results"), list):
                  raise ValueError("A resposta da API não contém uma lista de filmes.")
