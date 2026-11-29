from tkinter import *
from tkinter import ttk
from PIL import ImageTk,Image #PIL -> Pillow
import pymysql
from tkinter import messagebox


import os
import subprocess
import sys
from datetime import date
from database import connect_database, initialize_database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def open_program(filename):
    subprocess.call([sys.executable, os.path.join(BASE_DIR, filename)], cwd=BASE_DIR)
    refresh_dashboard()

def issuebook():
    open_program("issueBook.py")

def returnbook():
    open_program("returnBook.py")

def addbook():
    open_program("addBook.py")

def deletebook():
    open_program("deleteBook.py")
    

def viewbook():
    open_program("viewBook.py")

def requestbook():
    open_program("requestBook.py")

def registermember():
    open_program("members.py")

def circulation():
    open_program("view_issued_books.py")
    
    


initialize_database()
con = connect_database()
cur = con.cursor()





#enter table names here
bookTable = "books"

#desinging a window

root = Tk()
root.title("Book Management Dashboard")
root.geometry("1180x760")
root.minsize(720, 560)
root.configure(bg="#f4f1ea")

NAVY = "#17243b"
GOLD = "#c9a46a"
CREAM = "#f4f1ea"
WHITE = "#fffdf8"
INK = "#1d2939"
MUTED = "#7b8493"

sidebar = Frame(root, bg=NAVY, width=284)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

Label(sidebar, text="THE LIBRARY", bg=NAVY, fg=GOLD,
      font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=34, pady=(38, 0))

sidebar_title = Label(sidebar, text="Book\nManagement", bg=NAVY, fg="white",
                      font=("Georgia", 27, "bold"), justify="left")
sidebar_title.pack(anchor="w", padx=34, pady=(18, 40))

nav = Frame(sidebar, bg=NAVY)
nav.pack(fill="x")

nav_items = [
    ("Overview", None),
    ("Catalog", viewbook),
    ("Members", registermember),
    ("Circulation", circulation),
    ("Add book", addbook),
    ("Issue book", issuebook),
    ("Return book", returnbook),
    ("Delete book", deletebook),
    ("Request book", requestbook),
]

for index, (text, command) in enumerate(nav_items):
    bg = "#263650" if index == 0 else NAVY
    fg = WHITE if index == 0 else "#bbc4d2"
    btn = Button(nav, text=text, command=command if command else lambda: None,
                 bg=bg, fg=fg, activebackground="#263650", activeforeground=WHITE,
                 font=("Segoe UI", 11, "bold" if index == 0 else "normal"),
                 bd=0, cursor="hand2", anchor="w", padx=34, pady=13)
    btn.pack(fill="x", pady=2)

Label(sidebar, text="SYSTEM STATUS", bg=NAVY, fg="#7f8da3",
      font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=34, pady=(28, 8))
Label(sidebar, text="●  Database connected", bg=NAVY, fg="#91c7a5",
      font=("Segoe UI", 9)).pack(anchor="w", padx=34)

main_container = Frame(root, bg=CREAM)
main_container.pack(side="left", fill="both", expand=True, padx=46, pady=38)
main_canvas = Canvas(main_container, bg=CREAM, highlightthickness=0)
main_scrollbar = ttk.Scrollbar(main_container, orient="vertical",
                               command=main_canvas.yview)
main_canvas.configure(yscrollcommand=main_scrollbar.set)
main_canvas.pack(side="left", fill="both", expand=True)
main_scrollbar.pack(side="right", fill="y")
main = Frame(main_canvas, bg=CREAM)
main_window = main_canvas.create_window((0, 0), window=main, anchor="nw")

def update_scroll_region(event=None):
    main_canvas.configure(scrollregion=main_canvas.bbox("all"))

main.bind("<Configure>", update_scroll_region)
main_canvas.bind(
    "<Configure>",
    lambda event: main_canvas.itemconfigure(main_window, width=event.width),
)
root.bind_all(
    "<MouseWheel>",
    lambda event: main_canvas.yview_scroll(int(-event.delta / 120), "units"),
)

