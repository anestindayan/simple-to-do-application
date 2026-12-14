import tkinter as tk
from tkinter import messagebox

# --- Functions ---
def add_task():
    task = task_entry.get().strip()
    if task:
        task_listbox.insert(tk.END, task)
        task_entry.delete(0, tk.END)
    else:
        messagebox.showwarning("Empty Task", "Please enter a task first.")

def mark_done():
    try:
        index = task_listbox.curselection()[0]
        task = task_listbox.get(index)
        if not task.startswith("✓ "):
            task_listbox.delete(index)
            task_listbox.insert(index, f"✓ {task}")
            task_listbox.itemconfig(index, fg="gray")
    except IndexError:
        messagebox.showwarning("No Selection", "Select a task to mark as done.")

def delete_task():
    try:
        index = task_listbox.curselection()[0]
        task_listbox.delete(index)
    except IndexError:
        messagebox.showwarning("No Selection", "Select a task to delete.")

# --- Main Window ---
root = tk.Tk()
root.title("To-Do List")
root.geometry("400x450")
root.resizable(False, False)

# --- Input Box ---
task_entry = tk.Entry(root, font=("Arial", 12), width=28)
task_entry.pack(pady=15)
task_entry.bind("<Return>", lambda event: add_task())  # Lets you press Enter to add

# --- Buttons ---
btn_frame = tk.Frame(root)
btn_frame.pack(pady=5)

tk.Button(btn_frame, text="Add Task", width=10, command=add_task).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Mark Done", width=10, command=mark_done).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Delete", width=10, command=delete_task).grid(row=0, column=2, padx=5)

# --- Task List ---
task_listbox = tk.Listbox(root, font=("Arial", 12), width=36, height=14, selectmode=tk.SINGLE)
task_listbox.pack(pady=15)

root.mainloop()