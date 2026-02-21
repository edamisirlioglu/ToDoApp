import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime


class TodoApp:

    def __init__(self, root):
        """Initialize the main application window and variables"""
        self.root = root
        self.root.title("TodoApp")
        self.root.geometry("900x650")

        # Data persistence settings
        self.data_file = "task.json"
        self.tasks = self.load_tasks()

        # Predefined categories for tasks
        self.categories = ["General", "Business", "Personal", "Shopping", "Sports", "Education"]

        # Theme color palettes (purple theme)
        self.themes = {
            "light": {
                "bg": "#F3E5F5",         
                "fg": "#000000",       
                "frame_bg": "#FFFFFF",  
                "button_bg": "#FFD700",  
                "button_fg": "#000000",
                "entry_bg": "#FFFFFF",   
                "listbox_bg": "#FFFFFF",  
                "listbox_fg": "#000000",  
                "accent": "#7B1FA2",     
                    },
            "dark": {
                "bg": "#1A002E",       
                "fg": "#FFFFFF",       
                "frame_bg": "#2D004D",   
                "button_bg": "#FDD835",   
                "button_fg": "#000000",  
                "entry_bg": "#3B0062",    
                "listbox_bg": "#2D004D",
                "listbox_fg": "#FFFFFF", 
                "accent": "#FFD700",      
            }
        }

        self.current_theme = "light"
        self.drag_data = {"index": None}

        # Initialize UI components
        self.create_widgets()
        self.apply_theme()
        self.update_task_list()

    # ---------------- DATA ----------------

    def load_tasks(self):
        """Load tasks from the JSON file. Returns a list of tasks."""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Ensure data is always returned as a list
                    if isinstance(data, list):
                        return data
                    elif isinstance(data, dict):
                        return [data]
            except Exception:
                return []
        return []

    def save_tasks(self):
        """Save the current tasks list to the JSON file"""
        with open(self.data_file, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    # ---------------- UI ----------------

    def create_widgets(self):
        """Create and arrange all GUI widgets"""

        # Top
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10, fill=tk.X)

        self.theme_button = tk.Button(top_frame, text="🌙 Dark Mode",
                                      command=self.toggle_theme,
                                      font=("Arial", 10, "bold"))
        self.theme_button.pack(side=tk.RIGHT)

        title_label = tk.Label(top_frame, text="📝 My To Do List",
                               font=("Arial", 18, "bold"))
        title_label.pack(side=tk.LEFT)

        # Input
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(input_frame, text="Task:", font=("Arial", 10)).grid(row=0, column=0, padx=5, sticky=tk.W)

        self.task_entry = tk.Entry(input_frame, width=40, font=("Arial", 11))
        self.task_entry.grid(row=0, column=1, padx=5)
        # Bind 'Enter' key to add_task function
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        tk.Label(input_frame, text="Category:", font=("Arial", 10)).grid(row=0, column=2, padx=5)

        self.category_var = tk.StringVar(value=self.categories[0])
        self.category_combo = ttk.Combobox(input_frame,
                                           textvariable=self.category_var,
                                           values=self.categories,
                                           width=12,
                                           state="readonly")
        self.category_combo.grid(row=0, column=3, padx=5)

        self.add_button = tk.Button(input_frame, text="➕ Add",
                                    command=self.add_task,
                                    font=("Arial", 10, "bold"))
        self.add_button.grid(row=0, column=4, padx=5)

        # Search
        search_frame = tk.Frame(self.root)
        search_frame.pack(pady=5, padx=10, fill=tk.X)

        tk.Label(search_frame, text="🔍 Search:", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT)
        # Real-time search as user types
        self.search_entry.bind("<KeyRelease>", lambda e: self.update_task_list())

        tk.Label(search_frame, text="Filter:", font=("Arial", 10)).pack(side=tk.LEFT, padx=15)

        self.filter_var = tk.StringVar(value="All")
        self.filter_combo = ttk.Combobox(search_frame,
                                         textvariable=self.filter_var,
                                         values=["All"] + self.categories,
                                         width=12,
                                         state="readonly")
        self.filter_combo.pack(side=tk.LEFT)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.update_task_list())

        self.clear_search_button = tk.Button(search_frame, text="Clear",
                                             command=self.clear_search)
        self.clear_search_button.pack(side=tk.LEFT, padx=5)

        # List
        list_frame = tk.Frame(self.root)
        list_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.task_listbox = tk.Listbox(list_frame,
                                       yscrollcommand=scrollbar.set,
                                       font=("Arial", 11),
                                       selectmode=tk.SINGLE)
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=self.task_listbox.yview)

        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="✓ Complete",
                  command=self.toggle_complete,
                  width=15).grid(row=0, column=0, padx=5)

        tk.Button(button_frame, text="🗑 Delete",
                  command=self.delete_task,
                  width=15).grid(row=0, column=1, padx=5)

        tk.Button(button_frame, text="🧹 Delete Completed",
                  command=self.clear_completed,
                  width=20).grid(row=0, column=2, padx=5)

        # Stats
        stats_frame = tk.Frame(self.root)
        stats_frame.pack(pady=5, fill=tk.X)

        self.stats_label = tk.Label(stats_frame, text="")
        self.stats_label.pack()

    # ---------------- TASK ACTIONS ----------------

    def add_task(self):
        """Add a new task to the list based on user input"""
        text = self.task_entry.get().strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter a task!")
            return

        task = {
            "text": text,
            "category": self.category_var.get(),
            "completed": False,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.tasks.append(task)
        self.save_tasks()
        self.update_task_list()
        self.task_entry.delete(0, tk.END)

    def toggle_complete(self):
        """Switch the completion status of the selected task"""
        sel = self.task_listbox.curselection()
        if not sel:
            return

        # Find the original index since the list might be filtered
        index = self.get_actual_index(sel[0])
        self.tasks[index]["completed"] = not self.tasks[index]["completed"]

        self.save_tasks()
        self.update_task_list()

    def delete_task(self):
        """Remove the selected task from the list"""
        sel = self.task_listbox.curselection()
        if not sel:
            return

        if messagebox.askyesno("Confirm", "Delete this task?"):
            index = self.get_actual_index(sel[0])
            del self.tasks[index]
            self.save_tasks()
            self.update_task_list()

    def clear_completed(self):
        """Remove all tasks that are marked as completed"""
        self.tasks = [t for t in self.tasks if not t["completed"]]
        self.save_tasks()
        self.update_task_list()

    # ---------------- FILTER ----------------

    def get_filtered_tasks(self):
        """Apply search and category filters to the task list"""
        search = self.search_entry.get().lower()
        category = self.filter_var.get()

        filtered = list(self.tasks)

        # Filter by category
        if category != "All":
            filtered = [t for t in filtered if t["category"] == category]

        # Filter by search keyword
        if search:
            filtered = [t for t in filtered if search in t["text"].lower()]

        return filtered

    def get_actual_index(self, display_index):
        """Maps the index from the Listbox back to the original self.tasks list"""
        filtered = self.get_filtered_tasks()
        item = filtered[display_index]
        return self.tasks.index(item)

    def update_task_list(self):
        """Refresh the Listbox display based on current tasks and filters"""
        self.task_listbox.delete(0, tk.END)

        filtered = self.get_filtered_tasks()

        for task in filtered:
            status = "✓" if task["completed"] else "○"
            text = f"{status} [{task['category']}] {task['text']}"
            self.task_listbox.insert(tk.END, text)

            if task["completed"]:
                self.task_listbox.itemconfig(tk.END, fg="gray")

        self.update_stats()

    def update_stats(self):
        """Calculate and update the summary statistics label"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t["completed"])
        pending = total - completed
        self.stats_label.config(text=f"Total: {total} | Completed: {completed} | Pending: {pending}")

    def clear_search(self):
        """Reset all filters and search fields"""
        self.search_entry.delete(0, tk.END)
        self.filter_var.set("All")
        self.update_task_list()

    # ---------------- THEME ----------------

    def toggle_theme(self):
        """Switch between Light and Dark mode"""
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        self.apply_theme()

    def apply_theme(self):
        """Apply the selected theme colors to all widgets recursively"""
        theme = self.themes[self.current_theme]

        self.root.config(bg=theme["bg"])

        def recurse(widget):
            """Helper function to traverse all child widgets"""
            try:
                if isinstance(widget, tk.Frame):
                    widget.config(bg=theme["bg"])
                elif isinstance(widget, tk.Label):
                    widget.config(bg=theme["bg"], fg=theme["fg"])
                elif isinstance(widget, tk.Button):
                    widget.config(bg=theme["button_bg"], fg=theme["button_fg"])
                elif isinstance(widget, tk.Entry):
                    widget.config(bg=theme["entry_bg"], fg=theme["fg"], insertbackground=theme["fg"])
                elif isinstance(widget, tk.Listbox):
                    widget.config(bg=theme["listbox_bg"], fg=theme["listbox_fg"])
            except:
                # Some widget-specific attributes might fail; skip them
                pass

            for child in widget.winfo_children():
                recurse(child)

        recurse(self.root)

        # Update the toggle button text
        if self.current_theme == "light":
            self.theme_button.config(text="🌙 Dark Mode")
        else:
            self.theme_button.config(text="☀ Light Mode")

        self.update_task_list()


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()