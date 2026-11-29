# book_management_system


# requirements

pillow

pip install pillow

pymsql

pip install pymysql

# command to create database

create database mydb;

# create employee table

create table employee( firstname VARCHAR(50) NOT NULL, lastname VARCHAR(50) NOT NULL, username VARCHAR(100) NOT NULL, contact integer(50) NOT NULL,email  VARCHAR(100) NOT NULL,age integer(30)NOT NULL,gender char(50), password VARCHAR(50) NOT NULL, PRIMARY KEY ( username ) );


# create books table

create table books(bid varchar(20) primary key, title varchar(30), author varchar(30), status varchar(30)); 

# create isssued_books table 

create table issued_books(bid varchar(20) primary key, issueto varchar(30), email varchar(255), contact_no integer(255));

# dashboard features

Database connection settings are read from environment variables
(`BOOK_DB_HOST`, `BOOK_DB_USER`, `BOOK_DB_PASSWORD`, and `BOOK_DB_NAME`) or
from a local `database.local.ini` file. Keep local credentials out of Git.
The dashboard initializes the required database tables and columns at startup.

The desktop dashboard initializes the additional library tables and columns on
startup without removing existing records. It tracks book categories, library
members, active loans, loan history, issue dates, and due dates. New loans are
due 14 days after issue.

Use the Members item to register readers. Issuing a book also adds or updates
the reader by email. The dashboard shows recent circulation, books by category,
and overdue active loans. Existing loans without a recorded due date are shown
without a due date and are not counted as overdue.
