import tkinter as tk
from tkinter import simpledialog
from datetime import datetime

# --- Color Palettes (Google Material 3 Dark & Light) ---
THEMES = {
    "dark": {
        "BG_TOPBAR": "#1E1F20",
        "BG_SIDEBAR": "#1E1F20",
        "BG_MAIN": "#131314",
        "BG_PANEL": "#1E1F20",
        "BG_CARD": "#282A2C",
        "BG_CARD_HOVER": "#333538",
        "BG_INPUT": "#282A2C",
        "BG_ACTIVE": "#004A77",
        "BG_HOVER": "#2B2D30",
        "BG_SELECTED_CARD": "#233044",
        "BORDER_COLOR": "#3C4043",
        "ACCENT_BLUE": "#8AB4F8",
        "BTN_BG": "#8AB4F8",
        "BTN_FG": "#062E6F",
        "BTN_HOVER": "#AECBFA",
        "STAR_GOLD": "#FDD663",
        "TEXT_PRIMARY": "#E3E3E3",
        "TEXT_MUTED": "#9AA0A6",
        "DANGER_RED": "#F28B82",
        "TOGGLE_TEXT": "☀  Light",
    },
    "light": {
        "BG_TOPBAR": "#F3F2F1",
        "BG_SIDEBAR": "#F3F2F1",
        "BG_MAIN": "#FAF9F8",
        "BG_PANEL": "#FFFFFF",
        "BG_CARD": "#FFFFFF",
        "BG_CARD_HOVER": "#F5F5F5",
        "BG_INPUT": "#FFFFFF",
        "BG_ACTIVE": "#E5E9F2",
        "BG_HOVER": "#E8E8E8",
        "BG_SELECTED_CARD": "#F0F5FC",
        "BORDER_COLOR": "#E5E5E5",
        "ACCENT_BLUE": "#2564CF",
        "BTN_BG": "#2564CF",
        "BTN_FG": "#FFFFFF",
        "BTN_HOVER": "#1E4FA3",
        "STAR_GOLD": "#F2B705",
        "TEXT_PRIMARY": "#292827",
        "TEXT_MUTED": "#605E5C",
        "DANGER_RED": "#C50F1F",
        "TOGGLE_TEXT": "🌙  Dark",
    },
}


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To Do- version 1.0 by@dayan")
        self.root.geometry("1180x700")
        self.root.minsize(960, 580)

        self.theme_name = "dark"
        self.c = THEMES[self.theme_name]

        self.current_view = "My Day"
        self.search_query = ""
        self.show_completed = True
        self.sort_ascending = True
        self.custom_lists = []
        self.nav_widgets = {}
        self.tasks = []
        self.next_id = 1
        self.selected_task = None

        self._build_ui()

    def _build_ui(self):
        self.root.configure(bg=self.c["BG_MAIN"])
        self._build_topbar()
        self._build_body()
        self.refresh_all()

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.c = THEMES[self.theme_name]
        for widget in self.root.winfo_children():
            widget.destroy()
        self._build_ui()

    # --- Hover Helper ---
    def _bind_hover(self, widgets, normal_bg, hover_bg):
        def on_enter(e):
            for w in widgets:
                w.config(bg=hover_bg)

        def on_leave(e):
            for w in widgets:
                w.config(bg=normal_bg)

        for w in widgets:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

    # ==========================================================
    # 1. TOP BAR
    # ==========================================================
    def _build_topbar(self):
        c = self.c
        topbar = tk.Frame(
            self.root, bg=c["BG_TOPBAR"], height=48, highlightbackground=c["BORDER_COLOR"], highlightthickness=1
        )
        topbar.pack(side=tk.TOP, fill=tk.X)
        topbar.pack_propagate(False)

        # Left Brand
        brand = tk.Frame(topbar, bg=c["BG_TOPBAR"])
        brand.pack(side=tk.LEFT, padx=16)
        tk.Label(brand, text="✔", font=("Segoe UI", 12, "bold"), bg=c["BG_TOPBAR"], fg=c["ACCENT_BLUE"]).pack(side=tk.LEFT)
        tk.Label(brand, text=" To Do", font=("Segoe UI", 11, "bold"), bg=c["BG_TOPBAR"], fg=c["TEXT_PRIMARY"]).pack(side=tk.LEFT)

        # Center Search Box
        search_wrap = tk.Frame(topbar, bg=c["BG_INPUT"], highlightbackground=c["BORDER_COLOR"], highlightthickness=1)
        search_wrap.place(relx=0.5, rely=0.5, anchor="center", width=360, height=30)

        tk.Label(search_wrap, text="🔍", font=("Segoe UI", 9), bg=c["BG_INPUT"], fg=c["TEXT_MUTED"], padx=8).pack(side=tk.LEFT)
        self.top_search_var = tk.StringVar(value=self.search_query)
        self.top_search_var.trace_add("write", lambda *_: self._on_search(self.top_search_var.get()))
        self.top_search = tk.Entry(
            search_wrap,
            textvariable=self.top_search_var,
            font=("Segoe UI", 10),
            bg=c["BG_INPUT"],
            fg=c["TEXT_PRIMARY"],
            insertbackground=c["ACCENT_BLUE"],
            bd=0,
            relief=tk.FLAT,
        )
        self.top_search.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        # Right Theme Toggle Button
        toggle_btn = tk.Button(
            topbar,
            text=c["TOGGLE_TEXT"],
            font=("Segoe UI", 9, "bold"),
            bg=c["BG_CARD"],
            fg=c["TEXT_PRIMARY"],
            activebackground=c["BG_ACTIVE"],
            activeforeground=c["TEXT_PRIMARY"],
            bd=0,
            highlightbackground=c["BORDER_COLOR"],
            highlightthickness=1,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.toggle_theme,
        )
        toggle_btn.pack(side=tk.RIGHT, padx=16)
        self._bind_hover([toggle_btn], c["BG_CARD"], c["BG_CARD_HOVER"])

    # ==========================================================
    # 2. THREE-PANE BODY
    # ==========================================================
    def _build_body(self):
        self.body = tk.Frame(self.root, bg=self.c["BG_MAIN"])
        self.body.pack(fill=tk.BOTH, expand=True)

        self._build_sidebar()
        self._build_center_area()
        self._build_details_panel()

    # --- LEFT SIDEBAR ---
    def _build_sidebar(self):
        c = self.c
        self.sidebar = tk.Frame(
            self.body, bg=c["BG_SIDEBAR"], width=240, highlightbackground=c["BORDER_COLOR"], highlightthickness=1
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # Smart Lists Container
        self.smart_nav_frame = tk.Frame(self.sidebar, bg=c["BG_SIDEBAR"])
        self.smart_nav_frame.pack(fill=tk.X, pady=(6, 4))

        # Divider
        tk.Frame(self.sidebar, bg=c["BORDER_COLOR"], height=1).pack(fill=tk.X, padx=14, pady=8)

        # Custom Lists Header
        tk.Label(
            self.sidebar,
            text="Lists",
            font=("Segoe UI", 9, "bold"),
            bg=c["BG_SIDEBAR"],
            fg=c["TEXT_MUTED"],
            anchor="w",
        ).pack(fill=tk.X, padx=16, pady=(0, 4))

        self.custom_nav_frame = tk.Frame(self.sidebar, bg=c["BG_SIDEBAR"])
        self.custom_nav_frame.pack(fill=tk.BOTH, expand=True)

        # Bottom "+ New list" Button
        new_list_btn = tk.Label(
            self.sidebar,
            text="  +   New list",
            font=("Segoe UI", 10),
            bg=c["BG_SIDEBAR"],
            fg=c["ACCENT_BLUE"],
            anchor="w",
            cursor="hand2",
            pady=12,
            padx=12,
        )
        new_list_btn.pack(side=tk.BOTTOM, fill=tk.X)
        new_list_btn.bind("<Button-1>", lambda e: self.add_custom_list())
        self._bind_hover([new_list_btn], c["BG_SIDEBAR"], c["BG_HOVER"])

    def _render_sidebar(self):
        for frame in (self.smart_nav_frame, self.custom_nav_frame):
            for w in frame.winfo_children():
                w.destroy()

        smart_views = [
            ("My Day", "☀"),
            ("Important", "★"),
            ("Planned", "📅"),
            ("Tasks", "⌂"),
        ]

        for name, icon in smart_views:
            self._create_nav_item(self.smart_nav_frame, name, icon, self._count_for_view(name))

        for lst in self.custom_lists:
            self._create_nav_item(self.custom_nav_frame, lst, "☰", self._count_for_view(lst))

    def _create_nav_item(self, parent, name, icon, count):
        c = self.c
        is_active = self.current_view == name
        bg = c["BG_ACTIVE"] if is_active else c["BG_SIDEBAR"]
        fg = c["ACCENT_BLUE"] if is_active else c["TEXT_PRIMARY"]
        weight = "bold" if is_active else "normal"

        row = tk.Frame(parent, bg=bg, cursor="hand2")
        row.pack(fill=tk.X, padx=6, pady=1)

        # Blue left indicator bar for active view
        bar = tk.Frame(row, bg=c["ACCENT_BLUE"] if is_active else bg, width=3)
        bar.pack(side=tk.LEFT, fill=tk.Y, pady=4)

        lbl = tk.Label(
            row,
            text=f"  {icon}   {name}",
            font=("Segoe UI", 10, weight),
            bg=bg,
            fg=fg,
            anchor="w",
            pady=7,
        )
        lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        cnt = tk.Label(
            row,
            text=str(count) if count > 0 else "",
            font=("Segoe UI", 9),
            bg=bg,
            fg=c["TEXT_MUTED"],
            padx=10,
        )
        cnt.pack(side=tk.RIGHT)

        for w in (row, bar, lbl, cnt):
            w.bind("<Button-1>", lambda e, v=name: self.switch_view(v))

        if not is_active:
            self._bind_hover([row, bar, lbl, cnt], bg, c["BG_HOVER"])

    # --- CENTER MAIN AREA ---
    def _build_center_area(self):
        c = self.c
        self.center = tk.Frame(self.body, bg=c["BG_MAIN"])
        self.center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Header Row
        header = tk.Frame(self.center, bg=c["BG_MAIN"])
        header.pack(fill=tk.X, padx=26, pady=(20, 12))

        left_head = tk.Frame(header, bg=c["BG_MAIN"])
        left_head.pack(side=tk.LEFT)

        self.view_title = tk.Label(
            left_head,
            text=self.current_view,
            font=("Segoe UI", 20, "bold"),
            bg=c["BG_MAIN"],
            fg=c["ACCENT_BLUE"],
            anchor="w",
        )
        self.view_title.pack(anchor="w")

        self.date_label = tk.Label(
            left_head,
            text=datetime.now().strftime("%A, %B %d") if self.current_view == "My Day" else "",
            font=("Segoe UI", 10),
            bg=c["BG_MAIN"],
            fg=c["TEXT_MUTED"],
            anchor="w",
        )
        self.date_label.pack(anchor="w")

        # Sort Button on Right
        sort_btn = tk.Label(
            header,
            text="⇅ Sort",
            font=("Segoe UI", 10),
            bg=c["BG_MAIN"],
            fg=c["TEXT_MUTED"],
            cursor="hand2",
            padx=10,
            pady=4,
        )
        sort_btn.pack(side=tk.RIGHT, anchor="n", pady=6)
        sort_btn.bind("<Button-1>", lambda e: self.toggle_sort())
        self._bind_hover([sort_btn], c["BG_MAIN"], c["BG_HOVER"])

        # Add Task Card
        input_card = tk.Frame(self.center, bg=c["BG_INPUT"], highlightbackground=c["BORDER_COLOR"], highlightthickness=1)
        input_card.pack(fill=tk.X, padx=26, pady=(0, 14))

        tk.Label(input_card, text="⊕", font=("Segoe UI", 14), bg=c["BG_INPUT"], fg=c["ACCENT_BLUE"], padx=12).pack(side=tk.LEFT)

        self.placeholder = "Add a task"
        self.task_entry = tk.Entry(
            input_card,
            font=("Segoe UI", 10),
            bg=c["BG_INPUT"],
            fg=c["TEXT_MUTED"],
            bd=0,
            relief=tk.FLAT,
            insertbackground=c["ACCENT_BLUE"],
        )
        self.task_entry.insert(0, self.placeholder)
        self.task_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=11)
        self.task_entry.bind("<FocusIn>", self._clear_placeholder)
        self.task_entry.bind("<FocusOut>", self._restore_placeholder)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        add_btn = tk.Button(
            input_card,
            text="Add",
            font=("Segoe UI", 9, "bold"),
            bg=c["BTN_BG"],
            fg=c["BTN_FG"],
            activebackground=c["BTN_HOVER"],
            activeforeground=c["BTN_FG"],
            bd=0,
            padx=14,
            pady=5,
            cursor="hand2",
            command=self.add_task,
        )
        add_btn.pack(side=tk.RIGHT, padx=10, pady=6)
        self._bind_hover([add_btn], c["BTN_BG"], c["BTN_HOVER"])

        # Scrollable Task List
        list_wrap = tk.Frame(self.center, bg=c["BG_MAIN"])
        list_wrap.pack(fill=tk.BOTH, expand=True, padx=26, pady=(0, 16))

        self.canvas = tk.Canvas(list_wrap, bg=c["BG_MAIN"], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(list_wrap, orient="vertical", command=self.canvas.yview)
        self.task_container = tk.Frame(self.canvas, bg=c["BG_MAIN"])

        self.task_container.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_win = self.canvas.create_window((0, 0), window=self.task_container, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_win, width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    # --- RIGHT DETAILS PANEL ---
    def _build_details_panel(self):
        c = self.c
        self.details = tk.Frame(
            self.body, bg=c["BG_PANEL"], width=320, highlightbackground=c["BORDER_COLOR"], highlightthickness=1
        )
        self.details.pack(side=tk.RIGHT, fill=tk.Y)
        self.details.pack_propagate(False)

    def _render_details_panel(self):
        c = self.c
        for w in self.details.winfo_children():
            w.destroy()

        task = self.selected_task
        if not task:
            tk.Label(
                self.details,
                text="Select a task to view details",
                font=("Segoe UI", 10),
                bg=c["BG_PANEL"],
                fg=c["TEXT_MUTED"],
            ).pack(expand=True)
            return

        # Top Task Title Row
        top = tk.Frame(self.details, bg=c["BG_PANEL"])
        top.pack(fill=tk.X, padx=18, pady=(20, 10))

        chk = tk.Label(
            top,
            text="✔" if task["done"] else "○",
            font=("Segoe UI", 13, "bold"),
            bg=c["BG_PANEL"],
            fg=c["ACCENT_BLUE"] if task["done"] else c["TEXT_MUTED"],
            cursor="hand2",
        )
        chk.pack(side=tk.LEFT, anchor="n", padx=(0, 10))
        chk.bind("<Button-1>", lambda e: self.toggle_done(task))

        title_font = ("Segoe UI", 12, "bold overstrike") if task["done"] else ("Segoe UI", 12, "bold")
        tk.Label(
            top,
            text=task["text"],
            font=title_font,
            bg=c["BG_PANEL"],
            fg=c["TEXT_MUTED"] if task["done"] else c["TEXT_PRIMARY"],
            wraplength=235,
            justify="left",
            anchor="w",
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Steps (Subtasks)
        steps_frame = tk.Frame(self.details, bg=c["BG_PANEL"])
        steps_frame.pack(fill=tk.X, padx=18, pady=(4, 8))

        for step in task["steps"]:
            s_row = tk.Frame(steps_frame, bg=c["BG_PANEL"])
            s_row.pack(fill=tk.X, pady=3)

            s_chk = tk.Label(
                s_row,
                text="✔" if step["done"] else "○",
                font=("Segoe UI", 10),
                bg=c["BG_PANEL"],
                fg=c["ACCENT_BLUE"] if step["done"] else c["TEXT_MUTED"],
                cursor="hand2",
            )
            s_chk.pack(side=tk.LEFT, padx=(0, 8))
            s_chk.bind("<Button-1>", lambda e, st=step: self._toggle_step(st))

            s_font = ("Segoe UI", 9, "overstrike") if step["done"] else ("Segoe UI", 9)
            tk.Label(
                s_row,
                text=step["text"],
                font=s_font,
                bg=c["BG_PANEL"],
                fg=c["TEXT_MUTED"] if step["done"] else c["TEXT_PRIMARY"],
                anchor="w",
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Add Step Input
        add_step_row = tk.Frame(steps_frame, bg=c["BG_PANEL"])
        add_step_row.pack(fill=tk.X, pady=(6, 0))
        tk.Label(add_step_row, text="+", font=("Segoe UI", 11), bg=c["BG_PANEL"], fg=c["ACCENT_BLUE"]).pack(side=tk.LEFT, padx=(0, 8))

        step_entry = tk.Entry(
            add_step_row,
            font=("Segoe UI", 9),
            bg=c["BG_PANEL"],
            fg=c["TEXT_MUTED"],
            insertbackground=c["ACCENT_BLUE"],
            bd=0,
            relief=tk.FLAT,
        )
        step_entry.insert(0, "Add step")
        step_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        step_entry.bind(
            "<FocusIn>",
            lambda e: (step_entry.delete(0, tk.END), step_entry.config(fg=c["TEXT_PRIMARY"]))
            if step_entry.get() == "Add step"
            else None,
        )
        step_entry.bind("<Return>", lambda e: self._add_step(task, step_entry.get()))

        tk.Frame(self.details, bg=c["BORDER_COLOR"], height=1).pack(fill=tk.X, padx=18, pady=10)

        # Action Rows
        self._detail_action(
            "☀",
            "Added to My Day" if task["my_day"] else "Add to My Day",
            c["ACCENT_BLUE"] if task["my_day"] else c["TEXT_PRIMARY"],
            lambda: self._toggle_my_day(task),
        )
        self._detail_action(
            "🔔",
            f"Remind me: {task['remind']}" if task["remind"] else "Remind me",
            c["ACCENT_BLUE"] if task["remind"] else c["TEXT_PRIMARY"],
            lambda: self._set_field(task, "remind", "Reminder (e.g., Tomorrow at 9:00 AM)"),
        )
        self._detail_action(
            "📅",
            f"Due: {task['due']}" if task["due"] else "Add due date",
            c["ACCENT_BLUE"] if task["due"] else c["TEXT_PRIMARY"],
            lambda: self._set_field(task, "due", "Due date (e.g., Due today, Friday)"),
        )
        self._detail_action(
            "🔁",
            f"Repeat: {task['repeat']}",
            c["TEXT_PRIMARY"],
            lambda: self._cycle_repeat(task),
        )

        tk.Frame(self.details, bg=c["BORDER_COLOR"], height=1).pack(fill=tk.X, padx=18, pady=10)

        # Notes Section
        tk.Label(
            self.details, text="📝  Add note", font=("Segoe UI", 9, "bold"), bg=c["BG_PANEL"], fg=c["TEXT_MUTED"], anchor="w"
        ).pack(fill=tk.X, padx=18, pady=(0, 4))

        note_box = tk.Text(
            self.details,
            font=("Segoe UI", 9),
            bg=c["BG_INPUT"],
            fg=c["TEXT_PRIMARY"],
            insertbackground=c["ACCENT_BLUE"],
            height=5,
            bd=0,
            wrap=tk.WORD,
            padx=8,
            pady=6,
            highlightbackground=c["BORDER_COLOR"],
            highlightthickness=1,
        )
        note_box.insert("1.0", task["note"])
        note_box.pack(fill=tk.X, padx=18)
        note_box.bind("<KeyRelease>", lambda e: self._save_note(task, note_box.get("1.0", tk.END).strip()))

        # Bottom Footer
        footer = tk.Frame(self.details, bg=c["BG_PANEL"], highlightbackground=c["BORDER_COLOR"], highlightthickness=1)
        footer.pack(side=tk.BOTTOM, fill=tk.X)

        tk.Label(footer, text=task["created"], font=("Segoe UI", 9), bg=c["BG_PANEL"], fg=c["TEXT_MUTED"], padx=16, pady=10).pack(
            side=tk.LEFT
        )
        del_btn = tk.Label(footer, text="🗑", font=("Segoe UI", 12), bg=c["BG_PANEL"], fg=c["TEXT_MUTED"], cursor="hand2", padx=16, pady=6)
        del_btn.pack(side=tk.RIGHT)
        del_btn.bind("<Button-1>", lambda e: self.delete_task(task))
        del_btn.bind("<Enter>", lambda e: del_btn.config(fg=c["DANGER_RED"], bg=c["BG_HOVER"]))
        del_btn.bind("<Leave>", lambda e: del_btn.config(fg=c["TEXT_MUTED"], bg=c["BG_PANEL"]))

    def _detail_action(self, icon, text, fg_color, command):
        c = self.c
        row = tk.Frame(self.details, bg=c["BG_PANEL"], cursor="hand2")
        row.pack(fill=tk.X, padx=12, pady=2)
        lbl = tk.Label(row, text=f"{icon}   {text}", font=("Segoe UI", 9), bg=c["BG_PANEL"], fg=fg_color, anchor="w", padx=6, pady=5)
        lbl.pack(fill=tk.X)
        row.bind("<Button-1>", lambda e: command())
        lbl.bind("<Button-1>", lambda e: command())
        self._bind_hover([row, lbl], c["BG_PANEL"], c["BG_HOVER"])

    # ==========================================================
    # 3. TASK RENDERING & LOGIC
    # ==========================================================
    def _get_filtered_tasks(self):
        result = []
        for t in self.tasks:
            if self.search_query and self.search_query.lower() not in t["text"].lower():
                continue
            if self.current_view == "My Day" and t["my_day"]:
                result.append(t)
            elif self.current_view == "Important" and t["important"]:
                result.append(t)
            elif self.current_view == "Planned" and t["due"]:
                result.append(t)
            elif self.current_view == "Tasks":
                result.append(t)
            elif self.current_view == t["list"]:
                result.append(t)

        if not self.sort_ascending:
            result = sorted(result, key=lambda x: x["text"].lower())
        return result

    def _count_for_view(self, view):
        if view == "My Day":
            return sum(1 for t in self.tasks if t["my_day"] and not t["done"])
        if view == "Important":
            return sum(1 for t in self.tasks if t["important"] and not t["done"])
        if view == "Planned":
            return sum(1 for t in self.tasks if t["due"] and not t["done"])
        if view == "Tasks":
            return sum(1 for t in self.tasks if not t["done"])
        return sum(1 for t in self.tasks if t["list"] == view and not t["done"])

    def refresh_all(self):
        self._render_sidebar()
        self._render_tasks()
        self._render_details_panel()

    def _render_tasks(self):
        c = self.c
        for w in self.task_container.winfo_children():
            w.destroy()

        visible = self._get_filtered_tasks()
        active_tasks = [t for t in visible if not t["done"]]
        completed_tasks = [t for t in visible if t["done"]]

        if not visible:
            tk.Label(
                self.task_container, text="No tasks here yet.", font=("Segoe UI", 10), bg=c["BG_MAIN"], fg=c["TEXT_MUTED"], pady=30
            ).pack()
            return

        for task in active_tasks:
            self._create_task_card(task)

        if completed_tasks:
            arrow = "⌄" if self.show_completed else "›"
            comp_header = tk.Label(
                self.task_container,
                text=f"{arrow}  Completed ({len(completed_tasks)})",
                font=("Segoe UI", 10, "bold"),
                bg=c["BG_MAIN"],
                fg=c["TEXT_MUTED"],
                anchor="w",
                cursor="hand2",
                pady=10,
                padx=4,
            )
            comp_header.pack(fill=tk.X, pady=(10, 2))
            comp_header.bind("<Button-1>", lambda e: self._toggle_completed_section())
            self._bind_hover([comp_header], c["BG_MAIN"], c["BG_HOVER"])

            if self.show_completed:
                for task in completed_tasks:
                    self._create_task_card(task)

    def _create_task_card(self, task):
        c = self.c
        is_selected = self.selected_task is task
        bg = c["BG_SELECTED_CARD"] if is_selected else c["BG_CARD"]
        border = c["ACCENT_BLUE"] if is_selected else c["BORDER_COLOR"]

        card = tk.Frame(self.task_container, bg=bg, highlightbackground=border, highlightthickness=1, cursor="hand2")
        card.pack(fill=tk.X, pady=3)

        # Checkbox
        chk = tk.Label(
            card,
            text="✔" if task["done"] else "○",
            font=("Segoe UI", 13, "bold" if task["done"] else "normal"),
            bg=bg,
            fg=c["ACCENT_BLUE"] if task["done"] else c["TEXT_MUTED"],
            padx=12,
            pady=10,
        )
        chk.pack(side=tk.LEFT)
        chk.bind("<Button-1>", lambda e, t=task: self.toggle_done(t))

        # Text + Subtitle
        text_wrap = tk.Frame(card, bg=bg)
        text_wrap.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)

        t_font = ("Segoe UI", 10, "overstrike") if task["done"] else ("Segoe UI", 10)
        t_lbl = tk.Label(
            text_wrap,
            text=task["text"],
            font=t_font,
            bg=bg,
            fg=c["TEXT_MUTED"] if task["done"] else c["TEXT_PRIMARY"],
            anchor="w",
        )
        t_lbl.pack(fill=tk.X)

        meta_parts = [task["list"]]
        if task["due"]:
            meta_parts.append(task["due"])
        if task["steps"]:
            done_steps = sum(1 for s in task["steps"] if s["done"])
            meta_parts.append(f"{done_steps} of {len(task['steps'])}")

        sub_lbl = tk.Label(
            text_wrap,
            text="  •  ".join(meta_parts),
            font=("Segoe UI", 8),
            bg=bg,
            fg=c["TEXT_MUTED"],
            anchor="w",
        )
        sub_lbl.pack(fill=tk.X)

        # Star Button
        star = tk.Label(
            card,
            text="★" if task["important"] else "☆",
            font=("Segoe UI", 14),
            bg=bg,
            fg=c["STAR_GOLD"] if task["important"] else c["TEXT_MUTED"],
            padx=14,
        )
        star.pack(side=tk.RIGHT)
        star.bind("<Button-1>", lambda e, t=task: self.toggle_important(t))

        # Click card to select
        for w in (card, text_wrap, t_lbl, sub_lbl):
            w.bind("<Button-1>", lambda e, t=task: self.select_task(t))

        if not is_selected:
            self._bind_hover([card, chk, text_wrap, t_lbl, sub_lbl, star], bg, c["BG_CARD_HOVER"])

    # ==========================================================
    # 4. ACTIONS & EVENT HANDLERS
    # ==========================================================
    def _clear_placeholder(self, event):
        if self.task_entry.get() == self.placeholder:
            self.task_entry.delete(0, tk.END)
            self.task_entry.config(fg=self.c["TEXT_PRIMARY"])

    def _restore_placeholder(self, event):
        if not self.task_entry.get().strip():
            self.task_entry.delete(0, tk.END)
            self.task_entry.insert(0, self.placeholder)
            self.task_entry.config(fg=self.c["TEXT_MUTED"])

    def add_task(self):
        text = self.task_entry.get().strip()
        if not text or text == self.placeholder:
            return

        new_task = {
            "id": self.next_id,
            "text": text,
            "list": self.current_view if self.current_view in self.custom_lists else "Tasks",
            "my_day": self.current_view == "My Day",
            "important": self.current_view == "Important",
            "done": False,
            "due": "Due today" if self.current_view == "Planned" else "",
            "remind": "",
            "repeat": "Never",
            "steps": [],
            "note": "",
            "created": "Created Today",
        }
        self.next_id += 1
        self.tasks.insert(0, new_task)
        self.selected_task = new_task
        self.task_entry.delete(0, tk.END)
        self.refresh_all()

    def select_task(self, task):
        self.selected_task = task
        self.refresh_all()

    def toggle_done(self, task):
        task["done"] = not task["done"]
        self.refresh_all()

    def toggle_important(self, task):
        task["important"] = not task["important"]
        self.refresh_all()

    def delete_task(self, task):
        self.tasks.remove(task)
        self.selected_task = self.tasks[0] if self.tasks else None
        self.refresh_all()

    def switch_view(self, view_name):
        self.current_view = view_name
        self.view_title.config(text=view_name)
        self.date_label.config(text=datetime.now().strftime("%A, %B %d") if view_name == "My Day" else "")
        self.refresh_all()

    def add_custom_list(self):
        name = simpledialog.askstring("New List", "Enter list name:", parent=self.root)
        if name and name.strip() and name.strip() not in self.custom_lists:
            self.custom_lists.append(name.strip())
            self.switch_view(name.strip())

    def _on_search(self, query):
        self.search_query = query.strip()
        self._render_tasks()

    def toggle_sort(self):
        self.sort_ascending = not self.sort_ascending
        self._render_tasks()

    def _toggle_completed_section(self):
        self.show_completed = not self.show_completed
        self._render_tasks()

    def _toggle_step(self, step):
        step["done"] = not step["done"]
        self.refresh_all()

    def _add_step(self, task, text):
        text = text.strip()
        if text and text != "Add step":
            task["steps"].append({"text": text, "done": False})
            self.refresh_all()

    def _toggle_my_day(self, task):
        task["my_day"] = not task["my_day"]
        self.refresh_all()

    def _set_field(self, task, field, prompt):
        val = simpledialog.askstring("Update Task", prompt, initialvalue=task[field], parent=self.root)
        if val is not None:
            task[field] = val.strip()
            self.refresh_all()

    def _cycle_repeat(self, task):
        options = ["Never", "Daily", "Weekly", "Monthly"]
        idx = (options.index(task["repeat"]) + 1) % len(options)
        task["repeat"] = options[idx]
        self.refresh_all()

    def _save_note(self, task, content):
        task["note"] = content


if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()