top = Frame(main, bg=CREAM)
top.pack(fill="x")

welcome = Frame(top, bg=CREAM)
welcome.pack(side="left", fill="x", expand=True)
Label(welcome, text="YOUR LIBRARY AT A GLANCE", bg=CREAM, fg=MUTED,
      font=("Segoe UI", 9, "bold")).pack(anchor="w")
Label(welcome, text="Good morning, Admin", bg=CREAM, fg=INK,
      font=("Georgia", 27, "bold")).pack(anchor="w", pady=(5, 0))
Label(welcome, text="Here’s what’s happening across your library today.",
      bg=CREAM, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))
Button(top, text="+  New circulation", command=issuebook,
       bg="#315d9b", fg="white", activebackground="#274d81",
       activeforeground="white", relief="flat", cursor="hand2",
       font=("Segoe UI", 9, "bold"), padx=15, pady=10).pack(
           side="right", padx=(12, 0)
       )

stats = Frame(main, bg=CREAM)
stats.pack(fill="x", pady=(26, 22))

stat_cards = []
stat_values = []
stat_captions = []

def stat_card(parent, label, value, caption):
    card = Frame(parent, bg=WHITE, highlightbackground="#ddd8ce",
                 highlightthickness=1)
    Label(card, text=label.upper(), bg=WHITE, fg=MUTED,
          font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=16, pady=(13, 6))
    value_label = Label(card, text=str(value), bg=WHITE, fg=INK,
                        font=("Georgia", 24, "bold"))
    value_label.pack(anchor="w", padx=16)
    caption_label = Label(card, text=caption, bg=WHITE, fg=MUTED,
                          font=("Segoe UI", 8))
    caption_label.pack(anchor="w", padx=16, pady=(3, 13))
    stat_cards.append(card)
    stat_values.append(value_label)
    stat_captions.append(caption_label)

stat_card(stats, "Total collection", "—", "Books in catalog")
stat_card(stats, "Library members", "—", "Registered readers")
stat_card(stats, "Currently borrowed", "—", "Active loans")
stat_card(stats, "Overdue returns", "—", "Need your attention")

insights = Frame(main, bg=CREAM)
insights.pack(fill="both", expand=True)

recent_panel = Frame(insights, bg=WHITE, highlightbackground="#ded9cf",
                     highlightthickness=1)
category_panel = Frame(insights, bg=WHITE, highlightbackground="#ded9cf",
                       highlightthickness=1)
recent_header = Frame(recent_panel, bg=WHITE)
recent_header.pack(fill="x", padx=18, pady=(15, 2))
Label(recent_header, text="Recent circulation", bg=WHITE, fg=INK,
      font=("Segoe UI", 13, "bold")).pack(anchor="w")
Label(recent_header, text="Latest borrowing activity from your library",
      bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(2, 8))

style = ttk.Style(root)
style.configure("Library.Treeview", background=WHITE, fieldbackground=WHITE,
                foreground=INK, rowheight=29, borderwidth=0,
                font=("Segoe UI", 8))
style.configure("Library.Treeview.Heading", background="#f7f5ef",
                foreground=MUTED, font=("Segoe UI", 8, "bold"), relief="flat")
style.map("Library.Treeview", background=[("selected", "#dce6f2")],
          foreground=[("selected", INK)])
style.configure("Library.Treeview.Heading", padding=(8, 8))
history_table = ttk.Treeview(
    recent_panel, columns=("book", "member", "issued", "due", "status"),
    show="headings", height=5, style="Library.Treeview"
)
for column, heading, width in (
    ("book", "BOOK / MEMBER", 170),
    ("member", "READER", 105),
    ("issued", "ISSUED", 80),
    ("due", "DUE DATE", 85),
    ("status", "STATUS", 82),
):
    history_table.heading(column, text=heading)
    history_table.column(column, width=width, minwidth=65, stretch=True,
                         anchor="w")
history_table.pack(fill="both", expand=True, padx=10, pady=(0, 12))

Label(category_panel, text="Collection mix", bg=WHITE, fg=INK,
      font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=18, pady=(15, 2))
