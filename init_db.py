import sqlite3
from pathlib import Path


def initialize_database():
    """Create the tables from schema.sql. / schema.sql dosyasındaki tabloları oluşturur."""
    database_path = Path(__file__).with_name("library.db")
    schema_path = Path(__file__).with_name("schema.sql")

    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    with schema_path.open("r", encoding="utf-8") as schema_file:
        connection.executescript(schema_file.read())
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database is ready.")
