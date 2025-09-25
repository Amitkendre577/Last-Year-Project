import openpyxl
import tkinter as tk
from tkinter import scrolledtext
from collections import defaultdict
from datetime import datetime, timedelta

# Load attendance from Excel
def load_attendance(file_name: str) -> dict:
    try:
        workbook = openpyxl.load_workbook(file_name)
        sheet = workbook.active

        attendance_dict = defaultdict(set)
        for row in sheet.iter_rows(min_row=2, values_only=True):
            name = row[0]
            date = row[1]
            if name and date:
                attendance_dict[name].add(date)
        return attendance_dict
    except FileNotFoundError:
        return defaultdict(set)

# Format date
def format_date_with_day(date_str):
    try:
        date_obj = datetime.fromisoformat(str(date_str))
        return date_obj.strftime("%A, %B %d, %Y")
    except ValueError:
        return str(date_str)

# Get all unique dates
def get_all_dates(campus_data, class_data):
    all_dates = set()
    for dates in campus_data.values():
        all_dates.update(dates)
    for dates in class_data.values():
        all_dates.update(dates)
    return sorted(all_dates)

# Show result for selected date
def show_datewise_result(selected_date):
    result_textbox.delete(1.0, tk.END)
    result = f"📅 Attendance Report for {format_date_with_day(selected_date)}\n\n"

    class_attended = [s for s, d in class_attendance.items() if selected_date in d]
    campus_present = [s for s, d in campus_attendance.items() if selected_date in d]

    if class_attended:
        result += "✅ Attended Class:\n"
        for student in class_attended:
            result += f"- {student}\n"
    else:
        result += "❌ No one attended class.\n"

    result += "\n"

    not_in_class = set(campus_present) - set(class_attended)
    if not_in_class:
        result += "⚠️ On Campus but didn't attend class:\n"
        for student in not_in_class:
            result += f"- {student}\n"
    else:
        result += "🎉 Everyone who was on campus attended class.\n"

    result_textbox.insert(tk.END, result)

# Show yesterday’s attendance
def show_yesterday():
    yesterday = datetime.now().date() - timedelta(days=1)
    matched_date = None

    for date in get_all_dates(campus_attendance, class_attendance):
        if isinstance(date, datetime):
            if date.date() == yesterday:
                matched_date = date
                break
        elif isinstance(date, str):
            try:
                parsed = datetime.fromisoformat(str(date))
                if parsed.date() == yesterday:
                    matched_date = parsed
                    break
            except ValueError:
                continue

    result_textbox.delete(1.0, tk.END)
    if matched_date:
        show_datewise_result(matched_date)
    else:
        result_textbox.insert(tk.END, f"No attendance records found for {yesterday.strftime('%A, %B %d, %Y')}.")

# Show today's attendance
def show_today():
    today = datetime.now().date()
    matched_date = None

    for date in get_all_dates(campus_attendance, class_attendance):
        if isinstance(date, datetime):
            if date.date() == today:
                matched_date = date
                break
        elif isinstance(date, str):
            try:
                parsed = datetime.fromisoformat(str(date))
                if parsed.date() == today:
                    matched_date = parsed
                    break
            except ValueError:
                continue

    result_textbox.delete(1.0, tk.END)
    if matched_date:
        show_datewise_result(matched_date)
    else:
        result_textbox.insert(tk.END, f"No attendance records found for {today.strftime('%A, %B %d, %Y')}.")

# Compare and create date buttons
def prepare_buttons():
    global campus_attendance, class_attendance
    campus_attendance = load_attendance("attendancecampus1.xlsx")
    class_attendance = load_attendance("attendance1.xlsx")

    all_dates = get_all_dates(campus_attendance, class_attendance)

    for widget in date_frame.winfo_children():
        widget.destroy()

    for date in all_dates:
        formatted = format_date_with_day(date)
        btn = tk.Button(date_frame, text=formatted, command=lambda d=date: show_datewise_result(d), width=30)
        btn.pack(pady=2)

# GUI setup
root = tk.Tk()
root.title("Date-wise Attendance Viewer")
root.geometry("750x650")

label = tk.Label(root, text="📚 Compare Campus and Class Attendance", font=("Helvetica", 14))
label.pack(pady=10)

compare_button = tk.Button(root, text="📅 Load & Show Dates", command=prepare_buttons)
compare_button.pack(pady=5)

yesterday_button = tk.Button(root, text="🕒 Show Yesterday", command=show_yesterday)
yesterday_button.pack(pady=5)

today_button = tk.Button(root, text="🟢 Show Today", command=show_today)
today_button.pack(pady=5)

date_frame = tk.Frame(root)
date_frame.pack(pady=10)

result_textbox = scrolledtext.ScrolledText(root, width=85, height=20, wrap=tk.WORD)
result_textbox.pack(pady=10)

root.mainloop()
