# Library Lending System

**Student Name:** Abdulkadir Yazıcı  
**Student Code:** 1009593

## About the Project

My project is a Library Lending System. It is for books, members, and borrowed books.

Users can sign up and log in. They can see their profile and the books in the library. For each book, they can see the author, publisher, genre, number of pages, and a short summary.

## Main Features

- Sign up and log in
- Profile page
- Add, edit, and delete books
- See book information and covers
- Manage members
- Save borrowed and returned books
- Show late books
- Calculate late fees
- Dashboard with library numbers

## Database Design

I will use SQLite. These are my planned tables:

- **users:** id, username, email, password_hash
- **books:** id, title, author, publisher, genre, pages, summary, cover_image
- **members:** id, user_id, name, email, phone
- **loans:** id, book_id, member_id, loan_date, due_date, return_date
- **penalties:** id, loan_id, amount, payment_status

The tables will be connected using foreign keys. For example, loans will be connected to books and members.

## Planned Routes

- `/register` – Create a new account
- `/login` – Log in
- `/logout` – Log out
- `/dashboard` – Show library information
- `/books` – Show all books
- `/books/add` – Add a new book
- `/members` – Show all members
- `/loans` – Show borrowed books
- `/overdue` – Show late books
- `/profile` – Show user information

## Pages

- **Login and Register:** Users can create an account and log in.
- **Dashboard:** Shows basic library information and numbers.
- **Books:** Shows books, covers, and book details.
- **Members:** Shows library members.
- **Loans:** Shows borrowed and returned books.
- **Overdue Books:** Shows books that are late.
- **Profile:** Shows user information.

## Special Feature

The system checks the return date. If a book is late, the system marks it with a color. Then it calculates the late fee. The fee can be paid or unpaid.

## Technologies

- Python and Flask
- SQLite
- HTML and CSS
- JavaScript

## How to Run

1. Install the packages: `pip install -r requirements.txt`
2. Run the app: `flask run`
3. Open the local address in your browser.

## Demo

Demo video: I will add it later.