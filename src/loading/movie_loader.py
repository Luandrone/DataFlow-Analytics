import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pandas as pd

from loading.mysql_connection import create_connection

class MovieLoader:
      """Carrega os filmes processados para o banco MySQL."""
      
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
      
      INTEGER_COLUMNS = ["id", "vote_count"]
      
      DECIMAL_COLUMNS = ["popularity", "vote_average"]
      
      BOOLEAN_COLUMNS = ["adult", "video"]
      
      UPSERT_SQL = """
            iNSERT INTO movies (
                  id,
                  title,
                  original_title,
                  overview,
                  release_date,
                  popularity,
                  vote_average,
                  vote_count,
                  original_language,
                  genre_ids,
                  adult,
                  video
            )
            VALUES (
                  %s, %s, %s, %s, %s, %s,
                  %s, %s, %s, %s, %s, %s
            ) AS incoming
            
            ON DUPLICATE KEY UPDATE
                  title = incoming.title,
                  original_title = incoming.original_title,
                  overview = incoming.overview,
                  release_date = incoming.release_date,
                  popularity = incoming.popularity,
                  vote_average = incoming.vote_average,
                  vote_count = incoming.vote_count,
                  original_language = incoming.original_language,
                  genre_ids = incomnig.genre_ids,
                  adult = incoming.adult,
                  video = incoming.video
                  
      """
      
      def __init__(self, connection_factory=None):
            self.connection_factory = (
                  connection_factory or create_connection
            )
      
      def _normalize_value(self, column, value):
            """Converte os valores do Pandas para tipos Python."""
            
            if pd.isna(value):
                  return None
            
            if column in self.INTEGER_COLUMNS:
                  return int(value)
            
            if column in self.DECIMAL_COLUMNS:
                  try:
                        return Decimal(str(value))
                  except InvalidOperation as error:
                        raise ValueError(
                              f"Valor decimal inválido na coluna {column}"
                        ) from error
            
            if column == "release_date":
                  return pd.to_datetime(
                        value,
                        format="%Y-%m-%d",
                        errors="raise"
                  ).date()
            
            if column == "genre_ids":
                  try:
                        genres = json.loads(value)
                  
                  except (json.JSONDecodeError, TypeError) as error:
                        raise ValueError(
                              "Formato JSON inválido na coluna genre_ids."
                        ) from error
                  
                  if not isinstance(genres, list):
                        raise ValueError(
                              "genre_ids precisa conter uma lista JSON."
                        )
                  
                  return json.dumps(genres, ensure_ascii=False)

            if column in self.BOOLEAN_COLUMNS:
                  boolean_value = str(value).strip().lower()
                  
                  if boolean_value in ("true", "1"):
                        return True
                  
                  if boolean_value in ("false", "0"):
                        return False
                  
                  raise ValueError(
                        f"Valor booleano inválido na coluna {column}."
                  )
            
            return str(value)
      
      def load_csv(self, csv_path):
            """Lê o CSV e carrega os filmes no MySQL."""
            
            csv_path = Path(csv_path)
            
            if not csv_path.exists() or not csv_path.is_file():
                  raise FileNotFoundError(
                        f"Arquivo CSV não encontrado: {csv_path}"
                  )      

            try:
                  df = pd.read_csv(
                        csv_path,
                        dtype={
                              "id": "Int64",
                              "vote_count": "Int64",
                              "genre_ids": "string"
                        }
                  )
            
            except pd.errors.EmptyDataError as error:
                  raise ValueError("O arquivo CSV está vazio.") from error
            
            # 1. Validação das colunas
            missing_columns = [
                  column
                  for column in self.COLUMNS
                  if column not in df.columns
            ]
            
            if missing_columns:
                  raise ValueError(
                        f"Colunas ausentes no CSV: {missing_columns}"
                  )
            
            if df.empty:
                  raise ValueError("O CSV não possui registros.")
            
            # 2. Validação dos campos obrigatórios
            if df["id"].isna().any() or df["title"].isna().any():
                  raise ValueError(
                        "Existem filmes sem identifiacdor ou título."
                  )
            
            if df["id"].duplicated().any():
                  raise ValueError(
                        "O CSV contém identificadores de filmes duplicados."
                  )
            
            # 3. Preparação dos registros
            records = []
            
            for row in df[self.COLUMNS].itertuples(
                  index=False,
                  name=None
            ):
                  record = tuple(
                        self._normalize_value(column, value)
                        for column, value in zip(self.COLUMNS, row)
                  )
                  
                  records.append(record)
            
            # 4. Conexão com o MySQL
            connection = None
            cursor = None
            
            try:
                  connection = self.connection_factory()
                  cursor = connection.cursor()
                  
                  # 5. Inserção ou atualização em Lote
                  cursor.executemany(
                        self.UPSERT_SQL,
                        records
                  )
                  
                  affected_rows = cursor.rowcount
                  
                  # 6. Confirmação da transação
                  connection.commit()
                  
                  # 7. Consulta da quantidade total na tabela
                  cursor.execute("SELECT COUNT(*) FROM movies")
                  
                  table_total_records = cursor.fetchone()[0]
                  
                  return {
                        "records_loaded": len(records),
                        "affected_rows": table_total_records,
                        "table_total_records": table_total_records,
                        "csv_file": str(csv_path)
                  }
                  
            except Exception as error:
                  if connection is not None:
                        connection.rollback()
                        
                  raise RuntimeError(
                        f"Falha durante a carga dos filmes: {error}"
                  ) from error
                  
            finally:
                  if cursor is not None:
                        cursor.close()
                        
                  if connection is not None:
                        connection.close()
                  