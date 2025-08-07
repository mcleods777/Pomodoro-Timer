from plyer import notification
import tkinter as tk
import tkinter.ttk as ttk
import time
import csv
from datetime import datetime, timedelta
import os

class PomodoroTimer:
    def __init__(self, master):
        self.master = master
        self.master.title('Pomodoro Timer')

        # Set the application icon
        photo = tk.PhotoImage(file='icon.png')
        self.master.iconphoto(False, photo)

        self.master.configure(bg='#f0f0f0')

        # Timer variables
        self.state = False
        self.work_time = 25*60
        self.default_work_time = 25*60
        self.short_break = 5*60
        self.long_break = 15*60
        self.cycles = 4
        self.cycle_count = 0
        self.task_start_time = None
        self.on_break = False

        # UI setup
        self._create_main_widgets()
        self._create_task_widgets()
        self._create_control_widgets()

        # Start timers
        self.update_timer()
        self.update_clock()

        # Create log file if it doesn't exist
        if not os.path.isfile('pomodoro_log.csv'):
            with open('pomodoro_log.csv', 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Task', 'Start Time', 'End Time', 'Status', 'Time Spent'])

    def _create_main_widgets(self):
        main_frame = tk.Frame(self.master, bg='#f0f0f0')
        main_frame.pack(pady=10, padx=10, fill='x')

        self.title_label = tk.Label(main_frame, text="Pomodoro Timer", font=("Helvetica", 24, "bold"), bg='#f0f0f0', fg='#333')
        self.title_label.pack(pady=(0, 10))

        self.current_time = tk.StringVar()
        self.timer_label = tk.Label(main_frame, textvariable=self.current_time, font=("Helvetica", 48), bg='#f0f0f0', fg='#333')
        self.timer_label.pack(pady=(0, 10))

        self.current_clock = tk.StringVar()
        self.clock_label = tk.Label(main_frame, textvariable=self.current_clock, font=("Helvetica", 14), bg='#f0f0f0', fg='#666')
        self.clock_label.pack()

    def _create_task_widgets(self):
        task_frame = tk.Frame(self.master, bg='#f0f0f0')
        task_frame.pack(pady=10, padx=10, fill='x')

        self.tasks = self.load_tasks()
        self.task_var = tk.StringVar()
        self.task_dropdown = ttk.Combobox(task_frame, textvariable=self.task_var, values=self.tasks, font=("Helvetica", 10))
        self.task_dropdown.pack(side=tk.LEFT, expand=True, fill='x', padx=(0, 5))

        task_management_frame = tk.Frame(task_frame, bg='#f0f0f0')
        task_management_frame.pack(side=tk.LEFT)

        self.new_task_entry = tk.Entry(task_management_frame, font=("Helvetica", 10))
        self.new_task_entry.pack(side=tk.LEFT, padx=(0, 5))

        self.add_task_button = tk.Button(task_management_frame, text='Add', command=self.add_task, font=("Helvetica", 10), bg='#c8e6c9', relief='flat')
        self.add_task_button.pack(side=tk.LEFT)

        self.delete_task_button = tk.Button(task_management_frame, text='Delete', command=self.delete_task, font=("Helvetica", 10), bg='#ffcdd2', relief='flat')
        self.delete_task_button.pack(side=tk.LEFT, padx=(5, 0))

    def _create_control_widgets(self):
        control_frame = tk.Frame(self.master, bg='#f0f0f0')
        control_frame.pack(pady=10, padx=10, fill='x')

        self.start_button = tk.Button(control_frame, text='Start', command=self.start_timer, font=("Helvetica", 14, "bold"), bg='#a5d6a7', fg='white', relief='flat', height=2, width=10)
        self.start_button.pack(side=tk.LEFT, expand=True, padx=5)

        self.reset_button = tk.Button(control_frame, text='Reset', command=self.reset_timer, font=("Helvetica", 14, "bold"), bg='#b3e5fc', fg='white', relief='flat', height=2, width=10)
        self.reset_button.pack(side=tk.LEFT, expand=True, padx=5)

        self.settings_button = tk.Button(control_frame, text='Settings', command=self.open_settings_window, font=("Helvetica", 14, "bold"), bg='#e0e0e0', fg='black', relief='flat', height=2, width=10)
        self.settings_button.pack(side=tk.LEFT, expand=True, padx=5)

    def load_tasks(self):
        if os.path.isfile('tasks.txt'):
            with open('tasks.txt', 'r') as file:
                tasks = file.read().splitlines()
            return tasks
        else:
            return []

    def save_all_tasks(self):
        with open('tasks.txt', 'w') as file:
            for task in self.tasks:
                file.write(task + '\n')

    def add_task(self):
        new_task = self.new_task_entry.get()
        if new_task and new_task not in self.tasks:
            self.tasks.append(new_task)
            self.task_dropdown['values'] = self.tasks
            self.task_var.set(new_task)
            self.new_task_entry.delete(0, tk.END)
            self.save_all_tasks()

    def delete_task(self):
        selected_task = self.task_var.get()
        if selected_task in self.tasks:
            self.tasks.remove(selected_task)
            self.task_dropdown['values'] = self.tasks
            if self.tasks:
                self.task_var.set(self.tasks[0])
            else:
                self.task_var.set('')
            self.save_all_tasks()

    def update_timer(self):
        self.minutes, self.seconds = divmod(self.work_time, 60)
        self.current_time.set(f"{self.minutes:02d}:{self.seconds:02d}")
        if self.state:
            self.work_time -= 1
            if self.work_time < 0:
                if self.on_break:
                    # Break is over, start next work session
                    self.work_time = self.default_work_time
                    self.on_break = False
                    notification.notify(
                        title='Pomodoro Timer',
                        message='Break is over! Time to get back to work.',
                        timeout=10
                    )
                else:
                    # Work session is over, start break
                    self.cycle_count += 1
                    self.log_task('completed')
                    self.on_break = True
                    if self.cycle_count == self.cycles:
                        self.work_time = self.long_break
                        notification.notify(
                            title='Pomodoro Timer',
                            message='Work session finished! Time for a long break.',
                            timeout=10
                        )
                        self.cycle_count = 0
                    else:
                        self.work_time = self.short_break
                        notification.notify(
                            title='Pomodoro Timer',
                            message='Work session finished! Time for a short break.',
                            timeout=10
                        )

        self.master.after(1000, self.update_timer)

    def update_clock(self):
        current_time = time.strftime('%H:%M:%S')
        self.current_clock.set(current_time)
        self.master.after(1000, self.update_clock)

    def start_timer(self):
        if not self.task_start_time:
            self.task_start_time = datetime.now()
        self.state = not self.state
        if self.state:
            self.start_button.config(text='Pause', bg='lightsalmon')
            self.log_task('started')
        else:
            self.start_button.config(text='Resume', bg='lightgreen')
            self.log_task('paused')

    def reset_timer(self):
        self.work_time = self.default_work_time
        self.cycle_count = 0
        self.on_break = False
        self.start_button.config(text='Start', bg='lightgreen')
        self.log_task('reset')
        self.task_start_time = None

    def log_task(self, status):
        current_time = datetime.now()

        if self.task_start_time:
            # Start time is always the start of the 25-minute work period
            start_time = self.task_start_time
        else:
            start_time = current_time

        end_time = current_time  # Default end_time to current_time
    
        time_spent = end_time - start_time
        try:
            with open('pomodoro_log.csv', 'a', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([self.task_var.get(), start_time, end_time, status, time_spent])
        except PermissionError:
            print("Unable to write to CSV file. Please make sure it is not open in another program.")
    
        if status == 'completed' or status == 'reset':
            self.task_start_time = None

    def open_settings_window(self):
        settings_window = tk.Toplevel(self.master)
        settings_window.title("Settings")

        tk.Label(settings_window, text="Work Time (minutes):").grid(row=0, column=0)
        work_time_entry = tk.Entry(settings_window)
        work_time_entry.grid(row=0, column=1)
        work_time_entry.insert(0, self.work_time // 60)

        tk.Label(settings_window, text="Short Break (minutes):").grid(row=1, column=0)
        short_break_entry = tk.Entry(settings_window)
        short_break_entry.grid(row=1, column=1)
        short_break_entry.insert(0, self.short_break // 60)

        tk.Label(settings_window, text="Long Break (minutes):").grid(row=2, column=0)
        long_break_entry = tk.Entry(settings_window)
        long_break_entry.grid(row=2, column=1)
        long_break_entry.insert(0, self.long_break // 60)

        def save_settings():
            self.default_work_time = int(work_time_entry.get()) * 60
            self.work_time = self.default_work_time
            self.short_break = int(short_break_entry.get()) * 60
            self.long_break = int(long_break_entry.get()) * 60
            # We need to reset the timer to apply the new settings
            self.reset_timer()
            settings_window.destroy()

        save_button = tk.Button(settings_window, text="Save", command=save_settings)
        save_button.grid(row=3, column=0, columnspan=2, pady=10)

root = tk.Tk()
my_timer = PomodoroTimer(root)
root.mainloop()
