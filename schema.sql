PRAGMA foreign_keys = ON;

-- Store registered accounts and password hashes.
-- Kayıtlı hesapları ve parola özetlerini saklar.
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

-- Store the library collection and optional cover filename.
-- Kütüphane koleksiyonunu ve isteğe bağlı kapak dosyası adını saklar.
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

-- Link each member to the account that manages them.
-- Her üyeyi onu yöneten kullanıcı hesabına bağlar.
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Connect a borrowed book to a member and its dates.
-- Ödünç kitabı üyeye ve ödünç/iade tarihlerine bağlar.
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

-- Record a late fee and its payment status.
-- Gecikme ücretini ve ödeme durumunu kaydeder.
CREATE TABLE IF NOT EXISTS penalties (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    loan_id INTEGER NOT NULL,
    amount REAL NOT NULL DEFAULT 0,
    payment_status TEXT NOT NULL DEFAULT 'unpaid'
        CHECK (payment_status IN ('paid', 'unpaid')),
    FOREIGN KEY (loan_id) REFERENCES loans (id)
);
