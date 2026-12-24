-- Enable relationship checks for this SQLite connection.
-- Bu SQLite bağlantısında tablo ilişkilerinin denetlenmesini açar.
PRAGMA foreign_keys = ON;

-- Store registered users and password hashes.
-- Kayıtlı kullanıcıları ve parola özetlerini saklar.
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

-- Store the books in the library.
-- Kütüphanedeki kitapları saklar.
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    publisher TEXT,
    genre TEXT,
    pages INTEGER,
    summary TEXT,
    cover_image TEXT
);

-- Store library members and the user who manages each member.
-- Kütüphane üyelerini ve her üyeyi yöneten kullanıcıyı saklar.
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Store book loans; return_date stays empty until a book is returned.
-- Ödünç kitapları saklar; kitap iade edilene kadar return_date boş kalır.
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    loan_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    return_date TEXT,
    FOREIGN KEY (book_id) REFERENCES books (id),
    FOREIGN KEY (member_id) REFERENCES members (id)
);

-- Store late fees and whether each fee has been paid.
-- Gecikme ücretini ve ücretin ödenip ödenmediğini saklar.
CREATE TABLE IF NOT EXISTS penalties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    loan_id INTEGER NOT NULL,
    amount REAL NOT NULL DEFAULT 0,
    payment_status TEXT NOT NULL DEFAULT 'unpaid'
        CHECK (payment_status IN ('paid', 'unpaid')),
    FOREIGN KEY (loan_id) REFERENCES loans (id)
);