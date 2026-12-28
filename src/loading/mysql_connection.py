import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

def create_connection():
      """Cria uma conexão com o banco de dados MySQL."""
      
      required_variables = [
            "DB_HOST",
            "DB_NAME",
            "DB_USER",
            "DB_PASSWORD"
      ]
      
      missing_variables = [
            missing_variables
            for variable in required_variables
            if not os.getenv(variable)
      ]
      
      if missing_variables:
            raise ValueError(
                  "Variáveis ausentes no arquivo .env: " + ", ".join(missing_variables)
            )
      
      try:
            connection = mysql.connector.connect(
                  host=os.getenv("DB_HOST"),
                  port=int(os.getenv("DB_PORT", "3306")),
                  database=os.getenv("DB_NAME"),
                  user=os.getenv("DB_USER"),
                  password=os.getenv("DB_PASSWORD"),
                  connection_timeout=10
            )
            
            return connection
      
      except ValueError:
            raise ValueError("A porta DB_PORT precisa ser numérica.")
      
      except mysql.connector.Error as error:
            raise RuntimeError(
                  f"Falha ao conectar ao MySQL: {error}"
            ) from error