import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")
PLANT_FILE = os.path.join(DATA_DIR, "plant.json")

def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)

def load_plant():
    if not os.path.exists(PLANT_FILE):
        return {"points": 0}
    with open(PLANT_FILE, "r") as f:
        return json.load(f)

def save_plant(plant_data):
    with open(PLANT_FILE, "w") as f:
        json.dump(plant_data, f, indent=2)