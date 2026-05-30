# Personal Study & Habit Tracker Dashboard

A beginner-friendly Python portfolio project built with Streamlit, pandas, numpy, matplotlib, and CSV file storage.

This app helps you track daily study habits and personal productivity. You can record tasks, study hours, mood, energy, and completion status. The dashboard shows summary metrics, charts, productivity labels, simple recommendations, and a small todo list.

## Features

- Add study records from a Streamlit form
- Save study records locally in `habit_log.csv`
- Automatically create CSV files if they do not exist
- View all habit records in a dashboard table
- Calculate total study hours, total tasks, completed tasks, completion rate, average mood, and average energy
- Show charts using matplotlib
- Generate simple recommendations based on energy, mood, and completion rate
- Label each record as a productive day, normal day, or low-energy day
- Add todo items with category and priority
- Mark todo items as Pending or Done
- Save todo items locally in `todo_list.csv`

## Project Structure

```text
personal-study-habit-tracker/
├── app.py
├── habit_log.csv
├── todo_list.csv
├── requirements.txt
└── README.md
```

## How the App Works

### 1. CSV setup

The app uses `habit_log.csv` as local storage for completed study records. It also uses `todo_list.csv` for planned todo tasks. When the app starts, it checks whether these CSV files exist. If a file is missing, the app creates it with the correct column names.

### 2. Loading data

The `load_data()` function reads the habit CSV file with pandas. It converts date, duration, mood, and energy columns into useful data types for calculations and charts.

The `load_todos()` function reads the todo CSV file. It converts todo IDs to numbers and created dates to datetime values.

### 3. Adding study records

The sidebar contains a Streamlit form. The user enters:

- Date
- Task name
- Category
- Duration in hours
- Mood level
- Energy level
- Completion status

When the user clicks **Save Record**, the app creates a new row and appends it to `habit_log.csv`.

### 4. Productivity label

The app assigns a productivity label using simple rules:

- `Productive day`: duration is at least 3 hours and status is Done
- `Normal day`: duration is between 1 and 3 hours
- `Low-energy day`: energy is 2 or lower, or duration is less than 1 hour

### 5. Dashboard metrics

The dashboard calculates:

- Total study hours
- Total number of tasks
- Number of completed tasks
- Completion rate
- Average mood
- Average energy

### 6. Charts

The app creates four matplotlib charts:

- Daily study hours chart
- Study hours by category chart
- Completion status chart
- Mood and energy trend chart

### 7. Recommendation logic

The app gives a simple recommendation:

- If energy is 2 or lower, rest or choose a light task
- If mood and energy are both 4 or higher, try deep work
- If completion rate is below 50%, reduce the task load
- Otherwise, maintain the current routine

### 8. Todo list

The Todo List tab lets you:

- Add a planned task
- Choose a category
- Choose a priority
- Mark the task as Pending or Done
- View total, pending, and done todo counts

Todo items are stored in `todo_list.csv`.

## Run the App Locally

### Step 1: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
```

macOS or Linux:

```bash
python3 -m venv .venv
```

### Step 2: Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### Step 3: Install packages

```bash
pip install -r requirements.txt
```

### Step 4: Run the Streamlit app

```bash
python -m streamlit run app.py
```

Streamlit will show a local URL, usually:

```text
http://localhost:8501
```

Open that URL in your browser.

## Beginner Learning Notes

- `streamlit` builds the web interface.
- `pandas` reads, writes, groups, and summarizes CSV data.
- `numpy` calculates simple values like totals and averages.
- `matplotlib` creates charts.
- `Path` from Python's standard library helps work with file paths.
- Functions keep the code organized and easier to understand.

## What You Can Add Next

- Add filters by date or category
- Add a delete todo feature
- Add an edit habit record feature
- Export summary reports
- Add weekly goals
- Add more chart types
