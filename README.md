# Book Management System

A MySQL-backed library management application with the original Tkinter desktop tools and a new premium navy, white and blue web interface. The web interface can also be opened in a native desktop window using PyWebView.

## Existing desktop application

The original Tkinter application remains available:

```bash
python login_page.py
```

## New web application

### Requirements

- Python 3.10+
- MySQL server with the existing `mydb` schema and tables
- Dependencies from `requirements.txt`

Install dependencies:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Configure database access using environment variables:

- `BOOK_DB_HOST` (default: `localhost`)
- `BOOK_DB_USER` (default: `root`)
- `BOOK_DB_PASSWORD` (required)
- `BOOK_DB_NAME` (default: `mydb`)
- `FLASK_SECRET_KEY` (set a long random value before deployment)

Alternatively, create an untracked `database.local.ini` beside `database.py`:

```ini
[mysql]
host = localhost
user = root
password = your-local-password
 database = mydb
```

Run the browser version:

```bash
python web_app.py
```

Open http://127.0.0.1:5000. Sign in with the administrator username and password already stored in the `employee` table.

Run the new web interface in a native desktop window:

```bash
python web_desktop.py
```

PyWebView may require the Microsoft Edge WebView2 runtime on Windows or WebKitGTK on Linux.

## Web interface features

- Existing employee account sign-in
- Dashboard with live book, member, active-loan and overdue counts
- Book catalog search, add and delete (active loans are protected)
- Member registration and directory
- Issue and return books using the existing MySQL tables
- Fourteen-day loan period and overdue indicators
- Responsive layout for desktop and mobile screens

## Database compatibility

The web application uses the same `database.py` connection and initialization routines as the existing Tkinter application. It relies on the existing `employee`, `books` and `issued_books` tables. Startup initialization adds the category, member, issue-date, due-date and circulation-history structures without intentionally replacing existing records.

## Security before public deployment

This is a local-use starter, not yet production-hardened. The legacy desktop login currently stores/checks passwords using the existing plaintext database format. Before exposing this application to the internet, migrate passwords to strong salted hashes, add CSRF protection and rate limiting, set `FLASK_SECRET_KEY` to a secure environment secret, enable HTTPS and secure cookie settings, restrict database privileges, and review all account-management flows. Do not commit database credentials.
