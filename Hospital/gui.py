import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from data_loader import load_data
from scheduler import GreedyScheduler, LPScheduler
from visualization import Visualizer
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import getpass

class ORSchedulerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital OR Scheduler")
        self.root.geometry("1000x700")
        self.patients = []
        self.surgeons = []
        self.rooms = []
        self.scheduling_result = []  
        self.visualizer = None

        self.desktop_path = os.path.join("C:\\Users", getpass.getuser(), "Desktop")

        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Buttons
        ttk.Button(self.main_frame, text="Upload CSV Files", command=self.upload_files_manually).pack(pady=5)
        ttk.Button(self.main_frame, text="Load Files from Desktop", command=self.upload_files_auto).pack(pady=5)
        ttk.Button(self.main_frame, text="Manual Input", command=self.open_manual_input).pack(pady=5)

        # Algorithm selection
        ttk.Label(self.main_frame, text="Select Algorithm:").pack()
        self.algo_var = tk.StringVar(value="Greedy")
        ttk.Radiobutton(self.main_frame, text="Greedy Scheduling", variable=self.algo_var, value="Greedy").pack()
        ttk.Radiobutton(self.main_frame, text="Linear Programming", variable=self.algo_var, value="LP").pack()
        ttk.Button(self.main_frame, text="Run Scheduling", command=self.run_scheduling).pack(pady=5)

        # Results buttons
        ttk.Button(self.main_frame, text="View Results", command=self.view_results).pack(pady=5)
        ttk.Button(self.main_frame, text="Show Gantt Chart", command=self.show_gantt).pack(pady=5)

        # Quick Stats
        self.stats_label = ttk.Label(self.main_frame, text="Quick Stats: No data loaded")
        self.stats_label.pack(pady=10)

        # تحميل الملفات تلقائيًا عند بدء البرنامج
        self.upload_files_auto()

    def upload_files_auto(self):
        # مسارات الملفات على سطح المكتب
        patients_file = os.path.join(self.desktop_path, "patients_final.csv")
        surgeons_file = os.path.join(self.desktop_path, "surgeons_final.csv")
        rooms_file = os.path.join(self.desktop_path, "rooms_final.csv")

        try:
            # التحقق من وجود الملفات
            for file_path, file_name in [(patients_file, "patients_final.csv"), 
                                       (surgeons_file, "surgeons_final.csv"), 
                                       (rooms_file, "rooms_final.csv")]:
                if not os.path.exists(file_path):
                    raise FileNotFoundError(f"{file_name} not found on Desktop at {file_path}")

            # تحميل البيانات
            self.patients, self.surgeons, self.rooms = load_data(patients_file, surgeons_file, rooms_file)
            self.stats_label.config(text=f"Quick Stats: Patients: {len(self.patients)}, Surgeons: {len(self.surgeons)}, Rooms: {len(self.rooms)}")
            messagebox.showinfo("Success", "All CSV files loaded successfully from Desktop!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load files from Desktop: {str(e)}\nPlease use 'Upload CSV Files' to select files manually.")
            self.upload_files_manually()

    def upload_files_manually(self):
        file_types = [("CSV files", "*.csv")]
        # اختيار الثلاث ملفات مع بعض
        selected_files = filedialog.askopenfilenames(title="Select all CSV files (patients_final.csv, surgeons_final.csv, rooms_final.csv)", filetypes=file_types)
        
        if len(selected_files) != 3:
            messagebox.showwarning("Warning", "You must select exactly 3 CSV files (patients_final.csv, surgeons_final.csv, rooms_final.csv). Please try again.")
            return

        # التحقق من أسماء الملفات
        patients_file = surgeons_file = rooms_file = None
        for file_path in selected_files:
            file_name = os.path.basename(file_path).lower()
            if file_name == "patients_final.csv":
                patients_file = file_path
            elif file_name == "surgeons_final.csv":
                surgeons_file = file_path
            elif file_name == "rooms_final.csv":
                rooms_file = file_path

        if not (patients_file and surgeons_file and rooms_file):
            messagebox.showerror("Error", "You must select 'patients_final.csv', 'surgeons_final.csv', and 'rooms_final.csv'. Please try again.")
            return

        try:
            self.patients, self.surgeons, self.rooms = load_data(patients_file, surgeons_file, rooms_file)
            self.stats_label.config(text=f"Quick Stats: Patients: {len(self.patients)}, Surgeons: {len(self.surgeons)}, Rooms: {len(self.rooms)}")
            messagebox.showinfo("Success", "All CSV files loaded successfully!")
        except ValueError as e:
            messagebox.showerror("Error", f"Failed to load files: {str(e)}\nPlease check the file format and try again.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}\nPlease try again or check the files.")

    def open_manual_input(self):
        input_window = tk.Toplevel(self.root)
        input_window.title("Manual Input")
        input_window.geometry("400x400")

        ttk.Label(input_window, text="Patient ID:").pack()
        patient_id = ttk.Entry(input_window)
        patient_id.pack()
        ttk.Label(input_window, text="Duration (minutes):").pack()
        duration = ttk.Entry(input_window)
        duration.pack()
        ttk.Label(input_window, text="Priority:").pack()
        priority_var = tk.StringVar(value="High")
        ttk.Combobox(input_window, textvariable=priority_var, values=["High", "Medium", "Low"]).pack()
        ttk.Label(input_window, text="Ready Time (HH:MM or minutes):").pack()
        ready_time = ttk.Entry(input_window)
        ready_time.pack()
        ttk.Label(input_window, text="Deadline (optional, minutes):").pack()
        deadline = ttk.Entry(input_window)
        deadline.pack()

        def save_patient():
            try:
                from models import Patient
                priority_map = {"High": 1, "Medium": 2, "Low": 3}
                ready_time_val = self.parse_time(ready_time.get())
                deadline_val = float(deadline.get()) if deadline.get() else float('inf')
                self.patients.append(Patient(
                    id=patient_id.get(),
                    duration=int(duration.get()),
                    priority=priority_map[priority_var.get()],
                    ready_time=ready_time_val,
                    deadline=deadline_val
                ))
                self.stats_label.config(text=f"Quick Stats: Patients: {len(self.patients)}, Surgeons: {len(self.surgeons)}, Rooms: {len(self.rooms)}")
                messagebox.showinfo("Success", "Patient added!")
                input_window.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Invalid input: {e}")

        ttk.Button(input_window, text="Save Patient", command=save_patient).pack(pady=10)

    def parse_time(self, time_str):
        try:
            if ':' in str(time_str):
                h, m = map(int, time_str.split(':'))
                return h * 60 + m
            return int(time_str)
        except:
            raise ValueError("Invalid time format. Use HH:MM or a number of minutes")

    def run_scheduling(self):
        if not self.patients or not self.surgeons or not self.rooms:
            messagebox.showerror("Error", "Please load data first!")
            return

        algo = self.algo_var.get()
        try:
            scheduler = GreedyScheduler(self.patients, self.surgeons, self.rooms) if algo == "Greedy" else LPScheduler(self.patients, self.surgeons, self.rooms)
            self.scheduling_result = scheduler.schedule()  # تغيير من self.schedule إلى self.scheduling_result
            if not self.scheduling_result:
                messagebox.showwarning("Warning", "Scheduling completed but no schedule was generated. Check data or constraints.")
                return
            self.visualizer = Visualizer(self.scheduling_result)
            messagebox.showinfo("Success", f"{algo} scheduling completed!")
        except Exception as e:
            messagebox.showerror("Error", f"Scheduling failed: {str(e)}")

    def view_results(self):
        if not self.scheduling_result:
            messagebox.showerror("Error", "Run scheduling first!")
            return

        results_window = tk.Toplevel(self.root)
        results_window.title("Scheduling Results")
        results_window.geometry("800x600")

        tree = ttk.Treeview(results_window, columns=("Patient", "Surgeon", "Room", "Start", "End"), show="headings")
        tree.heading("Patient", text="Patient ID")
        tree.heading("Surgeon", text="Surgeon ID")
        tree.heading("Room", text="Room ID")
        tree.heading("Start", text="Start Time")
        tree.heading("End", text="End Time")
        for patient, surgeon, room, start, end in self.scheduling_result:  # تغيير من self.schedule إلى self.scheduling_result
            tree.insert("", "end", values=(patient.id, surgeon.id, room.id, 
                                         f"{start//60:02d}:{start%60:02d}", f"{end//60:02d}:{end%60:02d}"))
        tree.pack(fill="both", expand=True)

        metrics = self.visualizer.calculate_metrics()
        ttk.Label(results_window, text=f"Total Waiting Time: {metrics['Total Waiting']} min").pack()
        ttk.Label(results_window, text=f"Average Waiting Time: {metrics['Avg Waiting']} min/patient").pack()
        ttk.Button(results_window, text="Export to CSV", command=lambda: self.visualizer.schedule_df.to_csv("schedule.csv")).pack(pady=5)

    def show_gantt(self):
        if not self.scheduling_result:
            messagebox.showerror("Error", "Run scheduling first!")
            return
        fig = self.visualizer.draw_gantt()
        canvas = FigureCanvasTkAgg(fig, master=self.root)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)