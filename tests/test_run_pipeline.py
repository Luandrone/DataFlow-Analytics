
import sys
import unittest

from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from scripts import run_pipeline


class TestRunPipeline(unittest.TestCase):

    def test_pipeline_executes_successfully(self):

        with (
            patch.object(run_pipeline, "MovieExtractor") as extractor_mock,
            patch.object(run_pipeline, "MovieTransformer") as transformer_mock,
            patch.object(run_pipeline, "MovieLoader") as loader_mock
        ):

            extractor_mock.return_value.extract_popular_movies.return_value = {
                "output_directory": "data/raw/test",
                "movies_extracted": 60
            }

            transformer_mock.return_value.transform_directory.return_value = {
                "output_file": "data/processed/test/popular_movies.csv",
                "processed_records": 57
            }

            loader_mock.return_value.load_csv.return_value = {
                "records_loaded": 57,
                "affected_rows": 57,
                "table_total_records": 65
            }

            result = run_pipeline.run_pipeline(
                max_pages=3,
                language="pt-BR"
            )

            extractor_mock.return_value.extract_popular_movies.assert_called_once_with(
                max_pages=3,
                language="pt-BR"
            )

            transformer_mock.return_value.transform_directory.assert_called_once_with(
                "data/raw/test"
            )

            loader_mock.return_value.load_csv.assert_called_once_with(
                "data/processed/test/popular_movies.csv"
            )

            self.assertEqual(result["loading"]["records_loaded"], 57)
            self.assertEqual(result["extraction"]["movies_extracted"], 60)


    def test_pipeline_stops_when_extraction_fails(self):

        with (
            patch.object(run_pipeline, "MovieExtractor") as extractor_mock,
            patch.object(run_pipeline, "MovieTransformer") as transformer_mock,
            patch.object(run_pipeline, "MovieLoader") as loader_mock
        ):

            extractor_mock.return_value.extract_popular_movies.side_effect = (
                RuntimeError("Falha simulada na extração")
            )

            with self.assertRaises(RuntimeError):
                run_pipeline.run_pipeline()

            transformer_mock.assert_not_called()
            loader_mock.assert_not_called()


    def test_pipeline_stops_when_transformation_fails(self):

        with (
            patch.object(run_pipeline, "MovieExtractor") as extractor_mock,
            patch.object(run_pipeline, "MovieTransformer") as transformer_mock,
            patch.object(run_pipeline, "MovieLoader") as loader_mock
        ):

            extractor_mock.return_value.extract_popular_movies.return_value = {
                "output_directory": "data/raw/test",
                "movies_extracted": 60
            }

            transformer_mock.return_value.transform_directory.side_effect = (
                RuntimeError("Falha simulada na transformação")
            )

            with self.assertRaises(RuntimeError):
                run_pipeline.run_pipeline()

            loader_mock.assert_not_called()


    def test_pipeline_stops_when_loading_fails(self):

        with (
            patch.object(run_pipeline, "MovieExtractor") as extractor_mock,
            patch.object(run_pipeline, "MovieTransformer") as transformer_mock,
            patch.object(run_pipeline, "MovieLoader") as loader_mock
        ):

            extractor_mock.return_value.extract_popular_movies.return_value = {
                "output_directory": "data/raw/test",
                "movies_extracted": 60
            }

            transformer_mock.return_value.transform_directory.return_value = {
                "output_file": "data/processed/test/popular_movies.csv",
                "processed_records": 57
            }

            loader_mock.return_value.load_csv.side_effect = (
                RuntimeError("Falha simulada na carga")
            )

            with self.assertRaises(RuntimeError):
                run_pipeline.run_pipeline()

            loader_mock.return_value.load_csv.assert_called_once()


if __name__ == "__main__":
    unittest.main()
