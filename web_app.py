import os
from datetime import date, timedelta
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
import pymysql

from database import connect_database, initialize_database

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "replace-this-secret-before-deployment")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")


def db_connection():
    return connect_database()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("username"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_globals():
    return {"today": date.today()}


@app.get("/login")
def login():
    if session.get("username"):
        return redirect(url_for("dashboard"))
    return render_template("web_login.html")


@app.post("/login")
def login_post():
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not username or not password:
        flash("Enter your username and password.", "error")
        return redirect(url_for("login"))
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT username, firstname, lastname FROM employee WHERE username=%s AND password=%s",
                (username, password),
            )
            user = cursor.fetchone()
    finally:
        connection.close()
    if not user:
        flash("Those sign-in details were not recognized.", "error")
        return redirect(url_for("login"))
    session.clear()
    session["username"] = user[0]
    session["display_name"] = (f"{user[1] or ''} {user[2] or ''}".strip() or user[0])
    return redirect(url_for("dashboard"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/")
@login_required
def dashboard():
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*), COUNT(DISTINCT title) FROM books")
            total_books, unique_titles = cursor.fetchone()
            cursor.execute("SELECT COUNT(*) FROM members")
            members_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM issued_books")
            issued_count = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM issued_books WHERE due_at < CURDATE()")
            overdue_count = cursor.fetchone()[0]
            cursor.execute("""
                SELECT bid, title, member_name, issued_at, due_at, returned_at, removed_at
                FROM circulation_history
                ORDER BY COALESCE(issued_at, returned_at) DESC, history_id DESC LIMIT 7
            """)
            recent = cursor.fetchall()
            cursor.execute("""
                SELECT COALESCE(NULLIF(TRIM(category), ''), 'Uncategorized'), COUNT(*)
                FROM books GROUP BY COALESCE(NULLIF(TRIM(category), ''), 'Uncategorized')
                ORDER BY COUNT(*) DESC LIMIT 6
            """)
            categories = cursor.fetchall()
    finally:
        connection.close()
    stats = {"books": total_books, "titles": unique_titles, "members": members_count,
             "issued": issued_count, "overdue": overdue_count}
    return render_template("web_dashboard.html", stats=stats, recent=recent, categories=categories)


@app.route("/books", methods=["GET", "POST"])
@login_required
def books():
    if request.method == "POST":
        values = (
            request.form.get("bid", "").strip(),
            request.form.get("title", "").strip(),
            request.form.get("author", "").strip(),
            request.form.get("category", "").strip() or "Uncategorized",
        )
        if not all(values[:3]):
            flash("Book ID, title and author are required.", "error")
        else:
            connection = db_connection()
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO books (bid,title,author,status,category) VALUES (%s,%s,%s,'available',%s)",
                        values,
                    )
                connection.commit()
                flash("Book added to your catalog.", "success")
            except pymysql.MySQLError as error:
                connection.rollback()
                flash(f"Could not add this book: {error}", "error")
            finally:
                connection.close()
        return redirect(url_for("books"))
    q = request.args.get("q", "").strip()
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT bid,title,author,category,status FROM books
                WHERE bid LIKE %s OR title LIKE %s OR author LIKE %s
                ORDER BY title
            """, (f"%{q}%", f"%{q}%", f"%{q}%"))
            rows = cursor.fetchall()
    finally:
        connection.close()
    return render_template("web_books.html", books=rows, q=q)


@app.post("/books/<book_id>/delete")
@login_required
def delete_book(book_id):
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT bid FROM issued_books WHERE bid=%s", (book_id,))
            if cursor.fetchone():
                flash("This book is currently on loan and cannot be deleted.", "error")
            else:
                cursor.execute("UPDATE circulation_history SET removed_at=NOW() WHERE bid=%s AND returned_at IS NULL AND removed_at IS NULL", (book_id,))
                cursor.execute("DELETE FROM books WHERE bid=%s", (book_id,))
                flash("Book removed from the catalog.", "success")
        connection.commit()
    except pymysql.MySQLError as error:
        connection.rollback()
        flash(f"Could not remove book: {error}", "error")
    finally:
        connection.close()
    return redirect(url_for("books"))


@app.route("/members", methods=["GET", "POST"])
@login_required
def members():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        contact = request.form.get("contact", "").strip()
        if not all((name, email, contact)):
            flash("Complete all member details.", "error")
        else:
            connection = db_connection()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("INSERT INTO members (name,email,contact) VALUES (%s,%s,%s)", (name,email,contact))
                connection.commit()
                flash("Member registered successfully.", "success")
            except pymysql.MySQLError as error:
                connection.rollback()
                flash(f"Could not register member: {error}", "error")
            finally:
                connection.close()
        return redirect(url_for("members"))
    q = request.args.get("q", "").strip()
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT name,email,contact,created_at FROM members
                WHERE name LIKE %s OR email LIKE %s ORDER BY name
            """, (f"%{q}%", f"%{q}%"))
            rows = cursor.fetchall()
    finally:
        connection.close()
    return render_template("web_members.html", members=rows, q=q)


