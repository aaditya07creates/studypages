# storage.py
"""Save / load JSON lessons."""

import os, json
HERE = os.path.dirname(__file__)
LESSONS_DIR = r"C:\StudyPages\Lessons"

if not os.path.isdir(r"C:\StudyPages"):
    os.makedirs(r"C:\StudyPages")
    os.makedirs(r"C:\StudyPages\Assets")

if not os.path.isdir(LESSONS_DIR):
    os.makedirs(LESSONS_DIR)

def save_lesson(path: str, data: dict):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def save_lesson_in_folder(data: dict, filename: str = None):
    if not filename:
        filename = "lesson.json"
    if not filename.endswith(".json"):
        filename += ".json"
    path = os.path.join(LESSONS_DIR, filename)
    save_lesson(path, data)
    return path

def load_lesson(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def last_saved_lesson():
    files = [os.path.join(LESSONS_DIR, f) for f in os.listdir(LESSONS_DIR) if f.endswith(".json")]
    if not files:
        return None
    files.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return files[0]
