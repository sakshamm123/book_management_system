from datetime import date, timedelta
from tkinter import Button, Entry, Frame, Label, Tk, messagebox

import pymysql

from database import connect_database, initialize_database


LOAN_PERIOD_DAYS = 14
initialize_database()
connection = connect_database()
root = Tk()
root.title("New circulation")
root.geometry("760x650")
root.minsize(680, 600)
root.configure(bg="#f4f1ea")

Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
      font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=44, pady=(32, 6))
Label(root, text="Issue a book", bg="#f4f1ea", fg="#1d2939",
      font=("Georgia", 28, "bold")).pack(anchor="w", padx=44)
Label(root, text=f"Loans are due {LOAN_PERIOD_DAYS} days after issue.",
      bg="#f4f1ea", fg="#7b8493", font=("Segoe UI", 9)).pack(
          anchor="w", padx=44, pady=(3, 0)
      )

form = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
             highlightthickness=1)
form.place(relx=0.5, rely=0.57, anchor="center", width=672, height=430)


def field(label_text, y):
    Label(form, text=label_text.upper(), bg="#fffdf8", fg="#7b8493",
          font=("Segoe UI", 8, "bold")).place(x=35, y=y)
    entry = Entry(form, bg="#f7f5ef", fg="#1d2939", relief="flat",
                  font=("Segoe UI", 11))
    entry.place(x=35, y=y + 24, width=602, height=38)
    return entry


book_id_entry = field("Book ID", 22)
member_name_entry = field("Reader name", 92)
email_entry = field("Email address", 162)
contact_entry = field("Contact number", 232)


def issue_book():
    book_id = book_id_entry.get().strip()
    member_name = member_name_entry.get().strip()
    email = email_entry.get().strip()
    contact = contact_entry.get().strip()
    if not all((book_id, member_name, email, contact)):
        messagebox.showerror("Required fields", "Complete all circulation details.",
                             parent=root)
        return
    if "@" not in email:
        messagebox.showerror("Invalid email", "Enter a valid email address.",
                             parent=root)
        return

    due_date = date.today() + timedelta(days=LOAN_PERIOD_DAYS)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT title, status FROM books WHERE bid = %s FOR UPDATE",
                (book_id,),
            )
            book = cursor.fetchone()
            if book is None:
                connection.rollback()
                messagebox.showerror("Book not found", "Check the book ID.",
                                     parent=root)
                return
            if (book[1] or "").lower() != "available":
                connection.rollback()
                messagebox.showerror("Book unavailable",
                                     "This book is already on loan.",
                                     parent=root)
                return

            cursor.execute(
                """
                INSERT INTO members (name, email, contact)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE name = VALUES(name), contact = VALUES(contact)
                """,
                (member_name, email, contact),
            )
            cursor.execute(
                """
                INSERT INTO issued_books
                    (bid, issueto, email, contact_no, issued_at, due_at)
                VALUES (%s, %s, %s, %s, NOW(), %s)
                """,
                (book_id, member_name, email, contact, due_date),
            )
            cursor.execute(
                "UPDATE books SET status = 'issued' WHERE bid = %s",
                (book_id,),
            )
            cursor.execute(
                """
                INSERT INTO circulation_history
                    (bid, title, member_name, email, issued_at, due_at)
                VALUES (%s, %s, %s, %s, NOW(), %s)
                """,
                (book_id, book[0], member_name, email, due_date),
            )
        connection.commit()
    except pymysql.MySQLError as error:
        connection.rollback()
        messagebox.showerror("Circulation failed", str(error), parent=root)
        return

    messagebox.showinfo(
        "Book issued",
        f"The book is due on {due_date.strftime('%b %d, %Y')}.",
        parent=root,
    )
    root.destroy()


Button(form, text="CONFIRM ISSUE", command=issue_book, bg="#17243b",
       fg="white", activebackground="#263650", activeforeground="white",
       relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold")).place(
           x=35, y=340, width=290, height=44
       )
Button(form, text="CANCEL", command=root.destroy, bg="#ece7dc",
       fg="#17243b", relief="flat", cursor="hand2",
       font=("Segoe UI", 9, "bold")).place(
           x=347, y=340, width=290, height=44
       )

root.mainloop()
connection.close()
