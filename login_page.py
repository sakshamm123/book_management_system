from tkinter import Tk,Label,Frame,Entry,FLAT,Canvas,Button
from PIL import ImageTk,Image
from tkinter import messagebox
import os
import subprocess
import sys
from database import connect_database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def open_program(filename):
    subprocess.call([sys.executable, os.path.join(BASE_DIR, filename)], cwd=BASE_DIR)


def run_program():
    open_program("homepage.py")
    root.destroy()

def run_program1():
    open_program("signuppage.py")
    root.destroy()

def forgot_Password():
    open_program("forgot_password.py")
    root.destroy()


root=Tk()
root.title("Library Login")
root.maxsize(False,False)
root.geometry("900x620")
root.configure(bg="#0f172a")

def check_data():
    if username_entry.get()=='' or password_entry.get()=='':
        messagebox.showerror('Error','All fields are required',parent=root)

    else:
        try:
            con = connect_database()
            cur = con.cursor()
            cur.execute('select * from employee where username=%s and password=%s',(username_entry.get(),password_entry.get()))
            row=cur.fetchone()
            if row == None:
                messagebox.showerror('Error','Invalid USERNAME & PASSWORD',parent=root)
                                   
            else:
                messagebox.showinfo('Success','Welcome',parent=root)
                run_program()
            con.close()
        except Exception as es:
            messagebox.showerror('Error',f'Error due to {str(es)}',parent=root)
            #messagebox.showinfo('Success','Successfully Login',parent=self.root)





left = Frame(root, bg="#111827", width=330)
left.pack(side="left", fill="y")
Label(left, text="LIBRARY", bg="#111827", fg="#60a5fa",
      font=("Segoe UI", 13, "bold")).place(x=36, y=38)
Label(left, text="Welcome\nback", bg="#111827", fg="white",
      font=("Segoe UI", 34, "bold"), justify="left").place(x=36, y=180)
Label(left, text="Access your book management\nworkspace.",
      bg="#111827", fg="#94a3b8", font=("Segoe UI", 11),
      justify="left").place(x=36, y=270)

lgn_frame = Frame(root, bg="#0f172a")
lgn_frame.place(relx=0.46, rely=0.12, relwidth=0.46, relheight=0.76)


        # ========================================================================
        # ============ Sign In label =============================================
        # ========================================================================
sign_in_label = Label(lgn_frame, text="Sign in", bg="#0f172a", fg="white",
                      font=("Segoe UI", 22, "bold"))
sign_in_label.place(x=55, y=18)
        # ========================================================================
        # ============================username====================================
        # ========================================================================
username_label = Label(lgn_frame, text="Username", bg="#0f172a", fg="#cbd5e1",
                                    font=("Segoe UI", 11, "bold"))
username_label.place(x=55, y=90)

username_entry = Entry(lgn_frame, highlightthickness=1, relief="solid", bd=0,
                       bg="#1e293b", fg="white", insertbackground="white",
                       font=("Segoe UI", 12))
username_entry.place(x=55, y=120, width=300, height=42)

username_line = Canvas(lgn_frame, width=300, height=2.0, bg="#bdb9b1", highlightthickness=0)
username_line.place(x=55, y=230)

        # ========================================================================
        # ============================password====================================
        # ========================================================================
password_label = Label(lgn_frame, text="Password", bg="#0f172a", fg="#cbd5e1",
                                    font=("Segoe UI", 11, "bold"))
password_label.place(x=55, y=180)

password_entry = Entry(lgn_frame, highlightthickness=1, relief="solid", bd=0,
                       bg="#1e293b", fg="white", insertbackground="white",
                       font=("Segoe UI", 12), show="*")
password_entry.place(x=55, y=210, width=300, height=42)

password_line = Canvas(lgn_frame, width=300, height=2.0, bg="#bdb9b1", highlightthickness=0)
password_line.place(x=55, y=310)

        # ========================================================================
        # ============================login button================================
        # ========================================================================
login = Button(lgn_frame, text="SIGN IN", font=("Segoe UI", 11, "bold"),
               bd=0, bg="#2563eb", fg="white", cursor="hand2",
               activebackground="#1d4ed8", activeforeground="white",
               command=check_data)
login.place(x=55, y=280, width=300, height=46)

        # ========================================================================
        # ============================Forgot password=============================
        # ========================================================================
forgot_button = Button(lgn_frame, text="Forgot password?",
                                    font=("Segoe UI", 10), fg="#60a5fa", relief=FLAT,
                                    activebackground="#0f172a", borderwidth=0,
                                    background="#0f172a", cursor="hand2", command=forgot_Password)
forgot_button.place(x=55, y=340)
        # ========================================================================
        # ============================Sign up=============================
        # ========================================================================
user_button = Button(lgn_frame, text="New user? Create an account",
                                    font=("Segoe UI", 10), fg="#60a5fa", relief=FLAT,
                                    activebackground="#0f172a", borderwidth=0,
                                    background="#0f172a", cursor="hand2", command=run_program1)
user_button.place(x=55, y=375)

root.mainloop()
