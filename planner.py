import customtkinter as ctk
import os
import json
from datetime import datetime, date
from tkcalendar import DateEntry

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "tasks.json")

PRIORITY_COLORS = {
    "High": "#d9534f",
    "Medium": "#f0ad4e",
    "Low": "#5cb85c"
}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

HOURS = ["--"] + [str(h) for h in range(1, 13)]
MINUTES = ["00", "15", "30", "45"]
AMPM = ["AM", "PM"]

class PlannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Daily Schedule & To-Do Planner")
        self.geometry("660x660")
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.header = ctk.CTkLabel(self, text="My Schedule & Tasks", font=("Segoe UI", 24, "bold"))
        self.header.pack(pady=(15, 8))
        
        self.date_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.date_frame.pack(pady=(0, 10), padx=20, fill="x")

        ctk.CTkLabel(self.date_frame, text="Select Date:", font=("Segoe UI", 14, "bold")).pack(side="left", padx=(0, 10))

        self.cal = DateEntry(
            self.date_frame,
            width=14,
            background="#1f6aa5",
            foreground="white",
            borderwidth=2,
            date_pattern="yyyy-mm-dd",
            font=("Segoe UI", 12)
        )
        self.cal.pack(side="left", padx=(0, 10))
        self.cal.bind("<<DateEntrySelected>>", lambda _: self.change_date())

        self.today_btn = ctk.CTkButton(self.date_frame, text="Today", width=70, command=self.go_today)
        self.today_btn.pack(side="left")

        self.selected_date = date.today().strftime("%Y-%m-%d")
        
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(pady=5, padx=20, fill="x")
        
        self.hour_menu = ctk.CTkOptionMenu(self.input_frame, values=HOURS, width=65)
        self.hour_menu.set("--")
        self.hour_menu.pack(side="left", padx=(0, 4))

        self.min_menu = ctk.CTkOptionMenu(self.input_frame, values=MINUTES, width=65)
        self.min_menu.set("00")
        self.min_menu.pack(side="left", padx=(0, 4))

        self.ampm_menu = ctk.CTkOptionMenu(self.input_frame, values=AMPM, width=65)
        self.ampm_menu.set("AM")
        self.ampm_menu.pack(side="left", padx=(0, 8))
        
        self.task_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Enter task or event")
        self.task_entry.pack(side="left", expand=True, fill="x", padx=(0, 8))
        self.task_entry.bind("<Return>", lambda event: self.add_task())
        
        self.priority_menu = ctk.CTkOptionMenu(
            self.input_frame,
            values=["High", "Medium", "Low"],
            width=90
        )
        self.priority_menu.set("Medium")
        self.priority_menu.pack(side="left", padx=(0, 8))
        
        self.add_btn = ctk.CTkButton(self.input_frame, text="Add", width=65, command=self.add_task)
        self.add_btn.pack(side="right")
        
        self.sort_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.sort_frame.pack(pady=(5, 0), padx=20, fill="x")

        ctk.CTkLabel(self.sort_frame, text="Sort by:", font=("Segoe UI", 12)).pack(side="left", padx=(0, 6))
        self.sort_menu = ctk.CTkOptionMenu(
            self.sort_frame,
            values=["Time", "Priority", "Added Order"],
            width=120,
            command=lambda _: self.refresh_list()
        )
        self.sort_menu.set("Time")
        self.sort_menu.pack(side="left")
        
        self.task_list_frame = ctk.CTkScrollableFrame(self, width=600, height=400)
        self.task_list_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.all_tasks = []
        self.load_tasks()

    def change_date(self):
        self.selected_date = self.cal.get_date().strftime("%Y-%m-%d")
        self.refresh_list()
    
    def go_today(self):
        today = date.today()
        self.cal.set_date(today)
        self.selected_date = today.strftime("%Y-%m-%d")
        self.refresh_list

    def parse_time(self, time_str):
        if not time_str:
            return 9999
        for fmt in ("%I:%M %p", "%I:%M%p", "%H:%M", "%I %p", "%I%p"):
            try:
                dt = datetime.strptime(time_str.strip().upper(), fmt)
                return dt.hour * 60 + dt.minute
            except ValueError:
                continue
        return 9998

    def add_task(self):
        hr = self.hour_menu.get()
        if hr == "--":
            t_val = ""
        else:
            t_val = f"{hr}:{self.min_menu.get()} {self.ampm_menu.get()}"

        task_val = self.task_entry.get().strip()
        prio_val = self.priority_menu.get()
        
        if not task_val:
            return

        new_task = {
            "date": self.selected_date,
            "time": t_val,
            "task": task_val,
            "priority": prio_val,
            "done": False
        }
        self.all_tasks.append(new_task)

        self.hour_menu.set("--")
        self.min_menu.set("00")
        self.ampm_menu.set("AM")
        self.task_entry.delete(0, "end")
        self.priority_menu.set("Medium")

        self.save_tasks()
        self.refresh_list()

    def refresh_list(self):
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()
        day_tasks = [t for t in self.all_tasks if t.get("date") == self.selected_date]
        
        sort_choice = self.sort_menu.get()
        if sort_choice == "Time":
            day_tasks.sort(key=lambda x: self.parse_time(x["time"]))
        elif sort_choice == "Priority":
            day_tasks.sort(key=lambda x: PRIORITY_ORDER.get(x["priority"], 1))
        for item in day_tasks:
            self.render_row(item)
    
    def render_row(self, item):
        display_text = f"[{item['time']}] {item['task']}" if item["time"] else item["task"]
        row = ctk.CTkFrame(self.task_list_frame)
        row.pack(fill="x", pady=4, padx=5)
        
        var = ctk.BooleanVar(value=item["done"])
        
        def on_toggle(t=item, v=var):
            t["done"] = v.get()
            self.save_tasks()
        
        checkbox = ctk.CTkCheckBox(row, text=display_text, variable=var, font=("Segoe UI", 14), command=on_toggle)
        checkbox._variable = var
        checkbox.pack(side="left", padx=10, pady=8)
        
        del_btn = ctk.CTkButton(
            row, text="✕", width=30,
            fg_color="#d9534f",
            hover_color="#c9302c",
            command=lambda t=item: self.delete_task(t)
        )
        del_btn.pack(side="right", padx=(5, 10), pady=5)
        
        badge_color = PRIORITY_COLORS.get(item["priority"], "#f0ad4e")
        prio_badge = ctk.CTkLabel(
            row,
            text=item["priority"],
            fg_color=badge_color,
            text_color="white",
            corner_radius=6,
            width=65,
            font=("Segoe UI", 12, "bold")
        )
        prio_badge.pack(side="right", padx=5, pady=5)

    def delete_task(self, task_item):
        if task_item in self.all_tasks:
            self.all_tasks.remove(task_item)
        self.save_tasks()
        self.refresh_list()
    
    def save_tasks(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.all_tasks, f, indent=4)
    
    def load_tasks(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                for item in data:
                    item.setdefault("date", self.selected_date)
                    item.setdefault("priority", "Medium")
                    item.setdefault("done", False)
                self.all_tasks = data
        self.refresh_list()

    def on_close(self):
        self.quit()
        os._exit(0)


if __name__ == "__main__":
    app = PlannerApp()
    app.mainloop()