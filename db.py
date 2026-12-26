import sqlite3
from pathlib import Path


def get_db_connection():
    """Open the library database. / Kütüphane veritabanına bağlanır."""
    database_path = Path(__file__).with_name("library.db")
    connection = sqlite3.connect(database_path)
    # Keep rows readable by column name. / Satırları sütun adıyla okunabilir yapar.
    connection.row_factory = sqlite3.Row
    # Check table relationships on every connection. / Her bağlantıda tablo ilişkilerini denetler.
    connection.execute("PRAGMA foreign_keys = ON")
    return connection