@app.route("/circulation", methods=["GET", "POST"])
@login_required
def circulation():
    if request.method == "POST":
        book_id = request.form.get("book_id", "").strip()
        member_name = request.form.get("member_name", "").strip()
        email = request.form.get("email", "").strip()
        contact = request.form.get("contact", "").strip()
        if not all((book_id, member_name, email, contact)) or "@" not in email:
            flash("Enter a book ID and complete, valid reader details.", "error")
            return redirect(url_for("circulation"))
        due_date = date.today() + timedelta(days=14)
        connection = db_connection()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT title,status FROM books WHERE bid=%s FOR UPDATE", (book_id,))
                book = cursor.fetchone()
                if not book:
                    raise ValueError("Book ID was not found.")
                if (book[1] or "").lower() != "available":
                    raise ValueError("This book is already issued.")
                cursor.execute("""
                    INSERT INTO members (name,email,contact) VALUES (%s,%s,%s)
                    ON DUPLICATE KEY UPDATE name=VALUES(name),contact=VALUES(contact)
                """, (member_name,email,contact))
                cursor.execute("""
                    INSERT INTO issued_books (bid,issueto,email,contact_no,issued_at,due_at)
                    VALUES (%s,%s,%s,%s,NOW(),%s)
                """, (book_id,member_name,email,contact,due_date))
                cursor.execute("UPDATE books SET status='issued' WHERE bid=%s", (book_id,))
                cursor.execute("""
                    INSERT INTO circulation_history (bid,title,member_name,email,issued_at,due_at)
                    VALUES (%s,%s,%s,%s,NOW(),%s)
                """, (book_id,book[0],member_name,email,due_date))
            connection.commit()
            flash(f"Book issued. Return by {due_date.strftime('%b %d, %Y')}.", "success")
        except (pymysql.MySQLError, ValueError) as error:
            connection.rollback()
            flash(f"Could not issue this book: {error}", "error")
        finally:
            connection.close()
        return redirect(url_for("circulation"))
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT i.bid,b.title,i.issueto,i.email,i.issued_at,i.due_at
                FROM issued_books i LEFT JOIN books b ON b.bid=i.bid
                ORDER BY i.due_at IS NULL,i.due_at
            """)
            active = cursor.fetchall()
            cursor.execute("SELECT bid,title,author FROM books WHERE LOWER(status)='available' ORDER BY title")
            available = cursor.fetchall()
    finally:
        connection.close()
    return render_template("web_circulation.html", loans=active, books=available)


@app.post("/circulation/<book_id>/return")
@login_required
def return_book(book_id):
    connection = db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT bid FROM issued_books WHERE bid=%s FOR UPDATE", (book_id,))
            if not cursor.fetchone():
                flash("No active loan was found for that book.", "error")
            else:
                cursor.execute("""
                    UPDATE circulation_history SET returned_at=NOW()
                    WHERE bid=%s AND returned_at IS NULL AND removed_at IS NULL
                    ORDER BY history_id DESC LIMIT 1
                """, (book_id,))
                cursor.execute("DELETE FROM issued_books WHERE bid=%s", (book_id,))
                cursor.execute("UPDATE books SET status='available' WHERE bid=%s", (book_id,))
                flash("Book successfully returned to the collection.", "success")
        connection.commit()
    except pymysql.MySQLError as error:
        connection.rollback()
        flash(f"Return failed: {error}", "error")
    finally:
        connection.close()
    return redirect(url_for("circulation"))


if __name__ == "__main__":
    initialize_database()
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
