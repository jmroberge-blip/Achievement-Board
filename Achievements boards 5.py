#!/usr/bin/env python3
import tkinter as tk
from tkinter import messagebox
import json
from pathlib import Path
from datetime import datetime

DATA_FILE = Path("progress.json")

class ProgressBoard:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Level Progress Triangle")
        self.root.geometry("850x780")
        self.root.configure(bg="#0f0f0f")
        
        self.data = self.load_progress()
        self.create_widgets()
        self.refresh_board()

    def load_progress(self):
        if DATA_FILE.exists():
            try:
                return json.loads(DATA_FILE.read_text())
            except:
                pass
        return {
            "levels": {str(i): {"total": 10 - i + 1, "completed": 0} for i in range(1, 11)},
            "completed_projects": []
        }

    def save_progress(self):
        DATA_FILE.write_text(json.dumps(self.data, indent=2))

    def create_widgets(self):
        title = tk.Label(self.root, text="🚀 LEVEL PROGRESS TRIANGLE", 
                        font=("Arial", 24, "bold"), fg="#00ff41", bg="#0f0f0f")
        title.pack(pady=15)

        self.canvas = tk.Canvas(self.root, width=680, height=680, bg="#0f0f0f", highlightthickness=0)
        self.canvas.pack(pady=10)

        input_frame = tk.Frame(self.root, bg="#1e1e1e")
        input_frame.pack(fill="x", padx=50, pady=10)
        
        tk.Label(input_frame, text="Project Name:", font=("Arial", 12), fg="white", bg="#1e1e1e").pack(side="left")
        self.project_entry = tk.Entry(input_frame, width=45, font=("Arial", 11))
        self.project_entry.pack(side="left", padx=10, pady=8)
        
        tk.Button(input_frame, text="Mark Complete", command=self.mark_complete,
                 bg="#00aa00", fg="white", font=("Arial", 11, "bold"), width=18).pack(side="left", padx=5)

        self.status_label = tk.Label(self.root, text="", font=("Arial", 13), fg="#00ffaa", bg="#0f0f0f")
        self.status_label.pack(pady=8)

        tk.Label(self.root, text="Completed Projects:", 
                font=("Arial", 14, "bold"), fg="white", bg="#0f0f0f").pack(anchor="w", padx=50, pady=(10,5))
        
        list_frame = tk.Frame(self.root, bg="#1e1e1e")
        list_frame.pack(fill="both", expand=True, padx=50, pady=5)
        
        self.scroll = tk.Scrollbar(list_frame)
        self.scroll.pack(side="right", fill="y")
        
        self.listbox = tk.Listbox(list_frame, font=("Consolas", 10), bg="#1e1e1e", fg="#cccccc",
                                 selectbackground="#00aa00", yscrollcommand=self.scroll.set)
        self.listbox.pack(fill="both", expand=True)
        self.scroll.config(command=self.listbox.yview)

    def draw_triangle(self):
        self.canvas.delete("all")
        size = 48
        spacing = 6
        rows = 10
        total_completed = sum(level["completed"] for level in self.data["levels"].values())
        total_squares = 55
        square_index = 0

        for row in range(1, rows + 1):
            squares_in_row = row
            start_x = 340 - (squares_in_row * (size + spacing)) // 2
            y = 60 + (row - 1) * (size + spacing)

            for col in range(squares_in_row):
                x = start_x + col * (size + spacing)
                flipped_index = total_squares - square_index
                is_filled = flipped_index <= total_completed
                color = "#00ff41" if is_filled else "#333333"
                outline = "#00ff41" if is_filled else "#555555"

                self.canvas.create_rectangle(x, y, x + size, y + size,
                                             fill=color, outline=outline, width=3)
                self.canvas.create_text(x + size//2, y + size//2,
                                        text=str(flipped_index),
                                        fill="#111111" if is_filled else "#666666",
                                        font=("Arial", 9, "bold"))
                square_index += 1

    def refresh_board(self):
        self.draw_triangle()
        
        total_done = sum(l.get("completed", 0) for l in self.data["levels"].values())
        
        current_level = next((lvl for lvl, d in self.data["levels"].items() 
                            if d["completed"] < d["total"]), "Complete!")
        
        self.status_label.config(
            text=f"Progress: {total_done}/55  |  Level {current_level}"
        )
        
        self.listbox.delete(0, tk.END)
        for item in sorted(self.data["completed_projects"], reverse=True):
            self.listbox.insert(tk.END, f"✅ {item}")

    def mark_complete(self):
        project = self.project_entry.get().strip()
        if not project:
            messagebox.showwarning("Empty", "Please enter a project name")
            return
    
        level = 1
        entry = f"Level {level} - {project} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    
        # Check by project name only, not full entry with timestamp
        already_done = any(project.lower() in item.lower() for item in self.data["completed_projects"])
    
        if not already_done:
            self.data["completed_projects"].append(entry)
            # Fix: use string key to match JSON
            self.data["levels"][str(level)]["completed"] += 1
            self.save_progress()
            self.project_entry.delete(0, tk.END)
            self.refresh_board()
            messagebox.showinfo("Success", f"🎉 Marked complete!\n{project}")
        else:
            messagebox.showwarning("Duplicate", "Already marked.")

def main():
    root = tk.Tk()
    app = ProgressBoard(root)
    root.mainloop()

if __name__ == "__main__":
    main()