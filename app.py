from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st


DATA_FILE = Path("habit_log.csv")
TODO_FILE = Path("todo_list.csv")

COLUMNS = [
    "date",
    "task_name",
    "category",
    "duration_hours",
    "mood",
    "energy",
    "status",
    "productivity_label",
]

TODO_COLUMNS = [
    "id",
    "created_date",
    "task_name",
    "category",
    "priority",
    "status",
]


def create_csv_if_missing():
    """Create the CSV file with column names if it does not exist yet."""
    if not DATA_FILE.exists():
        empty_data = pd.DataFrame(columns=COLUMNS)
        empty_data.to_csv(DATA_FILE, index=False)


def create_todo_csv_if_missing():
    """Create the todo CSV file with column names if it does not exist yet."""
    if not TODO_FILE.exists():
        empty_todos = pd.DataFrame(columns=TODO_COLUMNS)
        empty_todos.to_csv(TODO_FILE, index=False)


def load_data():
    """Load habit records from the CSV file."""
    create_csv_if_missing()
    data = pd.read_csv(DATA_FILE)

    if data.empty:
        return data

    # Convert columns to the correct data types for calculations and charts.
    # format="mixed" allows both "2026-05-30" and "2026-05-30 00:00:00".
    data["date"] = pd.to_datetime(data["date"], format="mixed", errors="coerce")
    data["duration_hours"] = pd.to_numeric(data["duration_hours"], errors="coerce").fillna(0)
    data["mood"] = pd.to_numeric(data["mood"], errors="coerce").fillna(0)
    data["energy"] = pd.to_numeric(data["energy"], errors="coerce").fillna(0)
    return data


def load_todos():
    """Load todo items from the CSV file."""
    create_todo_csv_if_missing()
    todos = pd.read_csv(TODO_FILE)

    if todos.empty:
        return todos

    todos["id"] = pd.to_numeric(todos["id"], errors="coerce").fillna(0).astype(int)
    todos["created_date"] = pd.to_datetime(todos["created_date"], format="mixed", errors="coerce")
    return todos


def save_record(record):
    """Add one new record to the CSV file."""
    data = load_data()
    new_row = pd.DataFrame([record])
    updated_data = pd.concat([data, new_row], ignore_index=True)
    updated_data["date"] = pd.to_datetime(updated_data["date"], format="mixed").dt.strftime("%Y-%m-%d")
    updated_data.to_csv(DATA_FILE, index=False)


def save_todos(todos):
    """Save the complete todo list back to the CSV file."""
    todos_to_save = todos.copy()

    if not todos_to_save.empty:
        todos_to_save["created_date"] = pd.to_datetime(
            todos_to_save["created_date"],
            format="mixed",
        ).dt.strftime("%Y-%m-%d")

    todos_to_save.to_csv(TODO_FILE, index=False)


def add_todo(task_name, category, priority):
    """Add one new todo item."""
    todos = load_todos()
    next_id = 1 if todos.empty else int(todos["id"].max()) + 1

    new_todo = pd.DataFrame(
        [
            {
                "id": next_id,
                "created_date": pd.Timestamp.today().strftime("%Y-%m-%d"),
                "task_name": task_name,
                "category": category,
                "priority": priority,
                "status": "Pending",
            }
        ]
    )

    updated_todos = pd.concat([todos, new_todo], ignore_index=True)
    save_todos(updated_todos)


def update_todo_status(todo_id, new_status):
    """Update the status of one todo item."""
    todos = load_todos()
    todos.loc[todos["id"] == todo_id, "status"] = new_status
    save_todos(todos)


def get_productivity_label(duration_hours, energy, status):
    """Classify the day using simple beginner-friendly rules."""
    if energy <= 2 or duration_hours < 1:
        return "Low-energy day"
    if duration_hours >= 3 and status == "Done":
        return "Productive day"
    if 1 <= duration_hours < 3:
        return "Normal day"
    return "Normal day"