Label(category_panel, text="Books by category", bg=WHITE, fg=MUTED,
      font=("Segoe UI", 8)).pack(anchor="w", padx=18, pady=(0, 9))
category_list = Frame(category_panel, bg=WHITE)
category_list.pack(fill="both", expand=True, padx=18, pady=(0, 12))

actions_heading = Frame(main, bg=CREAM)
actions_heading.pack(fill="x", pady=(16, 8))
Label(actions_heading, text="Quick actions", bg=CREAM, fg=INK,
      font=("Segoe UI", 14, "bold")).pack(side="left")
Button(actions_heading, text="Refresh", command=lambda: refresh_dashboard(),
       bg=CREAM, fg="#315d9b", activebackground=CREAM, relief="flat",
       cursor="hand2", font=("Segoe UI", 9, "bold")).pack(side="right")

actions = Frame(main, bg=CREAM)
actions.pack(fill="x")

action_cards = []

def action_card(parent, title_text, description, accent, command):
    card = Frame(parent, bg=WHITE, highlightbackground="#ded9cf",
                 highlightthickness=1)

    Frame(card, bg=accent, width=5).pack(side="left", fill="y")
    content = Frame(card, bg=WHITE)
    content.pack(side="left", fill="both", expand=True, padx=22, pady=18)
    Label(content, text=title_text, bg=WHITE, fg=INK,
          font=("Segoe UI", 13, "bold")).pack(anchor="w")
    description_label = Label(content, text=description, bg=WHITE, fg=MUTED,
                              font=("Segoe UI", 9), wraplength=260, justify="left")
    description_label.pack(anchor="w", pady=(7, 14))
    Button(content, text="Open  →", command=command, bg=WHITE, fg=accent,
           activebackground=WHITE, activeforeground=INK,
           font=("Segoe UI", 9, "bold"), bd=0, cursor="hand2",
           padx=0).pack(anchor="w")
    action_cards.append((card, description_label))

action_card(actions, "Add a record", "Create a polished, organized entry for a new book.",
            "#b58a52", addbook)
action_card(actions, "Register member", "Welcome a reader to your library.",
            "#647c8d", registermember)
action_card(actions, "New circulation", "Issue a book and record its due date.",
            "#6b8d73", issuebook)

def refresh_dashboard():
    global con, cur
    con.close()
    con = connect_database()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*), COUNT(DISTINCT title) FROM books")
    total_books, unique_titles = cur.fetchone()
    cur.execute("SELECT COUNT(*) FROM members")
    member_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM issued_books")
    issued_count = cur.fetchone()[0]
    cur.execute(
        "SELECT COUNT(*) FROM issued_books WHERE due_at < CURDATE()"
    )
    overdue_count = cur.fetchone()[0]

    for label, value in zip(
        stat_values, (total_books, member_count, issued_count, overdue_count)
    ):
        label.configure(text=str(value))
    stat_captions[0].configure(text=f"{unique_titles} unique titles in catalog")

    for item in history_table.get_children():
        history_table.delete(item)
    cur.execute(
        """
        SELECT bid, title, member_name, issued_at, due_at, returned_at, removed_at
        FROM circulation_history
        ORDER BY COALESCE(issued_at, returned_at) DESC, history_id DESC
        LIMIT 8
        """
    )
    for bid, title, member_name, issued_at, due_at, returned_at, removed_at in cur.fetchall():
        if removed_at is not None:
            status = "Removed"
        elif returned_at is not None:
            status = "Returned"
        elif due_at is None:
            status = "No due date"
        elif due_at < date.today():
            status = "Overdue"
        else:
            status = "Borrowed"

        issued_label = issued_at.strftime("%b %d") if issued_at else "—"
        due_label = due_at.strftime("%b %d") if due_at else "—"
        history_table.insert(
            "", "end",
            values=(title or f"Book {bid}", member_name or "—",
                    issued_label, due_label, status),
            tags=(status.lower().replace(" ", "_"),),
        )
    history_table.tag_configure("overdue", foreground="#a45d52")
    history_table.tag_configure("borrowed", foreground="#6b8d73")
    history_table.tag_configure("removed", foreground=MUTED)

    for child in category_list.winfo_children():
        child.destroy()
    cur.execute(
        """
        SELECT COALESCE(NULLIF(TRIM(category), ''), 'Uncategorized'), COUNT(*)
        FROM books
        GROUP BY COALESCE(NULLIF(TRIM(category), ''), 'Uncategorized')
        ORDER BY COUNT(*) DESC, 1
        LIMIT 6
        """
    )
    categories = cur.fetchall()
    palette = ("#4e79a7", "#8d78b5", "#58a6a6", "#d39a55", "#718b70", "#b87575")
    largest_category = max((count for _, count in categories), default=1)
    if not categories:
        Label(category_list, text="No books in the collection yet.",
              bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=12)
    for index, (category, count) in enumerate(categories):
        row = Frame(category_list, bg=WHITE)
        row.pack(fill="x", pady=5)
        Label(row, text=category, bg=WHITE, fg=INK,
              font=("Segoe UI", 9)).pack(side="left")
        Label(row, text=str(count), bg=WHITE, fg=MUTED,
              font=("Segoe UI", 9, "bold")).pack(side="right")
        track = Frame(category_list, bg="#f0ede6", height=5)
        track.pack(fill="x", pady=(1, 2))
        track.pack_propagate(False)
        Frame(track, bg=palette[index % len(palette)]).place(
            x=0, y=0, relheight=1, relwidth=count / largest_category
        )

    update_scroll_region()

