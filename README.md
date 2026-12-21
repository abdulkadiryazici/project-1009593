# Library Lending System
Abdulkadir Yazıcı - 1009593

## Description
This is a library system. The user can easily see late fees and read
book descriptions. It is a website that makes things easier.

## Database design
- **users**: id, username, hash
- **books**: id, title, author, category, publisher, pages, copies, description
- **members**: id, name, email, phone
- **loans**: id, book_id, member_id, loan_date, due_date, return_date

loans.book_id -> books.id
loans.member_id -> members.id

Late fee = days late x 0.50 EUR

## Routes
- /register, /login, /logout
- / : summary page (statistics)
- /books : list and search books
- /books/add, /books/<id>/edit, /books/<id>/delete
- /members : list members
- /members/add, /members/<id>/edit, /members/<id>/delete
- /loans : all loans, overdue ones highlighted
- /loans/add : lend a book
- /loans/<id>/return : return a book

## Page sketches
```
BOOKS PAGE
+--------------------------------------+
| Home | Books | Members | Loans | Out |
+--------------------------------------+
| Search: [________]      [Add book]   |
| Title   Author   Copies  Edit Delete |
+--------------------------------------+

LOANS PAGE
+--------------------------------------+
| Home | Books | Members | Loans | Out |
+--------------------------------------+
|                          [New loan]  |
| Book   Member   Due date   Late fee  |
| (overdue rows are red)               |
+--------------------------------------+
```