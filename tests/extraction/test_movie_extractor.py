
import sys
import tempfile
import unittest

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extraction.movie_extractor import MovieExtractor


class FakeTMDBClient:
    """Simula respostas da API para os testes."""

    def __init__(self):
        self.calls = []

    def get_popular_movies(self, page=1, language="pt-BR"):
        self.calls.append(page)

        return {
            "page": page,
            "total_pages": 2,
            "total_results": 3,
            "results": [
                {"id": page * 100 + 1, "title": f"Filme {page}A"},
                {"id": page * 100 + 2, "title": f"Filme {page}B"}
            ] if page == 1 else [
                {"id": page * 100 + 1, "title": f"Filme {page}A"}
            ]
        }


class TestMovieExtractor(unittest.TestCase):

    def test_extracts_and_saves_pages(self):
        client = FakeTMDBClient()

        with tempfile.TemporaryDirectory() as temp_dir:
            extractor = MovieExtractor(
                client=client,
                output_dir=Path(temp_dir)
            )

            result = extractor.extract_popular_movies(max_pages=2)

            self.assertEqual(result["pages_extracted"], 2)
            self.assertEqual(result["movies_extracted"], 3)
            self.assertTrue(result["complete"])
            self.assertEqual(client.calls, [1, 2])

            output_dir = Path(result["output_directory"])

            self.assertTrue((output_dir / "page_001.json").exists())
            self.assertTrue((output_dir / "page_002.json").exists())

    def test_rejects_invalid_page_limit(self):
        extractor = MovieExtractor(
            client=FakeTMDBClient(),
            output_dir=Path(tempfile.gettempdir())
        )

        with self.assertRaises(ValueError):
            extractor.extract_popular_movies(max_pages=0)

        with self.assertRaises(ValueError):
            extractor.extract_popular_movies(max_pages=501)


if __name__ == "__main__":
    unittest.main()
