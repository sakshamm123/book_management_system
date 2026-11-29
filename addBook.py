from tkinter import *
from PIL import ImageTk,Image #PIL -> Pillow
import pymysql
from tkinter import messagebox
from database import connect_database, initialize_database


# function register book
def bookRegister():
    bid = bookInfo1.get()
    title = bookInfo2.get()
    author = bookInfo3.get()
    status = bookInfo4.get()
    status = status.lower()
    category = bookInfo5.get().strip() or "Uncategorized"

    try:
        cur.execute(
            "INSERT INTO books (bid, title, author, status, category) "
            "VALUES (%s, %s, %s, %s, %s)",
            (bid, title, author, status, category),
        )
        con.commit()
        messagebox.showinfo('Success', "Book added successfully")
        root.destroy()
    except pymysql.MySQLError as error:
        con.rollback()
        messagebox.showerror('Unable to add book', str(error), parent=root)
def addBook():
    global bookInfo1, bookInfo2, bookInfo3, bookInfo4, bookInfo5, Canvas1, cur, con, bookTable, root
    root = Tk()
    root.title("Add Book")
    root.geometry("760x700")
    root.minsize(680, 640)
    root.configure(bg="#f4f1ea")

    header = Frame(root, bg="#17243b", height=150)
    header.pack(fill="x")
    header.pack_propagate(False)
    Label(header, text="THE LIBRARY", bg="#17243b", fg="#c9a46a",
          font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=44, pady=(26, 4))
    Label(header, text="Add a book", bg="#17243b", fg="white",
          font=("Georgia", 26, "bold")).pack(anchor="w", padx=44)

    form = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb", highlightthickness=1)
    form.place(relx=0.5, rely=0.56, anchor="center", width=590, height=430)

    def field(label_text, y):
        Label(form, text=label_text.upper(), bg="#fffdf8", fg="#7b8493",
              font=("Segoe UI", 8, "bold")).place(x=40, y=y)
        entry = Entry(form, bg="#f7f5ef", fg="#1d2939", insertbackground="#1d2939",
                      relief="flat", font=("Segoe UI", 11))
        entry.place(x=40, y=y+24, width=510, height=38)
        return entry

    bookInfo1 = field("Book ID", 30)
    bookInfo2 = field("Title", 105)
    bookInfo3 = field("Author", 180)
    bookInfo4 = field("Status", 255)
    bookInfo5 = field("Category", 310)
    bookInfo4.insert(0, "available")
    bookInfo5.insert(0, "Uncategorized")

    Button(form, text="SAVE BOOK", bg="#17243b", fg="white", command=bookRegister,
           activebackground="#263650", activeforeground="white",
           relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
           bd=0).place(x=40, y=375, width=245, height=42)
    Button(form, text="CANCEL", bg="#ece7dc", fg="#17243b", command=root.destroy,
           activebackground="#ded7c8", relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold"), bd=0).place(x=305, y=375, width=245, height=42)

    root.mainloop()

initialize_database()
con = connect_database()
cur = con.cursor()
addBook()
