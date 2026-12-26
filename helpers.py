from functools import wraps
from datetime import date

from flask import redirect, session, url_for


def login_required(view_function):
    """Protect a page from signed-out visitors. / Giriş yapmamış ziyaretçileri sayfadan korur."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        """Check the session before opening a page. / Sayfayı açmadan önce oturumu denetler."""

        if session.get("user_id") is None:
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return wrapped_view


def missing_fields(values):
    """Return names of empty form fields. / Boş form alanlarının adlarını döndürür."""

    return [name for name, value in values.items() if not value.strip()]


def password_is_valid(password):
    """Require a password with at least eight characters. / En az sekiz karakterli parola ister."""

    return len(password) >= 8


def valid_date(value):
    """Check an ISO date from a form. / Formdan gelen ISO tarihini denetler."""

    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


def calculate_days_overdue(due_date, today):
    """Count late days. / Gecikme gün sayısını hesaplar."""

    return max((today - due_date).days, 0)


def calculate_late_fee(days_overdue, fee_per_day):
    """Calculate the late fee. / Gecikme ücretini hesaplar."""

    return round(days_overdue * fee_per_day, 2)


def linear_search_books(books, search_term):
    """Find matching books. / Aramaya uygun kitapları bulur."""

    term = search_term.casefold()
    matches = []

    for book in books:
        if (
            term in book["title"].casefold()
            or term in book["author"].casefold()
        ):
            matches.append(book)

    return matches