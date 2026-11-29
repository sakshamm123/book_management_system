from tkinter import Tk,Label,Frame,Entry,FLAT,Canvas,Button,Text
from PIL import ImageTk,Image
from tkinter import messagebox
import os
import subprocess
import math
import random
import smtplib
from database import connect_database

mail_id="enter yur mail_id"
app_password= "enter your app password"

def send_mail():
    try:
        con = connect_database()
        cur = con.cursor()
        cur.execute("select * from issued_books where bid = %s", bookid_entry.get())
        row = cur.fetchone()
        if row == None:
            messagebox.showerror("Error !", "Check your bid again or It is not Issued", parent=root)
        elif row != None:
            cur.execute("select email from issued_books where bid = %s",bookid_entry.get())
            email=cur.fetchone()
            s = smtplib.SMTP('smtp.gmail.com', 587)
            s.starttls()
            s.login(mail_id,app_password)
            s.sendmail(mail_id, email[0], description_entry.get("1.0", "end").strip())
            messagebox.showinfo("success","Mail sent. Check your mail for more info",parent=root)
            root.destroy()
    except Exception as es:
            messagebox.showerror("Error", f"Error due to : {str(es)}", parent=root)
                
                   
        
    

root=Tk()
root.title("Request Book")
root.geometry("720x580")
root.configure(bg="#f4f1ea")
Label(root, text="THE LIBRARY", bg="#f4f1ea", fg="#a67c52",
      font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=50, pady=(38, 8))
Label(root, text="Request a book", bg="#f4f1ea", fg="#1d2939",
      font=("Georgia", 28, "bold")).pack(anchor="w", padx=50)
lgn_frame = Frame(root, bg="#fffdf8", highlightbackground="#ddd7cb",
                  highlightthickness=1)
lgn_frame.place(x=50, y=145, width=620, height=370)
Label(lgn_frame, text="BOOK ID", bg="#fffdf8", fg="#7b8493",
      font=("Segoe UI", 8, "bold")).place(x=35, y=30)
bookid_entry = Entry(lgn_frame, bg="#f7f5ef", fg="#1d2939", relief="flat",
                     font=("Segoe UI", 11))
bookid_entry.place(x=35, y=58, width=550, height=40)
Label(lgn_frame, text="DESCRIPTION", bg="#fffdf8", fg="#7b8493",
      font=("Segoe UI", 8, "bold")).place(x=35, y=125)
description_entry = Text(lgn_frame, bg="#f7f5ef", fg="#1d2939", relief="flat",
                         font=("Segoe UI", 11), padx=10, pady=10)
description_entry.place(x=35, y=153, width=550, height=110)
Button(lgn_frame, text="SEND REQUEST", bg="#17243b", fg="white",
       relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
       command=send_mail).place(x=35, y=290, width=265, height=44)
Button(lgn_frame, text="CANCEL", bg="#ece7dc", fg="#17243b",
       relief="flat", cursor="hand2", font=("Segoe UI", 9, "bold"),
       command=root.destroy).place(x=320, y=290, width=265, height=44)

root.mainloop()
