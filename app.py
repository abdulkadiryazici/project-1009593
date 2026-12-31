import os
import secrets
from uuid import uuid4
from pathlib import Path
import sqlite3
from contextlib import closing
from datetime import date

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db_connection
from helpers import (
    calculate_days_overdue,
    calculate_late_fee,
    login_required,
    linear_search_books,
    missing_fields,
    password_is_valid,
    valid_date,
)


# Create the Flask application.
# Flask uygulamasını oluşturur.
app = Flask(__name__)

# Read a private key from the environment, or create a temporary local key.
# Gizli anahtarı ortam değişkeninden alır; yoksa geçici bir yerel anahtar üretir.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Charge 1 EUR for each overdue day.
# Her gecikme günü için alınacak ücreti belirler.
LATE_FEE_PER_DAY = 1.0


@app.route("/")
def home():
    """Choose the first page for the visitor.
    Ziyaretçi için başlangıç sayfasını seçer.
    """
    # Send signed-in users to the dashboard.
    # Giriş yapan kullanıcıyı kontrol paneline yönlendirir.
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    # Ask signed-out visitors to log in.
    # Oturum açmamış ziyaretçiyi giriş sayfasına yönlendirir.
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """Create an account after validating the form.
    Formu doğruladıktan sonra kullanıcı hesabı oluşturur.
    """
    if request.method == "POST":
        # Read and clean the submitted form values.
        # Gönderilen form değerlerini alır ve temizler.
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Check required fields, email format, and password length.
        # Zorunlu alanları, e-posta biçimini ve parola uzunluğunu denetler.
        if missing_fields({
            "username": username,
            "email": email,
            "password": password,
        }):
            flash("Please complete every field.", "error")
        elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            flash("Enter a valid email address.", "error")
        elif not password_is_valid(password):
            flash("Password must be at least 8 characters long.", "error")
        else:
            # Open the database and save a password hash, never the plain password.
            # Veritabanını açar ve düz parolayı değil, parola özetini kaydeder.
            with closing(get_db_connection()) as connection:
                try:
                    connection.execute(
                        "INSERT INTO users (username, email, password_hash) "
                        "VALUES (?, ?, ?)",
                        (
                            username,
                            email,
                            generate_password_hash(password),
                        ),
                    )
                    connection.commit()
                except sqlite3.IntegrityError:
                    # The database rejects duplicate usernames or emails.
                    # Veritabanı yinelenen kullanıcı adlarını veya e-postaları reddeder.
                    flash(
                        "That username or email is already registered.",
                        "error",
                    )
                else:
                    flash("Account created. Please log in.", "success")
                    return redirect(url_for("login"))

        return render_template("register.html")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Verify a password and start a user session.
    Parolayı doğrular ve kullanıcı oturumu başlatır.
    """
    if request.method == "POST":
        # Accept either the username or the email address.
        # Kullanıcı adı veya e-posta adresini kabul eder.
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")

        if not identity or not password:
            flash("Enter your username or email and password.", "error")
            return render_template("login.html")

        # Use placeholders to safely search for the account.
        # Hesabı güvenli biçimde aramak için parametre yer tutucuları kullanır.
        with closing(get_db_connection()) as connection:
            user = connection.execute(
                "SELECT * FROM users WHERE username = ? OR email = ?",
                (identity, identity.lower()),
            ).fetchone()

        # Compare the submitted password with the stored password hash.
        # Gönderilen parolayı saklanan parola özetiyle karşılaştırır.
        if user is None or not check_password_hash(
            user["password_hash"],
            password,
        ):
            flash("The username, email, or password is incorrect.", "error")
            return render_template("login.html")

        # Store only the account details needed for the session.
        # Oturumda yalnızca gereken hesap bilgilerini saklar.
        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    """Clear the current user session.
    Geçerli kullanıcı oturumunu temizler.
    """
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    """Show a summary of library records.
    Kütüphane kayıtlarının özetini gösterir.
    """
    # Count records for the dashboard; JOIN connects loans to members.
    # Paneldeki kayıtları sayar; JOIN ödünç kayıtlarını üyelerle bağlar.
    with closing(get_db_connection()) as connection:
        book_count = connection.execute(
            "SELECT COUNT(*) FROM books"
        ).fetchone()[0]

        member_count = connection.execute(
            "SELECT COUNT(*) FROM members WHERE user_id = ?",
            (session["user_id"],),
        ).fetchone()[0]

        loan_count = connection.execute(
            "SELECT COUNT(*) FROM loans "
            "JOIN members ON loans.member_id = members.id "
            "WHERE members.user_id = ?",
            (session["user_id"],),
        ).fetchone()[0]

        overdue_count = connection.execute(
            "SELECT COUNT(*) FROM loans "
            "JOIN members ON loans.member_id = members.id "
            "WHERE members.user_id = ? "
            "AND loans.return_date IS NULL "
            "AND loans.due_date < date('now')",
            (session["user_id"],),
        ).fetchone()[0]

        # Count this user's loans by month for the bar chart.
        # Çubuk grafik için bu kullanıcının ödünçlerini aya göre sayar.
        monthly_rows = connection.execute(
            "SELECT strftime('%Y-%m', loans.loan_date) AS month, COUNT(*) AS total "
            "FROM loans JOIN members ON loans.member_id = members.id "
            "WHERE members.user_id = ? "
            "AND loans.loan_date >= date('now', 'start of month', '-5 months') "
            "GROUP BY strftime('%Y-%m', loans.loan_date) ORDER BY month",
            (session["user_id"],),
        ).fetchall()

        # Split the loans into active and returned groups for the donut chart.
        # Halka grafik için ödünçleri aktif ve iade edilmiş olarak ayırır.
        loan_status = connection.execute(
            "SELECT SUM(CASE WHEN loans.return_date IS NULL THEN 1 ELSE 0 END) AS active, "
            "SUM(CASE WHEN loans.return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned "
            "FROM loans JOIN members ON loans.member_id = members.id "
            "WHERE members.user_id = ?",
            (session["user_id"],),
        ).fetchone()

    return render_template(
        "dashboard.html",
        book_count=book_count,
        member_count=member_count,
        loan_count=loan_count,
        overdue_count=overdue_count,
        chart_labels=[row["month"] for row in monthly_rows],
        chart_values=[row["total"] for row in monthly_rows],
        active_loans=loan_status["active"] or 0,
        returned_loans=loan_status["returned"] or 0,
    )



# Save a selected cover and return its filename.
# Seçilen kapağı kaydeder ve dosya adını döndürür.
def save_book_cover(upload):
    """Save an optional book cover. / İsteğe bağlı kitap kapağını kaydeder."""
    if not upload or not upload.filename:
        return None

    extension = Path(upload.filename).suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Choose a JPG, PNG or WebP image.")

    image_data = upload.read(5 * 1024 * 1024 + 1)
    if not image_data or len(image_data) > 5 * 1024 * 1024:
        raise ValueError("Choose a non-empty image smaller than 5 MB.")

    image_folder = Path(app.static_folder) / "images"
    image_folder.mkdir(parents=True, exist_ok=True)
    filename = uuid4().hex + extension
    (image_folder / filename).write_bytes(image_data)
    return filename


@app.route("/books", methods=["GET", "POST"])
@login_required
def books():
    """Add a book or display the library collection.
    Kitap ekler veya kütüphane koleksiyonunu gösterir.
    """
    if request.method == "POST":
        # Read and validate the book form.
        # Kitap formunu alır ve doğrular.
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        publisher = request.form.get("publisher", "").strip()
        genre = request.form.get("genre", "").strip()
        summary = request.form.get("summary", "").strip()
        cover_image = None
        pages_text = request.form.get("pages", "").strip()

        if missing_fields({"title": title, "author": author}):
            flash("Book title and author are required.", "error")
        elif pages_text and (
            not pages_text.isdigit() or int(pages_text) < 1
        ):
            flash("Pages must be a positive whole number.", "error")
        else:
            pages = int(pages_text) if pages_text else None

            try:
                cover_image = save_book_cover(request.files.get("cover_image"))
            except ValueError as error:
                flash(str(error), "error")
                return redirect(url_for("books"))

            # Save the book using a parameterized SQL query.
            # Kitabı parametreli SQL sorgusuyla kaydeder.
            with closing(get_db_connection()) as connection:
                connection.execute(
                    "INSERT INTO books "
                    "(title, author, publisher, genre, pages, summary, cover_image) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        title,
                        author,
                        publisher or None,
                        genre or None,
                        pages,
                        summary or None,
                        cover_image,
                    ),
                )
                connection.commit()

            flash("Book added.", "success")
            return redirect(url_for("books"))

    # Read the books to display on the page.
    # Sayfada göstermek için kitapları veritabanından okur.
    with closing(get_db_connection()) as connection:
        book_list = connection.execute(
            "SELECT id, title, author, publisher, genre, pages, summary, cover_image "
            "FROM books ORDER BY title"
        ).fetchall()

    return render_template("books.html", books=book_list)


@app.route("/books/<int:book_id>/edit", methods=["POST"])
@login_required
def edit_book(book_id):
    """Update a book's details.
    Kitap bilgilerini günceller.
    """
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    cover_image = None
    if missing_fields({"title": title, "author": author}):
        flash("Title and author are required.", "error")
    else:
        # Keep the old cover when no new image is selected.
        # Yeni fotoğraf seçilmediyse eski kapağı korur.
        try:
            cover_image = save_book_cover(request.files.get("cover_image"))
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("books"))

        # Update only the book with the matching ID.
        # Yalnızca eşleşen kimlikteki kitabı günceller.
        with closing(get_db_connection()) as connection:
            connection.execute(
                "UPDATE books "
                "SET title = ?, author = ?, publisher = ?, genre = ?, summary = ?, cover_image = COALESCE(?, cover_image) "
                "WHERE id = ?",
                (
                    title,
                    author,
                    request.form.get("publisher", "").strip() or None,
                    request.form.get("genre", "").strip() or None,
                    request.form.get("summary", "").strip() or None,
                    cover_image,
                    book_id,
                ),
            )
            connection.commit()

        flash("Book updated.", "success")

    return redirect(url_for("books"))


@app.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
def delete_book(book_id):
    """Delete a book when no loan refers to it.
    Ödünç kaydı olmayan kitabı siler.
    """
    with closing(get_db_connection()) as connection:
        try:
            connection.execute(
                "DELETE FROM books WHERE id = ?",
                (book_id,),
            )
            connection.commit()
            flash("Book deleted.", "success")
        except sqlite3.IntegrityError:
            # Keep books that are part of loan history.
            # Ödünç geçmişinde bulunan kitapların silinmesini engeller.
            flash(
                "This book has loan records and cannot be deleted.",
                "error",
            )

    return redirect(url_for("books"))


@app.route("/search")
@login_required
def search():
    """Find books using the linear search helper.
    Doğrusal arama yardımcısıyla kitapları bulur.
    """
    term = request.args.get("q", "").strip()

    # Read the collection, then search its titles and authors.
    # Koleksiyonu okur, sonra başlık ve yazarlarda arama yapar.
    with closing(get_db_connection()) as connection:
        all_books = connection.execute(
            "SELECT id, title, author, publisher, genre, pages, summary, cover_image "
            "FROM books"
        ).fetchall()

    matches = linear_search_books(all_books, term) if term else []
    return render_template(
        "search.html",
        books=matches,
        term=term,
    )


@app.route("/members", methods=["GET", "POST"])
@login_required
def members():
    """Add or display members managed by this user.
    Bu kullanıcının yönettiği üyeleri ekler veya gösterir.
    """
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip() or None
        phone = request.form.get("phone", "").strip() or None

        if not name:
            flash("Member name is required.", "error")
        else:
            # Link the new member to the signed-in account.
            # Yeni üyeyi giriş yapan hesaba bağlar.
            with closing(get_db_connection()) as connection:
                connection.execute(
                    "INSERT INTO members (user_id, name, email, phone) "
                    "VALUES (?, ?, ?, ?)",
                    (session["user_id"], name, email, phone),
                )
                connection.commit()

            flash("Member added.", "success")
            return redirect(url_for("members"))

    with closing(get_db_connection()) as connection:
        member_list = connection.execute(
            "SELECT id, name, email, phone FROM members "
            "WHERE user_id = ? ORDER BY name",
            (session["user_id"],),
        ).fetchall()

    return render_template("members.html", members=member_list)


@app.route("/members/<int:member_id>/edit", methods=["POST"])
@login_required
def edit_member(member_id):
    """Update a member owned by the current user.
    Geçerli kullanıcının üyesini günceller.
    """
    name = request.form.get("name", "").strip()

    if not name:
        flash("Member name is required.", "error")
    else:
        # Check both the member ID and its owning user.
        # Üye kimliğini ve onu yöneten kullanıcıyı birlikte denetler.
        with closing(get_db_connection()) as connection:
            connection.execute(
                "UPDATE members SET name = ?, email = ?, phone = ? "
                "WHERE id = ? AND user_id = ?",
                (
                    name,
                    request.form.get("email", "").strip() or None,
                    request.form.get("phone", "").strip() or None,
                    member_id,
                    session["user_id"],
                ),
            )
            connection.commit()

        flash("Member updated.", "success")

    return redirect(url_for("members"))


@app.route("/members/<int:member_id>/delete", methods=["POST"])
@login_required
def delete_member(member_id):
    """Delete a member when no loan refers to them.
    Ödünç kaydı olmayan üyeyi siler.
    """
    with closing(get_db_connection()) as connection:
        try:
            connection.execute(
                "DELETE FROM members WHERE id = ? AND user_id = ?",
                (member_id, session["user_id"]),
            )
            connection.commit()
            flash("Member deleted.", "success")
        except sqlite3.IntegrityError:
            flash(
                "This member has loan records and cannot be deleted.",
                "error",
            )

    return redirect(url_for("members"))


@app.route("/loans", methods=["GET", "POST"])
@login_required
def loans():
    """Create a loan or display this user's loans.
    Ödünç kaydı oluşturur veya kullanıcının kayıtlarını gösterir.
    """
    if request.method == "POST":
        book_id = request.form.get("book_id", "")
        member_id = request.form.get("member_id", "")
        loan_date = request.form.get("loan_date", "")
        due_date = request.form.get("due_date", "")

        # Check IDs and dates before inserting a loan.
        # Ödünç kaydı eklemeden önce kimlikleri ve tarihleri kontrol eder.
        if (
            not book_id.isdigit()
            or not member_id.isdigit()
            or not valid_date(loan_date)
            or not valid_date(due_date)
        ):
            flash("Choose a book and member, and enter valid dates.", "error")
        elif due_date < loan_date:
            flash("The due date cannot be before the loan date.", "error")
        else:
            with closing(get_db_connection()) as connection:
                member = connection.execute(
                    "SELECT id FROM members WHERE id = ? AND user_id = ?",
                    (int(member_id), session["user_id"]),
                ).fetchone()

                # A book with an unreturned loan is not available.
                # İade edilmemiş ödünç kaydı olan kitap kullanılabilir değildir.
                available = connection.execute(
                    "SELECT books.id FROM books WHERE books.id = ? "
                    "AND NOT EXISTS (SELECT 1 FROM loans "
                    "WHERE loans.book_id = books.id "
                    "AND loans.return_date IS NULL)",
                    (int(book_id),),
                ).fetchone()

                if not member or not available:
                    flash(
                        "Select one of your members and an available book.",
                        "error",
                    )
                else:
                    connection.execute(
                        "INSERT INTO loans "
                        "(book_id, member_id, loan_date, due_date) "
                        "VALUES (?, ?, ?, ?)",
                        (int(book_id), int(member_id), loan_date, due_date),
                    )
                    connection.commit()
                    flash("Loan recorded.", "success")
                    return redirect(url_for("loans"))

    # Load books, members, and loan history for the page.
    # Sayfa için kitapları, üyeleri ve ödünç geçmişini yükler.
    with closing(get_db_connection()) as connection:
        book_list = connection.execute(
            "SELECT books.id, books.title FROM books "
            "WHERE NOT EXISTS (SELECT 1 FROM loans "
            "WHERE loans.book_id = books.id AND loans.return_date IS NULL) "
            "ORDER BY books.title"
        ).fetchall()

        member_list = connection.execute(
            "SELECT id, name FROM members WHERE user_id = ? ORDER BY name",
            (session["user_id"],),
        ).fetchall()

        loan_list = connection.execute(
            "SELECT loans.id, books.title, members.name, loans.loan_date, "
            "loans.due_date, loans.return_date "
            "FROM loans JOIN books ON books.id = loans.book_id "
            "JOIN members ON members.id = loans.member_id "
            "WHERE members.user_id = ? ORDER BY loans.due_date DESC",
            (session["user_id"],),
        ).fetchall()

    return render_template(
        "loans.html",
        books=book_list,
        members=member_list,
        loans=loan_list,
        today=date.today().isoformat(),
    )


@app.route("/loans/<int:loan_id>/return", methods=["POST"])
@login_required
def return_loan(loan_id):
    """Record a return and add a fee if the book is late.
    İadeyi kaydeder ve kitap gecikmişse ceza ekler.
    """
    today = date.today()

    with closing(get_db_connection()) as connection:
        loan = connection.execute(
            "SELECT loans.id, loans.due_date FROM loans "
            "JOIN members ON members.id = loans.member_id "
            "WHERE loans.id = ? AND members.user_id = ? "
            "AND loans.return_date IS NULL",
            (loan_id, session["user_id"]),
        ).fetchone()

        if not loan:
            flash("Loan not found or already returned.", "error")
        else:
            due_date = date.fromisoformat(loan["due_date"])
            late_days = calculate_days_overdue(due_date, today)

            # Save the return date.
            # İade tarihini kaydeder.
            connection.execute(
                "UPDATE loans SET return_date = ? WHERE id = ?",
                (today.isoformat(), loan_id),
            )

            if late_days:
                fee = calculate_late_fee(late_days, LATE_FEE_PER_DAY)

                # Store the fee as unpaid until the user marks it paid.
                # Kullanıcı ödenmiş olarak işaretleyene kadar ücreti ödenmedi kaydeder.
                connection.execute(
                    "INSERT INTO penalties "
                    "(loan_id, amount, payment_status) "
                    "VALUES (?, ?, 'unpaid')",
                    (loan_id, fee),
                )
                flash(f"Book returned. Late fee: {fee:.2f} EUR.", "success")
            else:
                flash("Book returned on time.", "success")

            connection.commit()

    return redirect(url_for("loans"))


@app.route("/overdue")
@login_required
def overdue():
    """List books whose due dates have passed.
    Teslim tarihi geçmiş kitapları listeler.
    """
    today = date.today()

    with closing(get_db_connection()) as connection:
        rows = connection.execute(
            "SELECT loans.id, books.title, members.name, loans.due_date "
            "FROM loans JOIN books ON books.id = loans.book_id "
            "JOIN members ON members.id = loans.member_id "
            "WHERE members.user_id = ? AND loans.return_date IS NULL "
            "AND loans.due_date < ? ORDER BY loans.due_date",
            (session["user_id"], today.isoformat()),
        ).fetchall()

    # Add the number of overdue days to each loan.
    # Her ödünç kaydına geciken gün sayısını ekler.
    overdue_loans = []
    for row in rows:
        loan = dict(row)
        loan["days_overdue"] = calculate_days_overdue(
            date.fromisoformat(row["due_date"]),
            today,
        )
        # Show the fee that has built up so far for this unreturned book.
        # İade edilmemiş bu kitap için şu ana kadar biriken ücreti gösterir.
        loan["late_fee"] = calculate_late_fee(
            loan["days_overdue"],
            LATE_FEE_PER_DAY,
        )
        overdue_loans.append(loan)

    return render_template(
        "overdue.html",
        loans=overdue_loans,
        fee_per_day=LATE_FEE_PER_DAY,
    )


@app.route("/penalties")
@login_required
def penalties():
    """Show fees linked to this user's loans.
    Kullanıcının ödünç kayıtlarına bağlı cezaları gösterir.
    """
    today = date.today()
    with closing(get_db_connection()) as connection:
        penalty_list = connection.execute(
            "SELECT penalties.id, penalties.amount, "
            "penalties.payment_status, books.title, members.name "
            "FROM penalties JOIN loans ON loans.id = penalties.loan_id "
            "JOIN books ON books.id = loans.book_id "
            "JOIN members ON members.id = loans.member_id "
            "WHERE members.user_id = ? ORDER BY penalties.id DESC",
            (session["user_id"],),
        ).fetchall()

        # Find overdue loans that have not been returned and have no final fee yet.
        # Henüz iade edilmeyen ve kesin ceza kaydı olmayan gecikmiş ödünçleri bulur.
        overdue_rows = connection.execute(
            "SELECT loans.id, loans.due_date, books.title, members.name "
            "FROM loans JOIN books ON books.id = loans.book_id "
            "JOIN members ON members.id = loans.member_id "
            "WHERE members.user_id = ? AND loans.return_date IS NULL "
            "AND loans.due_date < ? ORDER BY loans.due_date",
            (session["user_id"], today.isoformat()),
        ).fetchall()

    # Calculate the current fee; it becomes a saved penalty on return.
    # Geçerli ücreti hesaplar; kitap iade edilince kalıcı ceza kaydı olur.
    accruing_fees = []
    for row in overdue_rows:
        late_days = calculate_days_overdue(date.fromisoformat(row["due_date"]), today)
        fee = calculate_late_fee(late_days, LATE_FEE_PER_DAY)
        accruing_fees.append({
            "title": row["title"],
            "name": row["name"],
            "due_date": row["due_date"],
            "days_overdue": late_days,
            "amount": fee,
        })

    return render_template(
        "penalties.html",
        penalties=penalty_list,
        accruing_fees=accruing_fees,
        fee_per_day=LATE_FEE_PER_DAY,
    )


@app.route("/penalties/<int:penalty_id>/pay", methods=["POST"])
@login_required
def pay_penalty(penalty_id):
    """Mark a fee as paid. / Ceza ücretini ödenmiş olarak işaretler."""
    with closing(get_db_connection()) as connection:
        connection.execute(
            "UPDATE penalties SET payment_status = 'paid' "
            "WHERE id = ? AND loan_id IN ("
            "SELECT loans.id FROM loans "
            "JOIN members ON members.id = loans.member_id "
            "WHERE members.user_id = ?)",
            (penalty_id, session["user_id"]),
        )
        connection.commit()

    flash("Payment status updated.", "success")
    return redirect(url_for("penalties"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Show or update the signed-in user's details.
    Giriş yapan kullanıcının bilgilerini gösterir veya günceller.
    """
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()

        # Check that both profile fields contain valid values.
        # Profil alanlarının dolu ve geçerli olduğunu denetler.
        if missing_fields({"username": username, "email": email}):
            flash("Username and email are required.", "error")
        elif "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            flash("Enter a valid email address.", "error")
        else:
            # Update only the account belonging to the current session.
            # Yalnızca mevcut oturuma ait hesabı günceller.
            with closing(get_db_connection()) as connection:
                try:
                    connection.execute(
                        "UPDATE users SET username = ?, email = ? WHERE id = ?",
                        (username, email, session["user_id"]),
                    )
                    connection.commit()
                except sqlite3.IntegrityError:
                    flash("That username or email is already in use.", "error")
                else:
                    session["username"] = username
                    flash("Profile updated.", "success")
                    return redirect(url_for("profile"))

    with closing(get_db_connection()) as connection:
        user = connection.execute(
            "SELECT username, email FROM users WHERE id = ?",
            (session["user_id"],),
        ).fetchone()

    return render_template("profile.html", user=user)


if __name__ == "__main__":
    # Start the local server when this file is run directly.
    # Dosya doğrudan çalıştırılırsa yerel sunucuyu başlatır.
    app.run(debug=True)
