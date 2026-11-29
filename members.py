from tkinter import Button, Entry, Frame, Label, StringVar, Tk, messagebox
from tkinter import ttk

import pymysql

from database import connect_database, initialize_database


initialize_database()
connection = connect_database()
root = Tk()
root.title("Library Members")
root.geometry("900x650")
root.minsize(720, 560)
root.configure(bg="#f4f1ea")

Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
      font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=40, pady=(28, 4))
Label(root, text="Library members", bg="#f4f1ea", fg="#1d2939",
      font=("Georgia", 27, "bold")).pack(anchor="w", padx=40)

form = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
             highlightthickness=1)
form.pack(fill="x", padx=40, pady=(20, 16))

name_var = StringVar()
email_var = StringVar()
contact_var = StringVar()

def add_field(label_text, variable, column):
    wrapper = Frame(form, bg="#fffdf8")
    wrapper.grid(row=0, column=column, sticky="ew", padx=14, pady=14)
    Label(wrapper, text=label_text.upper(), bg="#fffdf8", fg="#7b8493",
          font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(0, 6))
    entry = Entry(wrapper, textvariable=variable, bg="#f7f5ef", fg="#1d2939",
                  insertbackground="#1d2939", relief="flat",
                  font=("Segoe UI", 10))
    entry.pack(fill="x", ipady=8)
    form.grid_columnconfigure(column, weight=1)
    return entry


name_entry = add_field("Full name", name_var, 0)
add_field("Email address", email_var, 1)
add_field("Contact number", contact_var, 2)

table_frame = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
                    highlightthickness=1)
table_frame.pack(fill="both", expand=True, padx=40, pady=(0, 20))

style = ttk.Style(root)
style.configure("Members.Treeview", background="#fffdf8",
                fieldbackground="#fffdf8", foreground="#1d2939",
                rowheight=32, font=("Segoe UI", 9))
style.configure("Members.Treeview.Heading", background="#f7f5ef",
                foreground="#7b8493", font=("Segoe UI", 8, "bold"),
                relief="flat")

members_table = ttk.Treeview(
    table_frame, columns=("name", "email", "contact", "created"),
    show="headings", style="Members.Treeview",
)
for column, heading, width in (
    ("name", "MEMBER", 200),
    ("email", "EMAIL", 270),
    ("contact", "CONTACT", 150),
    ("created", "REGISTERED", 150),
):
    members_table.heading(column, text=heading)
    members_table.column(column, width=width, minwidth=100, anchor="w")
members_table.pack(fill="both", expand=True, padx=12, pady=12)


def refresh_members():
    for item in members_table.get_children():
        members_table.delete(item)
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT name, email, contact, created_at FROM members ORDER BY name"
        )
        for name, email, contact, created_at in cursor.fetchall():
            members_table.insert(
                "", "end",
                values=(
                    name,
                    email,
                    contact,
                    created_at.strftime("%b %d, %Y") if created_at else "—",
                ),
            )


def register_member():
    name = name_var.get().strip()
    email = email_var.get().strip()
    contact = contact_var.get().strip()
    if not name or not email or not contact:
        messagebox.showerror("Required fields", "Complete all member details.", parent=root)
        return

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO members (name, email, contact) VALUES (%s, %s, %s)",
                (name, email, contact),
            )
        connection.commit()
    except pymysql.err.IntegrityError:
        connection.rollback()
        messagebox.showerror(
            "Member already registered",
            "A member with this email address already exists.",
            parent=root,
        )
        return
    except pymysql.MySQLError as error:
        connection.rollback()
        messagebox.showerror("Database error", str(error), parent=root)
        return

    name_var.set("")
    email_var.set("")
    contact_var.set("")
    refresh_members()
    messagebox.showinfo("Member added", "The member has been registered.", parent=root)


Button(form, text="REGISTER MEMBER", command=register_member,
       bg="#17243b", fg="white", activebackground="#263650",
       activeforeground="white", relief="flat", cursor="hand2",
       font=("Segoe UI", 8, "bold"), padx=16, pady=10).grid(
           row=1, column=0, columnspan=3, sticky="ew", padx=14, pady=(0, 14)
       )

refresh_members()
name_entry.focus_set()
root.mainloop()
connection.close()
