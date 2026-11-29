from datetime import date
from tkinter import Button, Frame, Label, Tk, messagebox
from tkinter import ttk

import pymysql

from database import connect_database, initialize_database


initialize_database()
connection = connect_database()
root = Tk()
root.title("Issued Books")
root.geometry("900x620")
root.minsize(720, 520)
root.configure(bg="#f4f1ea")

Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
      font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=42, pady=(34, 6))
Label(root, text="Active circulation", bg="#f4f1ea", fg="#1d2939",
      font=("Georgia", 28, "bold")).pack(anchor="w", padx=42)

table_frame = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
                    highlightthickness=1)
table_frame.pack(fill="both", expand=True, padx=42, pady=20)

style = ttk.Style(root)
style.configure("Loans.Treeview", background="#fffdf8",
                fieldbackground="#fffdf8", foreground="#1d2939",
                rowheight=32, font=("Segoe UI", 9))
style.configure("Loans.Treeview.Heading", background="#f7f5ef",
                foreground="#7b8493", font=("Segoe UI", 8, "bold"),
                relief="flat")
loans_table = ttk.Treeview(
    table_frame, columns=("bid", "member", "email", "due", "status"),
    show="headings", style="Loans.Treeview",
)
for column, heading, width in (
    ("bid", "BOOK ID", 90),
    ("member", "READER", 180),
    ("email", "EMAIL", 270),
    ("due", "DUE DATE", 140),
    ("status", "STATUS", 120),
):
    loans_table.heading(column, text=heading)
    loans_table.column(column, width=width, minwidth=70, anchor="w")
loans_table.pack(fill="both", expand=True, padx=12, pady=12)


def load_loans():
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT bid, issueto, email, due_at
                FROM issued_books
                ORDER BY due_at IS NULL, due_at, bid
                """
            )
            loans = cursor.fetchall()
    except pymysql.MySQLError as error:
        messagebox.showerror("Circulation unavailable", str(error), parent=root)
        return

    for item in loans_table.get_children():
        loans_table.delete(item)
    for bid, member, email, due_at in loans:
        status = (
            "No due date" if due_at is None
            else "Overdue" if due_at < date.today()
            else "Borrowed"
        )
        loans_table.insert(
            "", "end",
            values=(
                bid,
                member or "—",
                email or "—",
                due_at.strftime("%b %d, %Y") if due_at else "—",
                status,
            ),
            tags=(status.lower().replace(" ", "_"),),
        )
    loans_table.tag_configure("overdue", foreground="#a45d52")


load_loans()
Button(root, text="CLOSE", command=root.destroy, bg="#17243b", fg="white",
       relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold")).pack(
           anchor="e", padx=42, pady=(0, 24)
       )
root.mainloop()
connection.close()
