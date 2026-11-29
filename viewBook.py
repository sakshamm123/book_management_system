from tkinter import *
from tkinter import ttk
from PIL import ImageTk,Image
import pymysql
from tkinter import messagebox
import os
import subprocess
import sys
from database import connect_database, initialize_database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

bookTable="books"
issueTable="issued_books"


initialize_database()
con = connect_database()
cur = con.cursor()



def Viewissuebooks():
    subprocess.call([sys.executable, os.path.join(BASE_DIR, "view_issued_books.py")], cwd=BASE_DIR)
 

def View():
    root = Tk()
    root.title("Book Catalog")
    root.geometry("850x620")
    root.configure(bg="#f4f1ea")
    Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
          font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=42, pady=(34, 6))
    Label(root, text="Book catalog", bg="#f4f1ea", fg="#1d2939",
          font=("Georgia", 28, "bold")).pack(anchor="w", padx=42)

    table = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb", highlightthickness=1)
    table.place(x=42, y=120, width=766, height=420)
    style = ttk.Style(root)
    style.configure("Catalog.Treeview", background="#fffdf8",
                    fieldbackground="#fffdf8", foreground="#1d2939",
                    rowheight=32, font=("Segoe UI", 9))
    style.configure("Catalog.Treeview.Heading", background="#f7f5ef",
                    foreground="#7b8493", font=("Segoe UI", 8, "bold"),
                    relief="flat")
    books_table = ttk.Treeview(
        table, columns=("bid", "title", "author", "category", "status"),
        show="headings", style="Catalog.Treeview",
    )
    for column, heading, width in (
        ("bid", "BOOK ID", 75),
        ("title", "TITLE", 170),
        ("author", "AUTHOR", 145),
        ("category", "CATEGORY", 145),
        ("status", "STATUS", 100),
    ):
        books_table.heading(column, text=heading)
        books_table.column(column, width=width, minwidth=60, anchor="w")
    books_table.pack(fill="both", expand=True, padx=10, pady=10)

    try:
        cur.execute(
            "SELECT bid, title, author, category, status FROM books ORDER BY bid"
        )
        for book in cur.fetchall():
            books_table.insert("", "end", values=book)
    except pymysql.MySQLError as error:
        messagebox.showerror("Catalog unavailable", str(error), parent=root)

    Button(root, text="ISSUED BOOKS", bg="#ece7dc", fg="#17243b",
           command=Viewissuebooks, relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold")).place(x=42, y=558, width=220, height=42)
    Button(root, text="CLOSE", bg="#17243b", fg="white",
           command=root.destroy, relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold")).place(x=588, y=558, width=220, height=42)

    root.mainloop()

View()
