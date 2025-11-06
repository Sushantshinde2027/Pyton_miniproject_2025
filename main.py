import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt
import database

#     Initialize database
database.connect_db()

#   FUNCTIONS 
def add_student():
    if not roll_var.get() or not name_var.get() or not cgpa_var.get():
        messagebox.showerror("Error", "Please fill all fields!")
        return
    try:
        cgpa = float(cgpa_var.get())
        if cgpa < 0 or cgpa > 10:
            messagebox.showerror("Error", "CGPA must be between 0 and 10!")
            return
    except ValueError:
        messagebox.showerror("Error", "CGPA must be a number!")
        return

    database.insert_student(roll_var.get(), name_var.get(), cgpa)
    messagebox.showinfo("Success", "Student added successfully!")
    clear_fields()
    show_records()

def delete_student():
    roll = roll_delete_var.get().strip()
    if not roll:
        messagebox.showwarning("Input Needed", "Please enter Roll No to delete!")
        return
    deleted = database.delete_student(roll)
    if deleted:
        messagebox.showinfo("Deleted", f"Student with Roll No {roll} deleted successfully!")
        roll_delete_var.set("")
        show_records()
    else:
        messagebox.showerror("Not Found", f"No student found with Roll No {roll}.")

def clear_fields():
    roll_var.set("")
    name_var.set("")
    cgpa_var.set("")

def show_records():
    for row in tree.get_children():
        tree.delete(row)
    data = database.fetch_students()
    for i in data:
        tree.insert("", "end", values=i)

def analyze_class():
    data = database.fetch_students()
    if not data:
        messagebox.showwarning("No Data", "No student records available!")
        return
    df = pd.DataFrame(data, columns=["Roll No", "Name", "CGPA"])
    df.plot(x="Roll No", y="CGPA", kind="bar", color="skyblue")
    plt.title("Classwise CGPA Analysis")
    plt.xlabel("Roll Number")
    plt.ylabel("CGPA")
    plt.ylim(0, 10)
    plt.show()

def analyze_individual():
    roll = indiv_roll_var.get().strip()
    if not roll:
        messagebox.showwarning("Input Needed", "Please enter a Roll No.")
        return
    data = database.fetch_students()
    df = pd.DataFrame(data, columns=["Roll No", "Name", "CGPA"])
    student = df[df["Roll No"] == roll]
    if student.empty:
        messagebox.showerror("Not Found", f"No student found with Roll No: {roll}")
        return
    name = student.iloc[0]["Name"]
    cgpa = student.iloc[0]["CGPA"]
    plt.bar(name, cgpa, color="orange")
    plt.title(f"Individual CGPA Analysis - {name} ({roll})")
    plt.ylabel("CGPA")
    plt.ylim(0, 10)
    plt.show()

def show_topper():
    data = database.fetch_students()
    if not data:
        messagebox.showwarning("No Data", "No student records available!")
        return
    df = pd.DataFrame(data, columns=["Roll No", "Name", "CGPA"])
    topper = df.loc[df["CGPA"].idxmax()]
    messagebox.showinfo("Class Topper",
                        f"Topper:\n\nName: {topper['Name']}\nRoll No: {topper['Roll No']}\nCGPA: {topper['CGPA']}")

def show_fail_students():
    data = database.fetch_students()
    if not data:
        messagebox.showwarning("No Data", "No student records available!")
        return
    df = pd.DataFrame(data, columns=["Roll No", "Name", "CGPA"])
    fail_df = df[df["CGPA"] < 4]

    if fail_df.empty:
        messagebox.showinfo("No Failures", "No students have CGPA below 4!")
        return

    show_popup_table("Fail Students (CGPA < 4)", fail_df)

def show_average_students():
    data = database.fetch_students()
    if not data:
        messagebox.showwarning("No Data", "No student records available!")
        return
    df = pd.DataFrame(data, columns=["Roll No", "Name", "CGPA"])
    avg_df = df[(df["CGPA"] > 6) & (df["CGPA"] < 8)]

    if avg_df.empty:
        messagebox.showinfo("No Average Students", "No students have CGPA between 6 and 8!")
        return

    show_popup_table("Average Students (6 < CGPA < 8)", avg_df)

