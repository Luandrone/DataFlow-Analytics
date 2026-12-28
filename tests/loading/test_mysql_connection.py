
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_ROOT / "src"))

from loading.mysql_connection import create_connection


def main():
    connection = None
    cursor = None

    try:
        print("Conectando ao MySQL...")

        connection = create_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT DATABASE(), VERSION()")

        database, version = cursor.fetchone()

        print("\nConexão realizada com sucesso!")
        print(f"Banco conectado: {database}")
        print(f"Versão do MySQL: {version}")

    except (ValueError, RuntimeError) as error:
        print(f"\nErro na conexão: {error}")
        raise SystemExit(1)

    finally:
        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    main()