refresh_dashboard()

def reflow_dashboard(event=None):
    width = root.winfo_width()
    compact = width < 960
    sidebar_width = 190 if compact else 284
    padding = 22 if compact else 46

    sidebar.configure(width=sidebar_width)
    sidebar_title.configure(font=("Georgia", 18 if compact else 27, "bold"))
    sidebar_title.pack_configure(padx=20 if compact else 34)
    for button in nav.winfo_children():
        button.configure(padx=22 if compact else 34)
    main_container.pack_configure(padx=padding, pady=24 if compact else 38)

    stat_columns = 2 if compact else 4
    for card in stat_cards:
        card.grid_forget()
    for col in range(4):
        stats.grid_columnconfigure(col, weight=1 if col < stat_columns else 0)
    for index, card in enumerate(stat_cards):
        row, col = divmod(index, stat_columns)
        card.grid(row=row, column=col, sticky="nsew",
                  padx=(0, 10) if col < stat_columns - 1 else (0, 0),
                  pady=(0, 10) if row > 0 else (0, 0))

    insight_columns = 2 if width >= 1120 else 1
    for panel in (recent_panel, category_panel):
        panel.grid_forget()
    for col in range(2):
        insights.grid_columnconfigure(col, weight=1 if col < insight_columns else 0)
    for row in range(2):
        insights.grid_rowconfigure(row, weight=1 if row < 2 // insight_columns else 0)
    if insight_columns == 2:
        recent_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        category_panel.grid(row=0, column=1, sticky="nsew")
    else:
        recent_panel.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        category_panel.grid(row=1, column=0, sticky="nsew")

    action_columns = 1 if width < 760 else (2 if compact else 3)
    for card, description in action_cards:
        card.grid_forget()
    for col in range(3):
        actions.grid_columnconfigure(col, weight=1 if col < action_columns else 0)
    for row in range(len(action_cards)):
        actions.grid_rowconfigure(row, weight=0)
    for index, (card, description) in enumerate(action_cards):
        row, col = divmod(index, action_columns)
        card.grid(row=row, column=col, sticky="nsew",
                  padx=(0, 12) if col < action_columns - 1 else (0, 0),
                  pady=(0, 12))
        description.configure(wraplength=max(160, (width - sidebar_width - padding*2)//action_columns - 90))
        actions.grid_rowconfigure(row, weight=1)
    update_scroll_region()

root.bind("<Configure>", lambda event: reflow_dashboard() if event.widget is root else None)
root.after_idle(reflow_dashboard)

root.mainloop()
cur.close()
con.close()
