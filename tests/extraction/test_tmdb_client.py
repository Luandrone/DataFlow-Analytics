
import sys
from pathlib import Path

# Localiza a raiz do projeto
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Adiciona a pasta src ao caminho de importação
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extraction.tmdb_client import TMDBClient


def main():
    """Testa a conexão com a API do TMDB."""

    try:
        client = TMDBClient()

        print("Conectando ao TMDB...")

        data = client.get_popular_movies()

        print("\nConexão realizada com sucesso!")
        print(f"Total de filmes encontrados: {data['total_results']}")

        movies = data.get("results", [])

        print("\nPrimeiros cinco filmes:")

        for movie in movies[:5]:
            print(
                f"- {movie['title']} | "
                f"Avaliação: {movie['vote_average']}"
            )

    except (ValueError, RuntimeError, KeyError) as error:
        print(f"\nErro durante o teste: {error}")


if __name__ == "__main__":
    main()
