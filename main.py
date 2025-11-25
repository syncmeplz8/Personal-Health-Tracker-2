import customtkinter
from database import create_connection, insert_health_data, get_health_data, get_all_health_data
from tkinter import messagebox, filedialog
from datetime import date, timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import csv
from plyer import notification

customtkinter.set_appearance_mode("Dark")
customtkinter.set_default_color_theme("blue")

class HomeFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.grid_columnconfigure(0, weight=1)

        self.title = customtkinter.CTkLabel(self, text="Daily Health Log", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.title.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Form ---
        self.form_frame = customtkinter.CTkFrame(self)
        self.form_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.form_frame.grid_columnconfigure(1, weight=1)

        self.date_label = customtkinter.CTkLabel(self.form_frame, text="Date (YYYY-MM-DD):")
        self.date_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        self.date_entry = customtkinter.CTkEntry(self.form_frame)
        self.date_entry.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
        self.date_entry.insert(0, date.today().strftime("%Y-%m-%d"))

        self.weight_label = customtkinter.CTkLabel(self.form_frame, text="Weight (kg):")
        self.weight_label.grid(row=1, column=0, padx=20, pady=10, sticky="w")
        self.weight_entry = customtkinter.CTkEntry(self.form_frame)
        self.weight_entry.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        self.sleep_label = customtkinter.CTkLabel(self.form_frame, text="Hours of Sleep:")
        self.sleep_label.grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.sleep_entry = customtkinter.CTkEntry(self.form_frame)
        self.sleep_entry.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        self.mood_label = customtkinter.CTkLabel(self.form_frame, text="Mood:")
        self.mood_label.grid(row=3, column=0, padx=20, pady=10, sticky="w")
        self.mood_menu = customtkinter.CTkOptionMenu(self.form_frame, values=["Happy", "Neutral", "Sad", "Stressed", "Anxious"])
        self.mood_menu.grid(row=3, column=1, padx=20, pady=10, sticky="ew")

        self.stress_label = customtkinter.CTkLabel(self.form_frame, text="Stress Level (1-10):")
        self.stress_label.grid(row=4, column=0, padx=20, pady=10, sticky="w")
        self.stress_slider = customtkinter.CTkSlider(self.form_frame, from_=1, to=10, number_of_steps=9)
        self.stress_slider.grid(row=4, column=1, padx=20, pady=10, sticky="ew")

        self.exercise_label = customtkinter.CTkLabel(self.form_frame, text="Hours of Exercise:")
        self.exercise_label.grid(row=5, column=0, padx=20, pady=10, sticky="w")
        self.exercise_entry = customtkinter.CTkEntry(self.form_frame)
        self.exercise_entry.grid(row=5, column=1, padx=20, pady=10, sticky="ew")

        self.save_button = customtkinter.CTkButton(self, text="Save Data", command=self.save_data)
        self.save_button.grid(row=2, column=0, padx=20, pady=20)

    def save_data(self):
        date = self.date_entry.get()
        weight = self.weight_entry.get()
        sleep = self.sleep_entry.get()
        mood = self.mood_menu.get()
        stress = self.stress_slider.get()
        exercise = self.exercise_entry.get()

        if not date:
            messagebox.showerror("Error", "Date is required.")
            return

        try:
            weight = float(weight) if weight else 0.0
            sleep = float(sleep) if sleep else 0.0
            stress = int(stress) if stress else 0
            exercise = float(exercise) if exercise else 0.0
        except ValueError:
            messagebox.showerror("Error", "Weight, Sleep, and Exercise must be numbers.")
            return

        conn = create_connection()
        if conn:
            insert_health_data(conn, (date, weight, sleep, mood, stress, exercise))
            conn.close()
            messagebox.showinfo("Success", "Data saved successfully!")
            # Clear fields
            self.date_entry.delete(0, 'end')
            self.weight_entry.delete(0, 'end')
            self.sleep_entry.delete(0, 'end')
            self.exercise_entry.delete(0, 'end')
        else:
            messagebox.showerror("Error", "Could not connect to the database.")

class TrendsFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.title = customtkinter.CTkLabel(self, text="Health Trends", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.title.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Controls ---
        self.controls_frame = customtkinter.CTkFrame(self)
        self.controls_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.controls_frame.grid_columnconfigure(1, weight=1)

        self.metric_label = customtkinter.CTkLabel(self.controls_frame, text="Select Metric:")
        self.metric_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
        self.metric_menu = customtkinter.CTkOptionMenu(self.controls_frame, values=["Weight", "Sleep", "Stress", "Exercise", "Mood"], command=self.update_graph)
        self.metric_menu.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
        
        # --- Graph ---
        self.graph_frame = customtkinter.CTkFrame(self)
        self.graph_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        
        self.fig, self.ax = plt.subplots(facecolor='#2B2B2B')
        self.ax.tick_params(colors='white')
        self.fig.autofmt_xdate()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graph_frame)
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        self.update_graph(self.metric_menu.get())

    def update_graph(self, metric):
        conn = create_connection()
        if conn:
            end_date = date.today()
            start_date = end_date - timedelta(days=6)
            
            data = get_health_data(conn, start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"))
            conn.close()

            dates = [row[1] for row in data]
            
            self.ax.clear()
            
            if metric == "Mood":
                values = [row[4] for row in data]
                self.ax.scatter(dates, values, color='white')
                self.ax.set_yticks(range(len(self.master.home_frame.mood_menu.cget("values"))))
                self.ax.set_yticklabels(self.master.home_frame.mood_menu.cget("values"))
            else:
                metric_map = {
                    "Weight": 2,
                    "Sleep": 3,
                    "Stress": 5,
                    "Exercise": 6
                }
                values = [row[metric_map[metric]] for row in data]
                self.ax.plot(dates, values, marker='o', color='white')

            self.ax.set_title(f"{metric} over Last 7 Days", color='white')
            self.ax.set_xlabel("Date", color='white')
            self.ax.set_ylabel(metric, color='white')
            self.ax.set_facecolor('#2B2B2B')
            self.ax.spines['bottom'].set_color('white')
            self.ax.spines['top'].set_color('white') 
            self.ax.spines['right'].set_color('white')
            self.ax.spines['left'].set_color('white')

            self.canvas.draw()
        else:
            messagebox.showerror("Error", "Could not connect to the database.")

class HistoryFrame(customtkinter.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.title = customtkinter.CTkLabel(self, text="Data History", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.title.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.scrollable_frame = customtkinter.CTkScrollableFrame(self)
        self.scrollable_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.load_history()

    def load_history(self):
        conn = create_connection()
        if conn:
            data = get_all_health_data(conn)
            conn.close()

            # Clear old data
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()

            # Header
            headers = ["Date", "Weight", "Sleep", "Mood", "Stress", "Exercise"]
            for i, header in enumerate(headers):
                label = customtkinter.CTkLabel(self.scrollable_frame, text=header, font=customtkinter.CTkFont(weight="bold"))
                label.grid(row=0, column=i, padx=10, pady=5)

            # Data
            for row_num, row_data in enumerate(data, start=1):
                for col_num, cell_data in enumerate(row_data[1:]): # Skip ID
                    label = customtkinter.CTkLabel(self.scrollable_frame, text=str(cell_data))
                    label.grid(row=row_num, column=col_num, padx=10, pady=5)
        else:
            messagebox.showerror("Error", "Could not connect to the database.")

class SettingsFrame(customtkinter.CTkFrame):
    def __init__(self, master, trends_frame):
        super().__init__(master)
        self.trends_frame = trends_frame
        self.reminders_enabled = customtkinter.BooleanVar()

        self.grid_columnconfigure(0, weight=1)

        self.title = customtkinter.CTkLabel(self, text="Settings", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.title.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Data Export ---
        self.export_frame = customtkinter.CTkFrame(self)
        self.export_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.export_frame.grid_columnconfigure(0, weight=1)
        
        self.export_label = customtkinter.CTkLabel(self.export_frame, text="Export Data")
        self.export_label.grid(row=0, column=0, padx=20, pady=10)

        self.export_csv_button = customtkinter.CTkButton(self.export_frame, text="Export to CSV", command=self.export_to_csv)
        self.export_csv_button.grid(row=1, column=0, padx=20, pady=10)

        self.save_graph_button = customtkinter.CTkButton(self.export_frame, text="Save Graph as Image", command=self.save_graph)
        self.save_graph_button.grid(row=2, column=0, padx=20, pady=10)

        # --- Reminders ---
        self.reminders_frame = customtkinter.CTkFrame(self)
        self.reminders_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        self.reminders_frame.grid_columnconfigure(0, weight=1)

        self.reminders_label = customtkinter.CTkLabel(self.reminders_frame, text="Daily Reminders")
        self.reminders_label.grid(row=0, column=0, padx=20, pady=10)

        self.reminders_checkbox = customtkinter.CTkCheckBox(self.reminders_frame, text="Enable Daily Reminders", variable=self.reminders_enabled, command=self.toggle_reminders)
        self.reminders_checkbox.grid(row=1, column=0, padx=20, pady=10)


    def export_to_csv(self):
        conn = create_connection()
        if conn:
            data = get_all_health_data(conn)
            conn.close()

            filepath = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
            if not filepath:
                return

            with open(filepath, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                # Write header
                writer.writerow(["ID", "Date", "Weight", "Sleep", "Mood", "Stress", "Exercise"])
                # Write data
                writer.writerows(data)
            
            messagebox.showinfo("Success", f"Data exported to {filepath}")
        else:
            messagebox.showerror("Error", "Could not connect to the database.")

    def save_graph(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("All files", "*.*")])
        if not filepath:
            return
        
        self.trends_frame.fig.savefig(filepath)
        messagebox.showinfo("Success", f"Graph saved to {filepath}")

    def toggle_reminders(self):
        if self.reminders_enabled.get():
            self.master.after(24 * 60 * 60 * 1000, self.send_reminder)
            messagebox.showinfo("Reminders", "Daily reminders enabled.")
        else:
            messagebox.showinfo("Reminders", "Daily reminders disabled.")
            
    def send_reminder(self):
        if self.reminders_enabled.get():
            notification.notify(
                title='Health Tracker',
                message='Don\'t forget to log your health data today!',
                timeout=10
            )
            self.master.after(24 * 60 * 60 * 1000, self.send_reminder)

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("Health Tracker")
        self.geometry("1100x580")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

        # Navigation Frame
        self.navigation_frame = customtkinter.CTkFrame(self, corner_radius=0)
        self.navigation_frame.grid(row=0, column=0, sticky="nsew")
        self.navigation_frame.grid_rowconfigure(4, weight=1)

        self.home_button = customtkinter.CTkButton(self.navigation_frame, text="Home", command=self.home_button_event)
        self.home_button.grid(row=0, column=0, padx=20, pady=20)

        self.trends_button = customtkinter.CTkButton(self.navigation_frame, text="Trends", command=self.trends_button_event)
        self.trends_button.grid(row=1, column=0, padx=20, pady=20)
        
        self.history_button = customtkinter.CTkButton(self.navigation_frame, text="History", command=self.history_button_event)
        self.history_button.grid(row=2, column=0, padx=20, pady=20)

        self.settings_button = customtkinter.CTkButton(self.navigation_frame, text="Settings", command=self.settings_button_event)
        self.settings_button.grid(row=3, column=0, padx=20, pady=20)

        # Frames
        self.home_frame = HomeFrame(self)
        self.trends_frame = TrendsFrame(self)
        self.history_frame = HistoryFrame(self)
        self.settings_frame = SettingsFrame(self, self.trends_frame)
        
        self.select_frame_by_name("home")

    def select_frame_by_name(self, name):
        self.home_button.configure(fg_color=("gray75", "gray25") if name == "home" else "transparent")
        self.trends_button.configure(fg_color=("gray75", "gray25") if name == "trends" else "transparent")
        self.history_button.configure(fg_color=("gray75", "gray25") if name == "history" else "transparent")
        self.settings_button.configure(fg_color=("gray75", "gray25") if name == "settings" else "transparent")

        if name == "home":
            self.home_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        else:
            self.home_frame.grid_forget()
        
        if name == "trends":
            self.trends_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        else:
            self.trends_frame.grid_forget()

        if name == "history":
            self.history_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        else:
            self.history_frame.grid_forget()
            
        if name == "settings":
            self.settings_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        else:
            self.settings_frame.grid_forget()

    def home_button_event(self):
        self.select_frame_by_name("home")

    def trends_button_event(self):
        self.trends_frame.update_graph(self.trends_frame.metric_menu.get())
        self.select_frame_by_name("trends")
        
    def history_button_event(self):
        self.history_frame.load_history() # Reload data when switching to the view
        self.select_frame_by_name("history")

    def settings_button_event(self):
        self.select_frame_by_name("settings")
        
    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()
