# Library Lending System

**International Balkan University**  
**Seminar Paper — Individual Project Seminar Paper**

| | |
|---|---|
| **Student Name** | Abdulkadir Yazıcı |
| **Student ID** | 1009593 |
| **Course** | Introduction to Programming |
| **Department** | Computer Engineering |
| **Year of Study** | First Year |
| **Academic Year** | 2026/2027 |

---

## Contents

1. [Abstract](#1-abstract)
2. [Introduction](#2-introduction)
3. [Technologies Used](#3-technologies-used)
4. [Project Structure](#4-project-structure)
5. [Database Design](#5-database-design)
6. [Database Relationships and SQL](#6-database-relationships-and-sql)
7. [Main Application Logic](#7-main-application-logic)
8. [Special Feature — Automatic Late Fee Calculation](#8-special-feature--automatic-late-fee-calculation)
9. [Search Algorithm](#9-search-algorithm)
10. [Dashboard and Charts](#10-dashboard-and-charts)
11. [Book Cover Images](#11-book-cover-images)
12. [Important Programming Concepts](#12-important-programming-concepts)
13. [Website Layout](#13-website-layout)
14. [Testing the Application](#14-testing-the-application)
15. [Version Control](#15-version-control)
16. [Conclusion](#16-conclusion)
- [AI Translation Note](#ai-translation-note)

---

## 1. Abstract

The Library Lending System is a web application developed to manage books, library members, loans, returns, and late fees. The main purpose of this project is to make library operations easier to organize and track.

The application allows users to create an account, log in, manage books, register members, and record borrowed books. When a book is returned after its due date, the system automatically calculates a late fee.

The project uses Python, Flask, SQLite, HTML, CSS, and JavaScript. Each technology has a specific role in the application. The system also includes a linear search algorithm and a dashboard with graphical statistics.

## 2. Introduction

Libraries need a clear way to organize information about books and members. Keeping records manually can make it difficult to find a book, check its availability, or identify overdue loans.

The Library Lending System was designed to bring these operations together in one web application.

The application includes the following main features:

- User registration and login
- Book management
- Member management
- Loan and return records
- Automatic late fee calculation
- Payment status tracking
- Book searching
- Dashboard statistics and charts
- Book cover uploads

The system is designed for users who need to manage a small library collection.

## 3. Technologies Used

### 3.1 Python

Python is used for the main application logic.

I chose Python because its syntax is readable and it supports functions, loops, conditions, lists, and dictionaries. These programming concepts are important for understanding how the application works.

Python is used to process form information, calculate late fees, search for books, and communicate with the database.

The main Python files are:

- `app.py`
- `db.py`
- `helpers.py`
- `init_db.py`

### 3.2 Flask

Flask is a Python web framework. It connects the website pages with Python functions.

For example, when a user opens the Books page, Flask calls the function associated with the `/books` route.

Flask also helps the application receive form information, display HTML templates, and redirect users between pages.

I chose Flask because it provides a simple structure for building a small web application.

### 3.3 SQLite

SQLite is used to store the application data.

It keeps the database in a local file called `library.db`.

SQLite is suitable for this project because it is easy to use with Python and does not require a separate database server.

The application uses SQL commands to add, read, update, and delete records.

### 3.4 HTML

HTML defines the structure of the website.

It is used to create forms, headings, buttons, navigation links, and sections.

The HTML files are stored in the `templates` folder.

For example, `books.html` contains the form used to add books and the section that displays existing books.

### 3.5 CSS

CSS controls the appearance of the website.

It is used to organize the navigation menu, change colors, arrange cards, and improve the appearance of forms and buttons.

The main CSS file is `static/styles.css`.

CSS also helps the website adapt to smaller screens through media queries.

### 3.6 JavaScript

JavaScript provides interactive features in the browser.

In this project, JavaScript is used to draw dashboard charts and display confirmation messages before deleting records.

The main JavaScript file is `static/script.js`.

JavaScript also redraws the charts when the browser window changes size.

## 4. Project Structure

The project is divided into different files so that each part has a clear responsibility.

| File or Folder | Purpose |
|---|---|
| `app.py` | Manages Flask routes and application operations |
| `db.py` | Opens the SQLite database connection |
| `helpers.py` | Contains reusable functions |
| `init_db.py` | Creates database tables |
| `schema.sql` | Defines the database structure |
| `requirements.txt` | Lists the required Python packages |
| `README.md` | Explains the project and installation steps |
| `AI_LOG.md` | Records the use of AI assistance |
| `templates/` | Contains HTML page templates |
| `static/styles.css` | Controls the website appearance |
| `static/script.js` | Draws charts and handles browser interactions |
| `static/images/` | Stores book cover images |
| `library.db` | Stores local application records |

Separating the files makes the application easier to understand and maintain.

For example, a change to the website colors can be made in `styles.css` without changing the Python functions.

## 5. Database Design

The application uses five main database tables.

### 5.1 Users Table

The users table stores application account information.

Its main columns are:

- `id`
- `username`
- `email`
- `password_hash`

The account system allows users to register and log in. Flask sessions keep track of the current signed-in user.

### 5.2 Books Table

The books table stores information about library books.

Its columns are:

- `id`
- `title`
- `author`
- `publisher`
- `genre`
- `pages`
- `summary`
- `cover_image`

Each book has a unique ID.

The cover image field stores the filename used to display the book cover on the website.

### 5.3 Members Table

The members table stores information about library members.

Its columns are:

- `id`
- `user_id`
- `name`
- `email`
- `phone`

The `user_id` field connects a member record to an application account.

### 5.4 Loans Table

The loans table stores borrowing and return information.

Its columns are:

- `id`
- `book_id`
- `member_id`
- `loan_date`
- `due_date`
- `return_date`

The `book_id` and `member_id` fields connect each loan to a book and a member.

If the return date is empty, the book is still borrowed.

### 5.5 Penalties Table

The penalties table stores late fee records.

Its columns are:

- `id`
- `loan_id`
- `amount`
- `payment_status`

The `loan_id` connects the penalty to the related loan.

The payment status can be paid or unpaid.

## 6. Database Relationships and SQL

The database uses relationships to connect related records.

For example, a loan record contains the ID of a book and the ID of a member.

This structure reduces repeated information. The book title does not need to be stored again in every loan record.

The application uses SQL commands such as:

- `INSERT` to add records
- `SELECT` to read records
- `UPDATE` to change records
- `DELETE` to remove records

These four operations are known as CRUD.

CRUD stands for Create, Read, Update, and Delete.

The application also uses `JOIN` to combine information from different tables.

For example, the loan history needs the book title from the books table and the member name from the members table.

The `COUNT` function is used to calculate the number of records shown on the dashboard.

The `GROUP BY` command is used to group loan records by month for the monthly chart.

## 7. Main Application Logic

### 7.1 Flask Routes in app.py

The `app.py` file is the main application file.

It contains routes and functions that manage website operations.

Some important routes are:

| Route | Function |
|---|---|
| `/register` | Creates a new account |
| `/login` | Opens the login page |
| `/logout` | Ends the current session |
| `/dashboard` | Displays library statistics |
| `/books` | Manages books |
| `/search` | Finds matching books |
| `/members` | Manages library members |
| `/loans` | Records loans and returns |
| `/overdue` | Displays overdue loans |
| `/penalties` | Displays late fees |
| `/profile` | Displays and edits profile information |

Flask uses routes to connect website addresses with Python functions.

For example, the Books page uses the `/books` route.

The route supports GET and POST requests.

A GET request is used when the user opens the page.

A POST request is used when the user submits the book form.

The Python function reads the form information, checks the required fields, and saves the book in the database.

### 7.2 Book Management

The book management section allows users to add, view, edit, and delete books.

When a user adds a book, the application reads information such as the title, author, publisher, genre, and page count.

The user can also enter a summary and select a cover image.

After the information is saved, the book appears in the library collection.

The application also allows an existing book to be edited.

A book with loan records cannot be deleted through the normal delete operation because its history needs to remain connected to the database.

### 7.3 Member Management

The Members page is used to manage library members.

Users can add member information and view existing members.

A member must be selected when a loan is recorded.

This allows the application to identify who borrowed a book.

### 7.4 Loan and Return Management

The Loans page connects books and members.

To record a loan, the user selects a book, selects a member, and enters the loan date and due date.

The system checks the information before saving the loan.

An available book can be borrowed. A book that already has an active loan cannot be borrowed again until it is returned.

When the book is returned, the application records the return date.

The system then checks whether the return date is later than the due date.

## 8. Special Feature — Automatic Late Fee Calculation

The automatic late fee system is the special feature of this project.

Its purpose is to identify overdue books and calculate the correct fee.

The application charges 1 EUR for each overdue day.

For example:

| Days Overdue | Late Fee |
|---|---|
| 0 days | 0 EUR |
| 1 day | 1 EUR |
| 3 days | 3 EUR |
| 5 days | 5 EUR |

The calculation is performed using functions in `helpers.py`.

The function `calculate_days_overdue` calculates the difference between the due date and the current or return date.

The function `calculate_late_fee` multiplies the number of overdue days by the daily fee.

The main calculation is:

```python
return round(days_overdue * fee_per_day, 2)
```

The `round` function keeps the result at two decimal places.

For example, if a book is returned three days late, the system calculates a fee of 3.00 EUR.

When the book is returned, the final fee is saved in the penalties table.

The user can then mark the fee as paid.

The payment feature records the payment status. It does not transfer real money.

## 9. Search Algorithm

The application uses a linear search algorithm to find books.

Linear search checks records one by one until all records have been examined.

The function is called `linear_search_books` and is located in `helpers.py`.

The algorithm follows these steps:

1. Read the search text.
2. Create an empty results list.
3. Check each book in the collection.
4. Compare the search text with the book title and author.
5. Add matching books to the results list.
6. Return the results.

For example, imagine the collection contains three books.

- *The Clockmaker's Garden*
- *Beyond the Harbor*
- *The Quiet Observatory*

If the user searches for “Harbor”, the algorithm checks the books and finds “Beyond the Harbor”.

The `for` loop is used to examine each book.

The `if` statement checks whether the search text matches the title or author.

The `append` method adds a matching book to the result list.

Linear search was selected because it is simple to understand and suitable for a small library collection.

The application uses this algorithm for the actual book search feature.

## 10. Dashboard and Charts

The Dashboard page provides a summary of library activity.

It displays information such as:

- Total number of books
- Total number of members
- Total number of loans
- Number of overdue loans

The dashboard also contains two types of charts.

### Monthly Loans Chart

The monthly chart displays the number of loans grouped by month.

Python and SQL prepare the data.

Flask sends the values to `dashboard.html`.

JavaScript reads the values and draws the chart using a canvas element.

### Loan Status Chart

The second chart compares active loans and returned loans.

An active loan is a loan that has not yet been returned.

A returned loan has a recorded return date.

The chart makes it easier to understand the current loan activity visually.

## 11. Book Cover Images

The application allows users to upload book cover images.

The upload form is located in `templates/books.html`.

The Python function `save_book_cover` in `app.py` handles the selected image.

The application supports JPG, PNG, and WebP image files.

The images are stored in `static/images/`.

The database stores the filename so that the correct image can be displayed with the book information.

This feature makes the library collection easier to recognize visually.

## 12. Important Programming Concepts

### Functions

Functions are used to divide the application into smaller tasks.

For example, `calculate_late_fee` calculates a fee, while `linear_search_books` searches for matching books.

Using functions makes the code easier to read and reuse.

### Conditions

Conditions are used when the application needs to make a decision.

For example, an `if` statement can check whether a book is overdue.

Another condition can check whether a required form field is empty.

### Loops

Loops are used to process multiple records.

The linear search function uses a `for` loop to examine each book.

The application also uses loops in HTML templates to display lists of books and members.

### Lists

Lists are used to hold multiple values.

For example, the search function stores matching books in a list.

The dashboard also uses lists to send chart values to the HTML template.

### Dictionaries

Dictionaries are used to organize information with named keys.

For example, book information can be represented using keys such as title, author, and pages.

This makes the information easier to identify and use.

## 13. Website Layout

The website uses a shared HTML layout.

The file `templates/layout.html` contains the common navigation menu and page structure.

Other HTML templates use this layout.

This means the same menu can appear on different pages without repeating the entire structure.

CSS controls the appearance of the layout.

The website is also designed to remain usable on smaller screens.

The mobile layout was checked using the browser's device display mode.

## 14. Testing the Application

The application was tested through its main user operations.

The following features were checked:

- Adding books
- Editing books
- Deleting books
- Searching for books
- Adding members
- Recording loans
- Returning books
- Displaying overdue loans
- Calculating late fees
- Marking fees as paid
- Uploading book covers
- Viewing dashboard charts
- Checking the mobile layout

For the late fee test, a book with a past due date can be returned.

If the book is three days late, the expected fee is 3.00 EUR.

The Fees page displays the recorded amount and payment status.

Testing helps confirm that the different parts of the application work together.

## 15. Version Control

Git and GitHub were used to organize the project development process.

The repository is named `project-1009593`.

GitHub Desktop was used to review file changes and create commits.

Commit messages describe the changes made to the project.

For example:

- Add database schema
- Add Flask application routes
- Add shared layout and login pages
- Complete loan and overdue features
- Add book cover uploads
- Update README and AI usage log

A clear commit history helps show how the project developed over time.

## 16. Conclusion

The Library Lending System combines several programming technologies in one web application.

Python and Flask manage the application logic. SQLite stores the data. HTML and CSS create the website structure and appearance. JavaScript provides interactive features and charts.

The project includes book management, member management, loan tracking, automatic late fee calculation, and linear search.

The most important special feature is the automatic calculation of overdue fees.

This project helped me understand how frontend and backend components communicate, how relational databases organize information, and how programming concepts can be used to solve practical problems.

The project also provided experience with testing, debugging, documentation, and version control.

---

## AI Translation Note

This document was translated from Turkish into English with the assistance of AI.