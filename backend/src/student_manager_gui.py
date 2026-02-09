import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import requests
import subprocess
import sys
import os
import time

# ================= CONFIG =================
API_URL = "http://127.0.0.1:5000"
# =========================================


# ---------- Start Flask Backend ----------
def start_backend():
    backend_path = os.path.join(os.path.dirname(__file__), "app.py")
    if os.path.exists(backend_path):
        subprocess.Popen(
            [sys.executable, backend_path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(1)


# ---------- Splash Screen ----------
def show_splash(root):
    splash = ttk.Toplevel(root)
    splash.overrideredirect(True)

    width, height = 420, 250
    x = (splash.winfo_screenwidth() - width) // 2
    y = (splash.winfo_screenheight() - height) // 2
    splash.geometry(f"{width}x{height}+{x}+{y}")

    frame = ttk.Frame(splash, padding=30)
    frame.pack(expand=True, fill=BOTH)

    ttk.Label(
        frame,
        text="Student Manager",
        font=("Segoe UI", 22, "bold"),
        bootstyle=PRIMARY
    ).pack(pady=(10, 20))

    ttk.Label(
        frame,
        text="Starting application...",
        font=("Segoe UI", 11),
        bootstyle=SECONDARY
    ).pack(pady=(0, 20))

    progress = ttk.Progressbar(
        frame,
        bootstyle=SUCCESS,
        mode="determinate",
        length=300
    )
    progress.pack()

    def load(step=0):
        progress["value"] = step
        if step < 100:
            splash.after(20, load, step + 2)
        else:
            splash.destroy()
            root.deiconify()

    load()
    return splash


# ---------- Main App ----------
class StudentManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Manager")
        self.root.geometry("520x620")

        container = ttk.Frame(root, padding=20)
        container.pack(fill=BOTH, expand=True)

        ttk.Label(
            container,
            text="Student Manager",
            font=("Segoe UI", 20, "bold"),
            bootstyle=PRIMARY
        ).pack(pady=10)

        # Name
        ttk.Label(container, text="Name").pack(anchor=W)
        self.name_entry = ttk.Entry(container)
        self.name_entry.pack(fill=X, pady=5)

        # Age
        ttk.Label(container, text="Age").pack(anchor=W)
        self.age_entry = ttk.Entry(container)
        self.age_entry.pack(fill=X, pady=5)

        # Buttons
        ttk.Button(
            container,
            text="Add Student",
            bootstyle=SUCCESS,
            command=self.add_student
        ).pack(fill=X, pady=5)

        ttk.Button(
            container,
            text="Load Students",
            bootstyle=PRIMARY,
            command=self.load_students
        ).pack(fill=X, pady=5)

        # Student List
        self.list_frame = ttk.Frame(container)
        self.list_frame.pack(fill=BOTH, expand=True, pady=10)

        self.students = {}

    # ---------- API ----------
    def add_student(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()

        if not name or not age.isdigit():
            messagebox.showerror("Error", "Enter valid name and age")
            return

        try:
            res = requests.post(
                f"{API_URL}/students",
                json={"name": name, "age": int(age)}
            )
            if res.status_code == 201:
                self.name_entry.delete(0, tk.END)
                self.age_entry.delete(0, tk.END)
                self.load_students()
            else:
                messagebox.showerror("Error", res.json().get("error"))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def load_students(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        try:
            res = requests.get(f"{API_URL}/students")
            if res.status_code == 200:
                for student in res.json():
                    self.add_row(student)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def add_row(self, student):
        sid = student["id"]
        self.students[sid] = student

        row = ttk.Frame(self.list_frame)
        row.pack(fill=X, pady=4)

        ttk.Label(
            row,
            text=f"{student['name']} ({student['age']})",
            bootstyle=INVERSE
        ).pack(side=LEFT, padx=5)

        ttk.Button(
            row,
            text="Edit",
            bootstyle=WARNING,
            command=lambda: self.edit_student(sid)
        ).pack(side=RIGHT, padx=3)

        ttk.Button(
            row,
            text="Delete",
            bootstyle=DANGER,
            command=lambda: self.delete_student(sid)
        ).pack(side=RIGHT, padx=3)

    def delete_student(self, sid):
        if not messagebox.askyesno("Confirm", "Delete this student?"):
            return

        try:
            requests.delete(f"{API_URL}/students/{sid}")
            self.load_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def edit_student(self, sid):
        student = self.students[sid]

        win = ttk.Toplevel(self.root)
        win.title("Edit Student")
        win.geometry("300x220")
        win.padding = 20

        ttk.Label(win, text="Name").pack(anchor=W)
        name_entry = ttk.Entry(win)
        name_entry.insert(0, student["name"])
        name_entry.pack(fill=X, pady=5)

        ttk.Label(win, text="Age").pack(anchor=W)
        age_entry = ttk.Entry(win)
        age_entry.insert(0, student["age"])
        age_entry.pack(fill=X, pady=5)

        def save():
            name = name_entry.get().strip()
            age = age_entry.get().strip()
            if not name or not age.isdigit():
                messagebox.showerror("Error", "Invalid input")
                return
            requests.put(
                f"{API_URL}/students/{sid}",
                json={"name": name, "age": int(age)}
            )
            win.destroy()
            self.load_students()

        ttk.Button(
            win,
            text="Save",
            bootstyle=SUCCESS,
            command=save
        ).pack(pady=10)

# ---------- RUN ----------
if __name__ == "__main__":
    start_backend()

    root = ttk.Window(themename="darkly")
    root.withdraw()

    show_splash(root)
    StudentManagerApp(root)

    root.mainloop()
