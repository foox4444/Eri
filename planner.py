import customtkinter as ctk
import os
import json

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "tasks.json")

PRIORITY_COLORS = {
    "High": "#d9534f",
    "Medium": "#f0ad4e",
    "Low": "#5cb85c"
}

class PlannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Daily Schedule & To-Do Planner")
        self.geometry("560x600")
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.header = ctk.CTkLabel(self, text="My Schedule & Tasks", font=("Segoe UI", 24, "bold"))
        self.header.pack(pady=(20, 10))
        
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(pady=10, padx=20, fill="x")
        
        self.time_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Time (e.g. 12:00 AM)", width=130)
        self.time_entry.pack(side="left", padx=(0, 10))
        
        self.task_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Enter task or event")
        self.task_entry.pack(side="left", expand=True, fill="x", padx=(0,10))
        self.task_entry.bind("<Return>", lambda event: self.add_task())
        
        self.priority_menu = ctk.CTkOptionMenu(
            self.input_frame,
            values=["High", "Medium", "Low"],
            width=95
        )
        self.priority_menu.set("Medium")
        self.priority_menu.pack(side="left", padx=(0, 8))
        
        self.add_btn = ctk.CTkButton(self.input_frame, text="Add", width=70, command=self.add_task)
        self.add_btn.pack(side="right")
        
        self.task_list_frame = ctk.CTkScrollableFrame(self, width=440, height=400)
        self.task_list_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.tasks = []
        self.load_tasks()

    def add_task(self, time_text=None, task_text=None, priority_text=None, completed=False, save=True):
        t_val = time_text if time_text is not None else self.time_entry.get().strip()
        task_val = task_text if task_text is not None else self.task_entry.get().strip()
        prio_val = priority_text if priority_text is not None else self.priority_menu.get()
        
        if not task_val:
            return
        
        display_text = f"[{t_val}] {task_val}" if t_val else task_val
        row = ctk.CTkFrame(self.task_list_frame)
        row.pack(fill="x", pady=4, padx=5)
        
        var = ctk.BooleanVar(value=completed)
        
        checkbox = ctk.CTkCheckBox(row, text=display_text, variable=var, font=("Segoe UI", 14), command=self.save_tasks)
        checkbox._variable = var
        checkbox.pack(side="left", padx=10, pady=8)
        
        task_item = (t_val, task_val, prio_val, var)
        self.tasks.append(task_item)
        
        del_btn = ctk.CTkButton(
            row,
            text="✕",
            width=30,
            fg_color="#d9534f",
            hover_color="#c9302c",
            command=lambda r=row, item=task_item: self.delete_task(r, item)
        )
        del_btn.pack(side="right", padx=10, pady=5)
        
        badge_color = PRIORITY_COLORS.get(prio_val, "#f0ad4e")
        prio_badge = ctk.CTkLabel(
            row,
            text=prio_val,
            fg_color=badge_color,
            text_color="white",
            corner_radius=6,
            width=65,
            font=("Segoe UI", 12, "bold")
        )
        prio_badge.pack(side="right", padx=5, pady=5)
        
        if save:
            self.time_entry.delete(0, "end")
            self.task_entry.delete(0, "end")
            self.priority_menu.set("Medium")
            self.save_tasks()
    
    def delete_task(self, row_widget, task_item):
        row_widget.destroy()
        if task_item in self.tasks:
            self.tasks.remove(task_item)
        self.save_tasks()
    
    def save_tasks(self):
        data = [{"time": t, "task": task, "priority": prio, "done": var.get()} for t, task, prio, var in self.tasks]
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)
    
    def load_tasks(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                for item in data:
                    self.add_task(
                        item["time"],
                        item["task"],
                        item.get("priority", "Medium"),
                        item["done"],
                        save=False
                    )

    def on_close(self):
        self.quit()
        os._exit(0)


if __name__ == "__main__":
    app = PlannerApp()
    app.mainloop()