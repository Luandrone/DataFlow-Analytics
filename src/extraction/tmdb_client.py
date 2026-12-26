import os
import requests

from dotenv import load_dotenv

load_dotenv()

class TMDBClient:
      """Cliente responsável pela comunicação com a API do TMDB."""
      
      BASE_URL = "https://api.themoviedb.org/3"
      
      def __init__(self):
            self.token = os.getenv("TMDB_ACCESS_TOKEN")
            
            if not self.token:
                  raise ValueError(
                        "Token não encontrado. Verifique o arquivo .env."
                  )
            
            self.headers = {
                  "Authorization": f"Bearer {self.token}",
                  "accept": "application/json"
            }
      
      def get_popular_movies(self, page=1, language="pt-BR"):
            """Busca filmes populares na API do TMDB."""
            
            endpoint = f"{self.BASE_URL}/movie/popular"
            
            params = {
                  "language": language,
                  "page": page
            }
            
            try:
                  response = requests.get(
                        endpoint,
                        headers=self.headers,
                        params=params,
                        timeout=30
                  )
                  
                  response.raise_for_status()
                  
                  return response.json()
            
            except requests.exceptions.Timeout as error:
                  raise RuntimeError(
                        "Tempo limite excedido ao consultar o TMDB."
                  ) from error
            
            except requests.exceptions.HTTPError as error:
                  raise RuntimeError(
                        f"Erro HTTP ao consultar o TMDB: {error}"
                  ) from error
            
            except requests.exceptions.RequestException as error:
                  raise RuntimeError(
                        f"Falha na comunicação com o TMDB: {error}"
                  ) from error