def calculate_summary(data):
    """Calculate dashboard metrics from the habit log."""
    if data.empty:
        return {
            "total_hours": 0,
            "total_tasks": 0,
            "completed_tasks": 0,
            "completion_rate": 0,
            "average_mood": 0,
            "average_energy": 0,
        }

    total_hours = np.sum(data["duration_hours"])
    total_tasks = len(data)
    completed_tasks = len(data[data["status"] == "Done"])
    completion_rate = (completed_tasks / total_tasks) * 100 if total_tasks > 0 else 0
    average_mood = np.mean(data["mood"])
    average_energy = np.mean(data["energy"])

    return {
        "total_hours": total_hours,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "completion_rate": completion_rate,
        "average_mood": average_mood,
        "average_energy": average_energy,
    }


def get_recommendation(energy, mood, completion_rate):
    """Return a simple suggestion based on mood, energy, and completion rate."""
    if energy <= 2:
        return "Your energy is low. Try resting or choosing a light task."
    if mood >= 4 and energy >= 4:
        return "Your mood and energy are high. This is a good time for a deep work session."
    if completion_rate < 50:
        return "Your completion rate is below 50%. Try reducing your task load."
    return "You are doing well. Maintain your current routine."


def show_summary_metrics(summary):
    """Display the main dashboard numbers."""
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Study Hours", f"{summary['total_hours']:.1f}")
    col2.metric("Total Tasks", summary["total_tasks"])
    col3.metric("Completed Tasks", summary["completed_tasks"])

    col4, col5, col6 = st.columns(3)
    col4.metric("Completion Rate", f"{summary['completion_rate']:.1f}%")
    col5.metric("Average Mood", f"{summary['average_mood']:.1f}/5")
    col6.metric("Average Energy", f"{summary['average_energy']:.1f}/5")


def plot_daily_study_hours(data):
    """Create a line chart for total study hours per day."""
    daily_hours = data.groupby("date")["duration_hours"].sum()

    fig, ax = plt.subplots()
    ax.plot(daily_hours.index, daily_hours.values, marker="o")
    ax.set_title("Daily Study Hours")
    ax.set_xlabel("Date")
    ax.set_ylabel("Hours")
    ax.tick_params(axis="x", rotation=45)
    st.pyplot(fig)