def show_popup_table(title, df):
    """Display given DataFrame in a popup Treeview window."""
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry("400x300")

    tree_popup = ttk.Treeview(win, columns=("Roll", "Name", "CGPA"), show="headings")
    tree_popup.heading("Roll", text="Roll No")
    tree_popup.heading("Name", text="Name")
    tree_popup.heading("CGPA", text="CGPA")
    tree_popup.pack(fill="both", expand=True, pady=10)

    for _, row in df.iterrows():
        tree_popup.insert("", "end", values=(row["Roll No"], row["Name"], row["CGPA"]))

#   GUI  
root = tk.Tk()
root.title("Student CGPA Analysis System")
root.geometry("700x520")

notebook = ttk.Notebook(root)
notebook.pack(pady=20, expand=True, fill="both")

#            TAB 1: ADD / DELETE STUDENT 
tab1 = ttk.Frame(notebook)
notebook.add(tab1, text="Add / Delete Student")

center_frame = ttk.Frame(tab1)
center_frame.place(relx=0.5, rely=0.5, anchor="center")

roll_var = tk.StringVar()
name_var = tk.StringVar()
cgpa_var = tk.StringVar()
roll_delete_var = tk.StringVar()

ttk.Label(center_frame, text="Add New Student", font=("Helvetica", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=5)
ttk.Label(center_frame, text="Roll No:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
ttk.Entry(center_frame, textvariable=roll_var, width=30).grid(row=1, column=1, pady=5)

ttk.Label(center_frame, text="Name:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
ttk.Entry(center_frame, textvariable=name_var, width=30).grid(row=2, column=1, pady=5)

ttk.Label(center_frame, text="CGPA:").grid(row=3, column=0, padx=10, pady=5, sticky="e")
ttk.Entry(center_frame, textvariable=cgpa_var, width=30).grid(row=3, column=1, pady=5)

ttk.Button(center_frame, text="Add Student", command=add_student).grid(row=4, column=0, columnspan=2, pady=10)

ttk.Separator(center_frame, orient="horizontal").grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
ttk.Label(center_frame, text="Delete Student", font=("Helvetica", 12, "bold")).grid(row=6, column=0, columnspan=2, pady=5)

ttk.Label(center_frame, text="Roll No:").grid(row=7, column=0, padx=10, pady=5, sticky="e")
ttk.Entry(center_frame, textvariable=roll_delete_var, width=30).grid(row=7, column=1, pady=5)
ttk.Button(center_frame, text="Delete Student", command=delete_student).grid(row=8, column=0, columnspan=2, pady=10)

#             TAB 2: VIEW RECORDS 
tab2 = ttk.Frame(notebook)
notebook.add(tab2, text="View Records")

tree = ttk.Treeview(tab2, columns=("Roll", "Name", "CGPA"), show="headings")
tree.heading("Roll", text="Roll No")
tree.heading("Name", text="Name")
tree.heading("CGPA", text="CGPA")
tree.pack(fill="both", expand=True, pady=10)

ttk.Button(tab2, text="Refresh", command=show_records).pack(pady=10)

#           TAB 3: ANALYSIS 
tab3 = ttk.Frame(notebook)
notebook.add(tab3, text="Analysis")

ttk.Label(tab3, text="Classwise CGPA Analysis", font=("Helvetica", 12, "bold")).pack(pady=10)
ttk.Button(tab3, text="Show Classwise Analysis", command=analyze_class).pack(pady=5)

ttk.Label(tab3, text="Individual CGPA Analysis", font=("Helvetica", 12, "bold")).pack(pady=20)
frame_indiv = ttk.Frame(tab3)
frame_indiv.pack(pady=5)
indiv_roll_var = tk.StringVar()
ttk.Label(frame_indiv, text="Enter Roll No:").grid(row=0, column=0, padx=5)
ttk.Entry(frame_indiv, textvariable=indiv_roll_var, width=20).grid(row=0, column=1, padx=5)
ttk.Button(frame_indiv, text="Show Individual Analysis", command=analyze_individual).grid(row=0, column=2, padx=5)

ttk.Button(tab3, text="Show Class Topper", command=show_topper).pack(pady=20)
ttk.Button(tab3, text="Show Fail Students (CGPA < 4)", command=show_fail_students).pack(pady=5)
ttk.Button(tab3, text="Show Average Students (6 < CGPA < 8)", command=show_average_students).pack(pady=5)

show_records()
root.mainloop()