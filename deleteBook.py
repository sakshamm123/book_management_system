from tkinter import *
from PIL import ImageTk,Image
import pymysql
from tkinter import messagebox
from database import connect_database, initialize_database

bookTable="books"
issueTable="issued_books"

initialize_database()
con = connect_database()
cur = con.cursor()


def deleteBook():
    bid = bookInfo1.get().strip()
    if not bid:
        messagebox.showerror("Required field", "Enter a book ID.", parent=root)
        return
    try:
        with con.cursor() as cursor:
            cursor.execute("SELECT bid FROM books WHERE bid = %s FOR UPDATE", (bid,))
            if cursor.fetchone() is None:
                con.rollback()
                messagebox.showerror("Book not found", "Check the book ID.", parent=root)
                return
            cursor.execute(
                """
                UPDATE circulation_history
                SET removed_at = NOW()
                WHERE bid = %s AND returned_at IS NULL AND removed_at IS NULL
                """,
                (bid,),
            )
            cursor.execute("DELETE FROM issued_books WHERE bid = %s", (bid,))
            cursor.execute("DELETE FROM books WHERE bid = %s", (bid,))
        con.commit()
    except pymysql.MySQLError as error:
        con.rollback()
        messagebox.showerror("Unable to delete book", str(error), parent=root)
        return

    messagebox.showinfo("Book deleted", "The book has been removed.", parent=root)
    root.destroy()

def delete():
    global bookInfo1, bookInfo2, bookInfo3, bookInfo4, Canvas1, bookTable, cur, con, root

    root = Tk()
    root.title("Delete Book")
    root.geometry("620x500")
    root.configure(bg="#f4f1ea")
    Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
          font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=50, pady=(38, 8))
    Label(root, text="Remove a record", bg="#f4f1ea", fg="#1d2939",
          font=("Georgia", 28, "bold")).pack(anchor="w", padx=50)
    panel = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb", highlightthickness=1)
    panel.place(x=50, y=145, width=520, height=270)
    Label(panel, text="BOOK ID", bg="#fffdf8", fg="#7b8493",
          font=("Segoe UI", 8, "bold")).place(x=35, y=35)
    bookInfo1 = Entry(panel, bg="#f7f5ef", fg="#1d2939", relief="flat",
                      font=("Segoe UI", 12))
    bookInfo1.place(x=35, y=65, width=450, height=42)
    Label(panel, text="This removes the catalog record and any matching loan.",
          bg="#fffdf8", fg="#7b8493", font=("Segoe UI", 9)).place(x=35, y=125)
    Button(panel, text="DELETE BOOK", bg="#17243b", fg="white", command=deleteBook,
           relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
           activebackground="#263650").place(x=35, y=190, width=215, height=44)
    Button(panel, text="CANCEL", bg="#ece7dc", fg="#17243b", command=root.destroy,
           relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold")).place(x=270, y=190, width=215, height=44)

    root.mainloop()


delete()
