
import json
import sys
import tempfile
import unittest

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from transformation.movie_transformer import MovieTransformer


class TestMovieTransformer(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.base_dir = Path(self.temp_dir.name)
        self.input_dir = self.base_dir / "raw"
        self.output_dir = self.base_dir / "processed"

        self.input_dir.mkdir()

        movies = [
            {
                "id": 101,
                "title": " Filme de Aventura ",
                "original_title": "Adventure Movie",
                "overview": "Uma aventura.",
                "release_date": "2025-01-10",
                "popularity": 120.5,
                "vote_average": 8.2,
                "vote_count": 100,
                "original_language": "en",
                "genre_ids": [28, 12],
                "adult": False,
                "video": False
            },
            {
                "id": 101,
                "title": "Filme de Aventura",
                "original_title": "Adventure Movie",
                "overview": "Uma aventura.",
                "release_date": "2025-01-10",
                "popularity": 120.5,
                "vote_average": 8.2,
                "vote_count": 100,
                "original_language": "en",
                "genre_ids": [28, 12],
                "adult": False,
                "video": False
            },
            {
                "id": 102,
                "title": "Drama Exemplo",
                "original_title": "Example Drama",
                "overview": None,
                "release_date": "",
                "popularity": 50.0,
                "vote_average": 7.5,
                "vote_count": 80,
                "original_language": "pt",
                "genre_ids": [18],
                "adult": False,
                "video": False
            },
            {
                "title": "Registro sem identificador",
                "original_title": "Missing ID",
                "genre_ids": []
            }
        ]

        raw_response = {
            "page": 1,
            "results": movies,
            "total_pages": 1,
            "total_results": 4
        }

        with (self.input_dir / "page_001.json").open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                raw_response,
                file,
                ensure_ascii=False
            )

    def test_removes_movies_with_invalid_ids(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        page_data["results"][0]["id"] = 0

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(
            result["invalid_numeric_values"],
            {"id": 1}
        )

        self.assertEqual(result["invalid_records_removed"], 2)

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        df = pd.read_csv(output_file)

        self.assertNotIn(0, df["id"].tolist())
        self.assertEqual(set(df["id"].tolist()), {101, 102})

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_transforms_and_saves_movies(self):
        transformer = MovieTransformer(
            output_dir=self.output_dir
        )

        result = transformer.transform_directory(
            self.input_dir
        )

        self.assertEqual(result["raw_records"], 4)
        self.assertEqual(result["processed_records"], 2)
        self.assertEqual(result["invalid_records_removed"], 1)
        self.assertEqual(result["duplicate_records_removed"], 1)

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        self.assertTrue(output_file.exists())

        df = pd.read_csv(output_file)

        self.assertEqual(len(df), 2)
        self.assertEqual(df["id"].nunique(), 2)
        self.assertEqual(
            df.loc[0, "title"],
            "Filme de Aventura"
        )
        self.assertEqual(
            df.loc[0, "genre_ids"],
            "[28, 12]"
        )

        self.assertTrue(
            pd.isna(df.loc[1, "release_date"])
        )

    def test_reports_invalid_optional_numeric_values(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        movie = page_data["results"][2]
        movie["popularity"] = -2.0
        movie["vote_average"] = 11.5
        movie["vote_count"] = -5

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(
            result["invalid_numeric_values"],
            {
                "vote_count": 1,
                "popularity": 1,
                "vote_average": 1
            }
        )

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        df = pd.read_csv(output_file)
        movie_102 = df.loc[df["id"] == 102].iloc[0]

        self.assertTrue(pd.isna(movie_102["popularity"]))
        self.assertTrue(pd.isna(movie_102["vote_average"]))
        self.assertTrue(pd.isna(movie_102["vote_count"]))

    def test_reports_invalid_release_dates(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        page_data["results"][2]["release_date"] = "2025-13-40"

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(
            result["invalid_dates"],
            {"release_date": 1}
        )

        self.assertEqual(
            result["missing_values"]["release_date"],
            1
        )

    def test_reports_invalid_genre_ids(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        page_data["results"][2]["genre_ids"] = [18, -1]

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(
            result["invalid_genres"],
            {"genre_ids": 1}
        )

        self.assertEqual(
            result["missing_values"]["genre_ids"],
            1
        )

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        df = pd.read_csv(output_file)

        movie_102 = df.loc[df["id"] == 102].iloc[0]

        self.assertTrue(pd.isna(movie_102["genre_ids"]))

    def test_accepts_empty_genre_ids(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        page_data["results"][2]["genre_ids"] = []

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(result["invalid_genres"], {})

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        df = pd.read_csv(output_file)

        movie_102 = df.loc[df["id"] == 102].iloc[0]

        self.assertEqual(movie_102["genre_ids"], "[]")

    def test_reports_non_list_genre_ids(self):
        input_file = self.input_dir / "page_001.json"

        with input_file.open("r", encoding="utf-8") as file:
            page_data = json.load(file)

        page_data["results"][2]["genre_ids"] = "18"

        with input_file.open("w", encoding="utf-8") as file:
            json.dump(page_data, file, ensure_ascii=False)

        transformer = MovieTransformer(output_dir=self.output_dir)

        result = transformer.transform_directory(self.input_dir)

        self.assertEqual(
            result["invalid_genres"],
            {"genre_ids": 1}
        )

        output_file = (
            self.output_dir
            / self.input_dir.name
            / "popular_movies.csv"
        )

        df = pd.read_csv(output_file)

        movie_102 = df.loc[df["id"] == 102].iloc[0]

        self.assertTrue(pd.isna(movie_102["genre_ids"]))

    def test_rejects_empty_input_directory(self):
        empty_dir = self.base_dir / "empty"
        empty_dir.mkdir()

        transformer = MovieTransformer(
            output_dir=self.output_dir
        )

        with self.assertRaises(FileNotFoundError):
            transformer.transform_directory(empty_dir)


if __name__ == "__main__":
    unittest.main()
