import tkinter as tk
from datetime import datetime

# --- Microsoft To Do Color Palette ---
BG_MAIN = "#FAF9F8"
BG_SIDEBAR = "#F3F2F1"
BG_ACTIVE = "#E1DFDD"
BG_CARD = "#FFFFFF"
BORDER_COLOR = "#EDEBE9"
ACCENT_BLUE = "#2564CF"
TEXT_PRIMARY = "#292827"
TEXT_MUTED = "#605E5C"
DANGER_RED = "#C50F1F"


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To Do")
        self.root.geometry("820x560")
        self.root.minsize(680, 450)
        self.root.configure(bg=BG_MAIN)

        self.tasks = []
        self.current_view = "My Day"
        self.nav_buttons = {}

        self._build_sidebar()
        self._build_main_area()
        self.render_tasks()

    # --- Sidebar ---
    def _build_sidebar(self):
        self.sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=220)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        app_title = tk.Label(
            self.sidebar,
            text="To Do",
            font=("Segoe UI", 16, "bold"),
            bg=BG_SIDEBAR,
            fg=ACCENT_BLUE,
            anchor="w",
        )
        app_title.pack(fill=tk.X, padx=20, pady=(22, 16))

        views = [
            ("My Day", "☀"),
            ("Important", "★"),
            ("Completed", "✓"),
            ("All Tasks", "☰"),
        ]

        for name, icon in views:
            btn_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR, cursor="hand2")
            btn_frame.pack(fill=tk.X, padx=8, pady=2)

            lbl = tk.Label(
                btn_frame,
                text=f"  {icon}   {name}",
                font=("Segoe UI", 11),
                bg=BG_SIDEBAR,
                fg=TEXT_PRIMARY,
                anchor="w",
                pady=9,
            )
            lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

            count_lbl = tk.Label(
                btn_frame,
                text="0",
                font=("Segoe UI", 10),
                bg=BG_SIDEBAR,
                fg=TEXT_MUTED,
                padx=12,
            )
            count_lbl.pack(side=tk.RIGHT)

            for widget in (btn_frame, lbl, count_lbl):
                widget.bind("<Button-1>", lambda e, v=name: self.switch_view(v))

            self.nav_buttons[name] = (btn_frame, lbl, count_lbl)

    # --- Main Content Area ---
    def _build_main_area(self):
        self.main = tk.Frame(self.root, bg=BG_MAIN)
        self.main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Header
        header = tk.Frame(self.main, bg=BG_MAIN)
        header.pack(fill=tk.X, padx=28, pady=(24, 14))

        self.view_title = tk.Label(
            header,
            text="My Day",
            font=("Segoe UI", 22, "bold"),
            bg=BG_MAIN,
            fg=ACCENT_BLUE,
            anchor="w",
        )
        self.view_title.pack(fill=tk.X)

        today_str = datetime.now().strftime("%A, %B %d")
        self.date_label = tk.Label(
            header,
            text=today_str,
            font=("Segoe UI", 10),
            bg=BG_MAIN,
            fg=TEXT_MUTED,
            anchor="w",
        )
        self.date_label.pack(fill=tk.X, pady=(2, 0))

        # Add Task Input Card
        input_card = tk.Frame(
            self.main,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        input_card.pack(fill=tk.X, padx=28, pady=(0, 14))

        plus_lbl = tk.Label(
            input_card,
            text="+",
            font=("Segoe UI", 16),
            bg=BG_CARD,
            fg=ACCENT_BLUE,
            padx=14,
        )
        plus_lbl.pack(side=tk.LEFT)

        self.placeholder = "Add a task"
        self.task_entry = tk.Entry(
            input_card,
            font=("Segoe UI", 11),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            bd=0,
            relief=tk.FLAT,
            insertbackground=ACCENT_BLUE,
        )
        self.task_entry.insert(0, self.placeholder)
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=11)

        self.task_entry.bind("<FocusIn>", self._clear_placeholder)
        self.task_entry.bind("<FocusOut>", self._restore_placeholder)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = tk.Button(
            input_card,
            text="Add",
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_BLUE,
            fg="#FFFFFF",
            activebackground="#1E4FA3",
            activeforeground="#FFFFFF",
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.add_task,
        )
        add_btn.pack(side=tk.RIGHT, padx=10, pady=6)

        # Scrollable Task Container
        list_wrapper = tk.Frame(self.main, bg=BG_MAIN)
        list_wrapper.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))

        self.canvas = tk.Canvas(list_wrapper, bg=BG_MAIN, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(
            list_wrapper, orient="vertical", command=self.canvas.yview
        )
        self.task_container = tk.Frame(self.canvas, bg=BG_MAIN)

        self.task_container.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.task_container, anchor="nw"
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Enable mousewheel scrolling
        self.canvas.bind_all(
            "<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"),
        )

    # --- Placeholder Helpers ---
    def _clear_placeholder(self, event):
        if self.task_entry.get() == self.placeholder:
            self.task_entry.delete(0, tk.END)
            self.task_entry.config(fg=TEXT_PRIMARY)

    def _restore_placeholder(self, event):
        if not self.task_entry.get().strip():
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, self.placeholder)
            self.task_entry.config(fg=TEXT_MUTED)

    # --- Task Operations ---
    def add_task(self):
        text = self.task_entry.get().strip()
        if not text or text == self.placeholder:
            return

        new_task = {
            "text": text,
            "done": False,
            "important": self.current_view == "Important",
        }
        self.tasks.insert(0, new_task)

        self.task_entry.delete(0, tk.END)
        self.render_tasks()

    def toggle_done(self, task):
        task["done"] = not task["done"]
        self.render_tasks()

    def toggle_important(self, task):
        task["important"] = not task["important"]
        self.render_tasks()

    def delete_task(self, task):
        self.tasks.remove(task)
        self.render_tasks()

    def switch_view(self, view_name):
        self.current_view = view_name
        self.view_title.config(text=view_name)
        if view_name == "My Day":
            self.date_label.config(text=datetime.now().strftime("%A, %B %d"))
        else:
            self.date_label.config(text="")
        self.render_tasks()

    # --- Rendering ---
    def _get_filtered_tasks(self):
        if self.current_view == "My Day":
            return [t for t in self.tasks if not t["done"]]
        if self.current_view == "Important":
            return [t for t in self.tasks if t["important"] and not t["done"]]
        if self.current_view == "Completed":
            return [t for t in self.tasks if t["done"]]
        return self.tasks

    def _update_sidebar_styles(self):
        counts = {
            "My Day": sum(1 for t in self.tasks if not t["done"]),
            "Important": sum(1 for t in self.tasks if t["important"] and not t["done"]),
            "Completed": sum(1 for t in self.tasks if t["done"]),
            "All Tasks": len(self.tasks),
        }

        for name, (frame, lbl, count_lbl) in self.nav_buttons.items():
            is_active = name == self.current_view
            bg = BG_ACTIVE if is_active else BG_SIDEBAR
            font_weight = "bold" if is_active else "normal"
            fg = ACCENT_BLUE if is_active else TEXT_PRIMARY

            frame.config(bg=bg)
            lbl.config(bg=bg, fg=fg, font=("Segoe UI", 11, font_weight))
            count_lbl.config(
                bg=bg, text=str(counts[name]) if counts[name] > 0 else ""
            )

    def render_tasks(self):
        self._update_sidebar_styles()

        for widget in self.task_container.winfo_children():
            widget.destroy()

        visible_tasks = self._get_filtered_tasks()

        if not visible_tasks:
            empty_lbl = tk.Label(
                self.task_container,
                text="No tasks here yet.",
                font=("Segoe UI", 11),
                bg=BG_MAIN,
                fg=TEXT_MUTED,
                pady=30,
            )
            empty_lbl.pack()
            return

        for task in visible_tasks:
            self._create_task_card(task)

    def _create_task_card(self, task):
        card = tk.Frame(
            self.task_container,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        card.pack(fill=tk.X, pady=4)

        # Circle Check Button
        check_icon = "●" if task["done"] else "○"
        check_color = ACCENT_BLUE if task["done"] else TEXT_MUTED
        check_btn = tk.Label(
            card,
            text=check_icon,
            font=("Segoe UI", 14),
            bg=BG_CARD,
            fg=check_color,
            cursor="hand2",
            padx=14,
            pady=10,
        )
        check_btn.pack(side=tk.LEFT)
        check_btn.bind("<Button-1>", lambda e, t=task: self.toggle_done(t))

        # Task Text
        text_font = ("Segoe UI", 11, "overstrike") if task["done"] else ("Segoe UI", 11)
        text_color = TEXT_MUTED if task["done"] else TEXT_PRIMARY
        task_lbl = tk.Label(
            card,
            text=task["text"],
            font=text_font,
            bg=BG_CARD,
            fg=text_color,
            anchor="w",
        )
        task_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Delete Button
        del_btn = tk.Label(
            card,
            text="✕",
            font=("Segoe UI", 10),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            cursor="hand2",
            padx=10,
        )
        del_btn.pack(side=tk.RIGHT)
        del_btn.bind("<Button-1>", lambda e, t=task: self.delete_task(t))
        del_btn.bind("<Enter>", lambda e, b=del_btn: b.config(fg=DANGER_RED))
        del_btn.bind("<Leave>", lambda e, b=del_btn: b.config(fg=TEXT_MUTED))

        # Star (Important) Button
        star_icon = "★" if task["important"] else "☆"
        star_color = ACCENT_BLUE if task["important"] else TEXT_MUTED
        star_btn = tk.Label(
            card,
            text=star_icon,
            font=("Segoe UI", 14),
            bg=BG_CARD,
            fg=star_color,
            cursor="hand2",
            padx=8,
        )
        star_btn.pack(side=tk.RIGHT)
        star_btn.bind("<Button-1>", lambda e, t=task: self.toggle_important(t))


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()