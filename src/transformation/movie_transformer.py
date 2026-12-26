import json
from pathlib import Path

import pandas as pd

class MovieTransformer:
      """Responsável pela transformação dos dados brutos de filmes."""
      
      COLUMNS = [
            "id",
            "title",
            "original_title",
            "overview",
            "release_date",
            "popularity",
            "vote_average",
            "vote_count",
            "original_language",
            "genre_ids",
            "adult",
            "video"
      ]
      
      TEXT_COLUMNS = [
            "title",
            "original_title",
            "overview",
            "original_language"
      ]
      
      INTEGER_COLUMNS = [
            "id",
            "vote_count"
      ]
      
      FLOAT_COLUMNS = [
            "popularity",
            "vote_average"
      ]
      
      BOOLEAN_COLUMNS = [
            "adult",
            "video"
      ]
      
      def __init__(self, output_dir=None):
            project_root = Path(__file__).resolve().parents[2]
            
            self.project_root = project_root
            self.output_dir = (
                  Path(output_dir)
                  if output_dir
                  else project_root / "data" / "processed" / "tmdb" / "popular_movies"
            )
      
      def transform_directory(self, input_dir):
            """
            Lê os arquivos JSON de uma extração e gera um CSV tratado. 
            """
            
            input_path = Path(input_dir)
            
            if not input_path.is_absolute():
                  input_path = self.project_root / input_path
                  
            if not input_path.exists() or not input_path.is_dir():
                  raise FileNotFoundError(
                        f"Diretório de entrada não encontrado: {input_path}"
                  )
            
            json_files = sorted(input_path.glob("page_*.json"))
            
            if not json_files:
                  raise FileNotFoundError(
                        f"Nenhum arquivo page_*.json encontrado em {input_path}"
                  )
            
            records = []
            
            # 1. Leitura dos arquivos brutos
            for file_path in json_files:
                  try:
                        with file_path.open("r", encoding="utf-8") as file:
                              page_data = json.load(file)
                  
                  except json.JSONDecodeError as error:
                        raise ValueError(
                              f"JSON inválido no arquivo {file_path.name}"
                        ) from error
                  
                  if not isinstance(page_data, dict):
                        raise ValueError(
                              f"Formato inválido no arquivo {file_path.name}"
                        )
                  
                  movies = page_data.get("results")
                  
                  if not isinstance(movies, list):
                        raise ValueError(
                              f"Lista de filmes não encontrada em {file_path.name}"
                        )
                  
                  if not all(isinstance(movie, dict) for movie in movies):
                        raise ValueError(
                              f"Existem registros inválidos em {file_path.name}"
                        )
                  
                  records.extend(movies)
                  
            if not records:
                  raise ValueError("Nenhum filme encontrado nos arquivos JSON.")
            
            raw_records = len(records)
            
            # 2. Criação do DataFrame
            df = pd.DataFrame(records)
            
            # Garante que todas as colunas esperadas existam
            for column in self.COLUMNS:
                  if column not in df.columns:
                        df[column] = pd.NA
            
            # Mantém somente as colunas definidas no nosso modelo
            df = df[self.COLUMNS].copy()
            
            # 3. Limpeza dos campos de texto
            for column in self.TEXT_COLUMNS:
                  df[column] = (
                        df[column]
                        .astype("string")
                        .str.strip()
                        .replace("", pd.NA)
                  )
            
            # 4. Conversão dos campos numéricos
            for column in self.INTEGER_COLUMNS:
                  df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                  ).astype("Int64")
            
            for column in self.FLOAT_COLUMNS:
                  df[column] = pd.to_numeric(
                        df[column],
                        errors="coerce"
                  ).astype("Float64")
            
            # 5. Padronização das datas
            dates = pd.to_datetime(
                  df["release_date"],
                  format="%Y-%m-%d",
                  errors="coerce"
            )
            
            df["release_date"] = dates.dt.strftime("%Y-%m-%d")
            
            # 6. Normalização dos gêneros para armazemamento em CSV
            def serialize_genres(value):
                  if value is None or value is pd.NA:
                        return pd.NA

                  if isinstance(value, (list, dict)):
                        return json.dumps(value, ensure_ascii=False)

                  if pd.isna(value):
                        return pd.NA

                  return json.dumps(value, ensure_ascii=False)
            
            df["genre_ids"] = df["genre_ids"].apply(serialize_genres)
            
            # 7. Conversão dos campos booleanos
            for column in self.BOOLEAN_COLUMNS:
                  df[column] = df[column].astype("boolean")
                  
            # 8 . Remoção de registros sem identificador ou título
            invalid_mask = df["id"].isna() | df["title"].isna()
            invalid_records_removed = int(invalid_mask.sum())
            
            df = df.loc[~invalid_mask].copy()
            
            # 9. Identificação e remoção de duplicidades
            duplicate_records_removed = int(
                  df.duplicated(subset=["id"]).sum()
            )
            
            df = df.drop_duplicates(
                  subset=["id"],
                  keep="first"
            ).reset_index(drop=True)
            
            if df.empty:
                  raise ValueError(
                        "Nenhum registro válido restou após a transformação."
                  )
            
            # 10. Contagem de valores ausentes
            missing_values = {
                  column: int(count)
                  for column, count in df.isna().sum().items()
                  if count > 0
            }
            
            # 11. Criação da pasta de saída
            run_output_dir = self.output_dir / input_path.name
            run_output_dir.mkdir(parents=True, exist_ok=True)
            
            output_file = run_output_dir / "popular_movies.csv"
            
            # 12. Exportação do DataFrame
            df.to_csv(
                  output_file,
                  index=False,
                  encoding="utf-8",
                  na_rep=""
            )
            
            # 13. Relatório da transformação
            report = {
                  "input_directory": str(input_path),
                  "input_files": len(json_files),
                  "raw_records": raw_records,
                  "processed_records": len(df),
                  "invalid_records_removed": invalid_records_removed,
                  "duplicate_records_removed": duplicate_records_removed,
                  "missing_values": missing_values,
                  "output_file": str(output_file)
            }
            
            report_file = run_output_dir / "transformation_report.json"
            
            with report_file.open("w", encoding="utf-8") as file:
                  json.dump(
                        report,
                        file,
                        ensure_ascii=False,
                        indent=4
                  )
            
            return report
            