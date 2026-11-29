from tkinter import Button, Entry, Frame, Label, Tk, messagebox

import pymysql

from database import connect_database, initialize_database


initialize_database()
connection = connect_database()
root = Tk()
root.title("Return Book")
root.geometry("620x500")
root.configure(bg="#f4f1ea")

Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
      font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=50, pady=(38, 8))
Label(root, text="Return a book", bg="#f4f1ea", fg="#1d2939",
      font=("Georgia", 28, "bold")).pack(anchor="w", padx=50)

panel = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
              highlightthickness=1)
panel.place(x=50, y=145, width=520, height=270)
Label(panel, text="BOOK ID", bg="#fffdf8", fg="#7b8493",
      font=("Segoe UI", 8, "bold")).place(x=35, y=35)
book_id_entry = Entry(panel, bg="#f7f5ef", fg="#1d2939", relief="flat",
                      font=("Segoe UI", 12))
book_id_entry.place(x=35, y=65, width=450, height=42)


def return_book():
    book_id = book_id_entry.get().strip()
    if not book_id:
        messagebox.showerror("Required field", "Enter a book ID.", parent=root)
        return

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT issueto, email FROM issued_books WHERE bid = %s FOR UPDATE",
                (book_id,),
            )
            loan = cursor.fetchone()
            if loan is None:
                connection.rollback()
                messagebox.showerror("Loan not found",
                                     "There is no active loan for this book ID.",
                                     parent=root)
                return

            cursor.execute(
                """
                UPDATE circulation_history
                SET returned_at = NOW()
                WHERE bid = %s AND returned_at IS NULL
                ORDER BY history_id DESC
                LIMIT 1
                """,
                (book_id,),
            )
            if cursor.rowcount == 0:
                cursor.execute(
                    """
                    SELECT title FROM books WHERE bid = %s
                    """,
                    (book_id,),
                )
                book = cursor.fetchone()
                cursor.execute(
                    """
                    INSERT INTO circulation_history
                        (bid, title, member_name, email, returned_at)
                    VALUES (%s, %s, %s, %s, NOW())
                    """,
                    (book_id, book[0] if book else None, loan[0], loan[1]),
                )
            cursor.execute("DELETE FROM issued_books WHERE bid = %s", (book_id,))
            cursor.execute(
                "UPDATE books SET status = 'available' WHERE bid = %s",
                (book_id,),
            )
        connection.commit()
    except pymysql.MySQLError as error:
        connection.rollback()
        messagebox.showerror("Return failed", str(error), parent=root)
        return

    messagebox.showinfo("Book returned", "The book is available again.", parent=root)
    root.destroy()


Button(panel, text="CONFIRM RETURN", command=return_book, bg="#17243b",
       fg="white", relief="flat", cursor="hand2",
       font=("Segoe UI", 9, "bold")).place(x=35, y=190, width=215, height=44)
Button(panel, text="CANCEL", command=root.destroy, bg="#ece7dc",
       fg="#17243b", relief="flat", cursor="hand2",
       font=("Segoe UI", 9, "bold")).place(x=270, y=190, width=215, height=44)

root.mainloop()
connection.close()
