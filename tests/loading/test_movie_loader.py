
import sys
import tempfile
import unittest

from datetime import date
from decimal import Decimal
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from loading.movie_loader import MovieLoader


class FakeCursor:
    """Simula o cursor do MySQL."""

    def __init__(self):
        self.records = []
        self.operation = None
        self.rowcount = 0
        self.executemany_operation = None
        

    def executemany(self, operation, records):
        self.operation = operation
        self.records = list(records)
        self.rowcount = len(self.records)
        self.executemany_operation = operation

    def execute(self, operation):
        self.operation = operation

    def fetchone(self):
        return (len(self.records),)

    def close(self):
        pass


class FakeConnection:
    """Simula uma conexão com o banco de dados."""

    def __init__(self):
        self.fake_cursor = FakeCursor()
        self.committed = False
        self.rolled_back = False
        self.closed = False

    def cursor(self):
        return self.fake_cursor

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def close(self):
        self.closed = True


class TestMovieLoader(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.temp_dir.name) / "movies.csv"

        movies = [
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
                "genre_ids": "[28, 12]",
                "adult": False,
                "video": False
            },
            {
                "id": 102,
                "title": "Drama Exemplo",
                "original_title": "Example Drama",
                "overview": None,
                "release_date": None,
                "popularity": 50.0,
                "vote_average": 7.5,
                "vote_count": 80,
                "original_language": "pt",
                "genre_ids": "[18]",
                "adult": False,
                "video": False
            }
        ]

        pd.DataFrame(movies).to_csv(
            self.csv_path,
            index=False,
            encoding="utf-8"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_loads_csv_and_commits_transaction(self):
        connection = FakeConnection()

        loader = MovieLoader(
            connection_factory=lambda: connection
        )

        result = loader.load_csv(self.csv_path)

        self.assertEqual(result["records_loaded"], 2)
        self.assertEqual(result["affected_rows"], 2)
        self.assertEqual(result["table_total_records"], 2)

        self.assertTrue(connection.committed)
        self.assertFalse(connection.rolled_back)
        self.assertTrue(connection.closed)

        first_record = connection.fake_cursor.records[0]

        self.assertEqual(first_record[0], 101)
        self.assertIsInstance(first_record[0], int)
        self.assertIsInstance(first_record[4], date)
        self.assertIsInstance(first_record[5], Decimal)
        self.assertEqual(first_record[9], "[28, 12]")
        self.assertIs(first_record[10], False)

        second_record = connection.fake_cursor.records[1]

        self.assertIsNone(second_record[3])
        self.assertIsNone(second_record[4])

        self.assertIn(
            "ON DUPLICATE KEY UPDATE",
            connection.fake_cursor.executemany_operation
)

    def test_rejects_duplicate_movie_ids(self):
        df = pd.read_csv(self.csv_path)

        df.loc[1, "id"] = 101

        df.to_csv(
            self.csv_path,
            index=False,
            encoding="utf-8"
        )

        connection = FakeConnection()

        loader = MovieLoader(
            connection_factory=lambda: connection
        )

        with self.assertRaises(ValueError):
            loader.load_csv(self.csv_path)

        self.assertFalse(connection.committed)


if __name__ == "__main__":
    unittest.main()
