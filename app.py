import streamlit as st
from datetime import datetime, date, time as dtime
import uuid
import random

import storage
import plant

st.set_page_config(page_title="GrowTask", page_icon="\U0001F331", layout="wide")

# ---------- SESSION STATE SETUP (runs once) ----------
if "tasks" not in st.session_state:
    st.session_state.tasks = storage.load_tasks()
if "plant_data" not in st.session_state:
    st.session_state.plant_data = storage.load_plant()
if "math_problem" not in st.session_state:
    st.session_state.math_problem = None

def save():
    storage.save_tasks(st.session_state.tasks)
    storage.save_plant(st.session_state.plant_data)


def complete_task(task_id):
    for t in st.session_state.tasks:
        if t["id"] == task_id and not t["completed"]:
            t["completed"] = True
            st.session_state.plant_data["points"] = st.session_state.plant_data.get("points", 0) + 15
            save()
            st.balloons()
            return


def delete_task(task_id):
    st.session_state.tasks = [t for t in st.session_state.tasks if t["id"] != task_id]
    save()


def snooze_task(task_id, minutes=10):
    from datetime import timedelta
    for t in st.session_state.tasks:
        if t["id"] == task_id:
            t["due"] = (datetime.now() + timedelta(minutes=minutes)).isoformat()
    save()


# ---------- SIDEBAR: PLANT + ADD TASK ----------
with st.sidebar:
    st.markdown(plant.plant_svg(st.session_state.plant_data.get("points", 0)), unsafe_allow_html=True)

    points = st.session_state.plant_data.get("points", 0)
    threshold, name = plant.next_stage_info(points)
    if threshold:
        st.caption(f"{threshold - points} points to next stage")
    else:
        st.caption("Full bloom! \U0001F333")

    st.divider()
    st.subheader("\u2795 Add a Task")

    with st.form("add_task_form", clear_on_submit=True):
        title = st.text_input("Task title")
        due_date = st.date_input("Due date", value=date.today())
        due_time = st.time_input("Due time", value=dtime(datetime.now().hour, datetime.now().minute))
        submitted = st.form_submit_button("Save Task")

        if submitted:
            if not title.strip():
                st.warning("Please enter a task title.")
            else:
                due_dt = datetime.combine(due_date, due_time)
                st.session_state.tasks.append({
                    "id": str(uuid.uuid4()),
                    "title": title.strip(),
                    "due": due_dt.isoformat(),
                    "completed": False,
                    "created": datetime.now().isoformat(),
                })
                save()
                st.success("Task added!")


# ---------- MAIN AREA: REMINDER BANNER FOR DUE TASKS ----------
st.title("\U0001F331 GrowTask — Grow while you go")

now = datetime.now()
due_now = [t for t in st.session_state.tasks
           if not t["completed"] and datetime.fromisoformat(t["due"]) <= now]

for t in due_now:
    with st.container(border=True):
        st.warning(f"\U0001F33C **{t['title']}** is due! Your plant is waiting for you.")
        c1, c2, c3 = st.columns(3)
        if c1.button("\u2705 Mark Done", key=f"done_{t['id']}"):
            complete_task(t["id"])
            st.rerun()
        if c2.button("\u23F0 Snooze 10 min", key=f"snooze_{t['id']}"):
            snooze_task(t["id"])
            st.rerun()
        if c3.button("\U0001F3AE Play a game first", key=f"game_{t['id']}"):
            st.session_state.math_problem = None  # force a fresh problem
            st.session_state["quiz_for_task"] = t["id"]
            st.rerun()

# ---------- MATH QUIZ (triggered from "Play a game first") ----------
if st.session_state.get("quiz_for_task"):
    task_id = st.session_state["quiz_for_task"]
    with st.container(border=True):
        st.subheader("\U0001F9E0 Quick Focus Game")
        if st.session_state.math_problem is None:
            a, b = random.randint(2, 12), random.randint(2, 12)
            op = random.choice(["+", "-", "x"])
            if op == "-":
                a, b = max(a, b), min(a, b)
            answer = a + b if op == "+" else (a - b if op == "-" else a * b)
            st.session_state.math_problem = (a, b, op, answer)

        a, b, op, answer = st.session_state.math_problem
        st.write(f"### {a} {op} {b} = ?")
        guess = st.number_input("Your answer", step=1, key="quiz_guess")
        if st.button("Submit Answer"):
            if int(guess) == answer:
                st.success("\U0001F389 Correct!")
                complete_task(task_id)
                st.session_state.math_problem = None
                st.session_state["quiz_for_task"] = None
                st.rerun()
            else:
                st.error("Not quite, try again!")

# ---------- PENDING TASKS LIST ----------
pending = [t for t in st.session_state.tasks if not t["completed"]]
pending.sort(key=lambda t: datetime.fromisoformat(t["due"]))

if pending:
    st.subheader(f"\U0001F4CC {len(pending)} task(s) pending")
else:
    st.subheader("All caught up! \U0001F389")

for t in pending:
    due_dt = datetime.fromisoformat(t["due"])
    overdue = due_dt < now
    with st.container(border=True):
        c1, c2, c3 = st.columns([4, 2, 2])
        label_color = "red" if overdue else "green"
        c1.markdown(f"**\U0001F4DD {t['title']}**")
        c1.markdown(f":{label_color}[{'Overdue' if overdue else 'Due'}: {due_dt.strftime('%b %d, %I:%M %p')}]")
        if c2.button("\u2705 Complete", key=f"complete_{t['id']}"):
            complete_task(t["id"])
            st.rerun()
        if c3.button("\U0001F5D1 Delete", key=f"delete_{t['id']}"):
            delete_task(t["id"])
            st.rerun()