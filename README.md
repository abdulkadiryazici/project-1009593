# Library Lending System

**Student Name:** Abdulkadir Yazıcı  
**Student Code:** 1009593

## About the Project

My project is a Library Lending System. It helps users manage
books, members, and borrowed books.

Users can create an account, log in, add books, and record
loans and returns. The system also shows overdue books and
calculates late fees.

## Main Features

- Register and log in
- View and edit the user profile
- Add, edit, and delete books
- Upload book cover images
- Search books by title or author
- Add and manage library members
- Record loans and returns
- Calculate late fees at 1 EUR per day
- Mark recorded fees as paid
- View dashboard numbers and charts

## Database Design

I use SQLite to store the project data.

The project has five tables.

- **users:** id, username, email, password_hash
- **books:** id, title, author, publisher, genre, pages, summary, cover_image
- **members:** id, user_id, name, email, phone
- **loans:** id, book_id, member_id, loan_date, due_date, return_date
- **penalties:** id, loan_id, amount, payment_status

The loans table connects books and members.
The penalties table connects each fee to a loan.

## Main Routes

- `/register` – Create an account
- `/login` – Log in
- `/logout` – Log out
- `/dashboard` – Show library statistics
- `/books` – Manage books
- `/search` – Search for books
- `/members` – Manage members
- `/loans` – Record loans and returns
- `/overdue` – Show overdue books
- `/penalties` – Show late fees
- `/profile` – View and edit profile information

## Project Files

- `app.py` – Contains the Flask routes and application logic.
- `db.py` – Opens the SQLite database connection.
- `init_db.py` – Creates the database tables.
- `schema.sql` – Defines the database tables.
- `helpers.py` – Contains reusable functions.
- `templates/` – Contains the HTML pages.
- `static/styles.css` – Controls the page appearance.
- `static/script.js` – Draws charts and shows delete confirmations.
- `static/images/` – Stores book cover images.
- `requirements.txt` – Lists the required Python packages.
- `README.md` – Explains the project and how to run it.

## Search Algorithm

I use linear search to find books.

The function checks each book's title and author.
If the search text matches, the book is added to the
results list.

## Special Feature

The system calculates a late fee when a book is returned
after its due date.

For example, if a book is returned 3 days late, the fee
is 3 EUR.

The user can mark the fee as paid. The application records
the payment status.

## Dashboard

The dashboard shows the number of books, members, loans,
and overdue loans.

It also displays monthly loans and a chart comparing
active and returned loans.

## Technologies

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

## How to Run

1. Install the required packages.

   `pip install -r requirements.txt`

2. Create the database tables.

   `python init_db.py`

3. Start the application.

   `flask run`

4. Open the address shown in the terminal.

## Demo Video

[Watch the demo video](https://www.youtube.com/watch?v=oMRfBMcUNlo)