def plot_hours_by_category(data):
    """Create a bar chart for study hours by category."""
    category_hours = data.groupby("category")["duration_hours"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots()
    ax.bar(category_hours.index, category_hours.values)
    ax.set_title("Study Hours by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Hours")
    ax.tick_params(axis="x", rotation=30)
    st.pyplot(fig)


def plot_completion_status(data):
    """Create a pie chart for task completion status."""
    status_counts = data["status"].value_counts()

    fig, ax = plt.subplots()
    ax.pie(status_counts.values, labels=status_counts.index, autopct="%1.1f%%")
    ax.set_title("Completion Status")
    st.pyplot(fig)


def plot_mood_energy_trend(data):
    """Create a line chart showing mood and energy over time."""
    trend_data = data.groupby("date")[["mood", "energy"]].mean()

    fig, ax = plt.subplots()
    ax.plot(trend_data.index, trend_data["mood"], marker="o", label="Mood")
    ax.plot(trend_data.index, trend_data["energy"], marker="o", label="Energy")
    ax.set_title("Mood and Energy Trend")
    ax.set_xlabel("Date")
    ax.set_ylabel("Level")
    ax.set_ylim(1, 5)
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    st.pyplot(fig)


def show_todo_list():
    """Display the todo list feature."""
    st.header("Todo List")

    todos = load_todos()

    with st.form("todo_form"):
        todo_task = st.text_input("Todo task")
        todo_category = st.selectbox(
            "Todo category",
            ["Python", "Pandas", "Visualization", "Streamlit", "Reading", "Exercise", "Other"],
        )
        todo_priority = st.selectbox("Priority", ["High", "Medium", "Low"])
        todo_submitted = st.form_submit_button("Add Todo")

    if todo_submitted:
        if todo_task.strip() == "":
            st.error("Please enter a todo task.")
        else:
            add_todo(todo_task.strip(), todo_category, todo_priority)
            st.success("Todo added successfully.")
            st.rerun()

    if todos.empty:
        st.info("No todo items yet. Add your first todo above.")
        return

    pending_todos = todos[todos["status"] == "Pending"]
    done_todos = todos[todos["status"] == "Done"]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Todos", len(todos))
    col2.metric("Pending", len(pending_todos))
    col3.metric("Done", len(done_todos))

    st.subheader("Update Todo Status")
    todo_options = {
        f"{row['id']} - {row['task_name']} ({row['status']})": row["id"]
        for _, row in todos.iterrows()
    }
    selected_todo = st.selectbox("Choose a todo", list(todo_options.keys()))
    new_status = st.selectbox("New status", ["Pending", "Done"])

    if st.button("Update Status"):
        update_todo_status(todo_options[selected_todo], new_status)
        st.success("Todo status updated.")
        st.rerun()

    display_todos = todos.copy()
    display_todos["created_date"] = display_todos["created_date"].dt.date
    st.subheader("All Todos")
    st.dataframe(display_todos, use_container_width=True)


def main():
    st.set_page_config(page_title="Personal Study & Habit Tracker", layout="wide")
    st.title("Personal Study & Habit Tracker Dashboard")
    st.write("Track your study habits, mood, energy, and daily productivity.")

    data = load_data()

    st.sidebar.header("Add New Study Record")

    with st.sidebar.form("habit_form"):
        date = st.date_input("Date")
        task_name = st.text_input("Task name")
        category = st.selectbox(
            "Category",
            ["Python", "Pandas", "Visualization", "Streamlit", "Reading", "Exercise", "Other"],
        )
        duration_hours = st.number_input("Duration in hours", min_value=0.0, max_value=24.0, step=0.5)
        mood = st.slider("Mood level", min_value=1, max_value=5, value=3)
        energy = st.slider("Energy level", min_value=1, max_value=5, value=3)
        status = st.selectbox("Completion status", ["Done", "Not Done"])
        submitted = st.form_submit_button("Save Record")

    if submitted:
        if task_name.strip() == "":
            st.sidebar.error("Please enter a task name.")
        else:
            productivity_label = get_productivity_label(duration_hours, energy, status)
            record = {
                "date": date.strftime("%Y-%m-%d"),
                "task_name": task_name.strip(),
                "category": category,
                "duration_hours": duration_hours,
                "mood": mood,
                "energy": energy,
                "status": status,
                "productivity_label": productivity_label,
            }
            save_record(record)
            st.sidebar.success("Record saved successfully.")
            st.rerun()

    summary = calculate_summary(data)

    dashboard_tab, todo_tab = st.tabs(["Dashboard", "Todo List"])

    with dashboard_tab:
        st.header("Dashboard Summary")
        show_summary_metrics(summary)

        latest_energy = data["energy"].iloc[-1] if not data.empty else 3
        latest_mood = data["mood"].iloc[-1] if not data.empty else 3
        recommendation = get_recommendation(latest_energy, latest_mood, summary["completion_rate"])
        st.info(recommendation)

        st.header("Habit Log")
        if data.empty:
            st.warning("No records yet. Add your first study record from the sidebar.")
        else:
            display_data = data.copy()
            display_data["date"] = display_data["date"].dt.date
            st.dataframe(display_data, use_container_width=True)

            st.header("Charts")
            chart_col1, chart_col2 = st.columns(2)
            with chart_col1:
                plot_daily_study_hours(data)
                plot_completion_status(data)
            with chart_col2:
                plot_hours_by_category(data)
                plot_mood_energy_trend(data)

    with todo_tab:
        show_todo_list()


if __name__ == "__main__":
    main()
