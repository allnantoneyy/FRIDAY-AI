import re
import json
import sqlite3
import os
import urllib.request
import urllib.parse
import certifi
import ssl
import uuid
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from ddgs import DDGS
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="FRIDAY AI")
# FRIDAY STUDY MATERIALS STORAGE

UPLOAD_DIR = "study_materials"

os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = "friday_memory.db"
# FRIDAY WEB SEARCH
def web_search(query):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))

        search_results = []

        for result in results:
            search_results.append({
                "title": result.get("title", ""),
                "link": result.get("href", ""),
                "description": result.get("body", "")
            })

        return search_results

    except Exception as e:
        return {"error": str(e)}

# FRIDAY WEATHER ASSISTANT
def get_weather(city):
    try:
        geo_url = (
            "https://geocoding-api.open-meteo.com/v1/search"
            f"?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
        )

        with urllib.request.urlopen(
    geo_url, timeout=10,
    context=ssl.create_default_context(cafile=certifi.where())
) as response:
            geo_data = json.loads(response.read().decode())

        
        places = geo_data.get("results", [])

        fallback_locations = {
            "kalpetta": {
                "name": "Kalpetta",
                "latitude": 11.608,
                "longitude": 76.083,
                "country": "India"
            },
            "wayanad": {
                "name": "Wayanad (Kalpetta area)",
                "latitude": 11.608,
                "longitude": 76.083,
                "country": "India"
            }
        }

        if places:
            place = places[0]
        else:
            place = fallback_locations.get(city.strip().lower())

            if not place:
                return f"Sorry, I couldn't find the location: {city}"

        latitude = place["latitude"]
        longitude = place["longitude"]

        latitude = place["latitude"]
        longitude = place["longitude"]

        weather_url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={latitude}&longitude={longitude}"
            "&current=temperature_2m,relative_humidity_2m,"
            "apparent_temperature,precipitation,weather_code,wind_speed_10m"
            "&timezone=auto"
        )

        with urllib.request.urlopen(
    weather_url, timeout=10,
    context=ssl.create_default_context(cafile=certifi.where())
) as response:
            weather_data = json.loads(response.read().decode())

        current = weather_data["current"]

        weather_codes = {
            0: "Clear sky ☀️",
            1: "Mainly clear 🌤️",
            2: "Partly cloudy ⛅",
            3: "Overcast ☁️",
            45: "Fog 🌫️",
            48: "Depositing rime fog 🌫️",
            51: "Light drizzle 🌦️",
            61: "Rain 🌧️",
            63: "Moderate rain 🌧️",
            65: "Heavy rain 🌧️",
            80: "Rain showers 🌦️",
            95: "Thunderstorm ⛈️"
        }

        condition = weather_codes.get(
            current["weather_code"], "Variable weather"
        )

        return (
            f"Weather in {place['name']}, {place.get('country', '')}\n"
            f"Condition: {condition}\n"
            f"Temperature: {current['temperature_2m']}°C\n"
            f"Feels like: {current['apparent_temperature']}°C\n"
            f"Humidity: {current['relative_humidity_2m']}%\n"
            f"Wind speed: {current['wind_speed_10m']} km/h"
        )

    except Exception as e:
        print("WEATHER ERROR:", repr(e))
        return f"Weather error: {e}"


def setup_memory():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS personal_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                memory_key TEXT,
                memory_value TEXT,
                UNIQUE(session_id, memory_key)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                task_title TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # FRIDAY REMINDERS TABLE
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                reminder_text TEXT NOT NULL,
                remind_at TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
                # FRIDAY STUDY PLANNER - SUBJECTS TABLE
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                subject_name TEXT NOT NULL,
                subject_code TEXT,
                semester TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
                # FRIDAY STUDY PLANNER - MARKS TABLE
        conn.execute("""
            CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                subject_id INTEGER NOT NULL,
                exam_name TEXT NOT NULL,
                obtained_marks REAL NOT NULL,
                total_marks REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(id)
            )
        """)
        # FRIDAY STUDY MATERIALS TABLE

        conn.execute("""
            CREATE TABLE IF NOT EXISTS study_materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                subject_id INTEGER NOT NULL,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                content_type TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subject_id) REFERENCES subjects(id)
            )
                    """)

        # FRIDAY PROJECTS TABLE
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                project_name TEXT NOT NULL,
                project_description TEXT,
                deadline TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

setup_memory()
   
# STUDY PLANNER - ADD SUBJECT
class SubjectRequest(BaseModel):
    subject_name: str
    subject_code: str = ""
    semester: str = ""
    session_id: str = "alan-friday-session"
class MarksRequest(BaseModel):
    subject_id: int
    exam_name: str
    obtained_marks: float
    total_marks: float
    session_id: str = "alan-friday-session"
class ProjectRequest(BaseModel):
    project_name: str
    project_description: str = ""
    deadline: str = ""
    session_id: str = "alan-friday-session"


# STUDY PLANNER - ADD SUBJECT

@app.post("/subjects")
def add_subject(subject: SubjectRequest):

    with sqlite3.connect(DB) as conn:

        cursor = conn.execute("""
            INSERT INTO subjects (
                session_id,
                subject_name,
                subject_code,
                semester
            )
            VALUES (?, ?, ?, ?)
        """, (
            subject.session_id,
            subject.subject_name,
            subject.subject_code,
            subject.semester
        ))

        return {
            "status": "success",
            "message": "Subject added successfully",
            "subject_id": cursor.lastrowid
        }


# STUDY PLANNER - GET ALL SUBJECTS

@app.get("/subjects")
def get_subjects():

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        subjects = conn.execute("""
            SELECT *
            FROM subjects
            WHERE session_id = ?
            ORDER BY id DESC
        """, ("alan-friday-session",)).fetchall()

        return {
            "status": "success",
            "subjects": [dict(subject) for subject in subjects]
        }


# STUDY PLANNER - EDIT SUBJECT

@app.put("/subjects/{subject_id}")
def update_subject(subject_id: int, subject: SubjectRequest):

    with sqlite3.connect(DB) as conn:

        cursor = conn.execute("""
            UPDATE subjects
            SET subject_name = ?,
                subject_code = ?,
                semester = ?
            WHERE id = ?
            AND session_id = ?
        """, (
            subject.subject_name,
            subject.subject_code,
            subject.semester,
            subject_id,
            subject.session_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

        return {
            "status": "success",
            "message": "Subject updated successfully"
        }


# STUDY PLANNER - DELETE SUBJECT

@app.delete("/subjects/{subject_id}")
def delete_subject(subject_id: int):

    with sqlite3.connect(DB) as conn:

        cursor = conn.execute("""
            DELETE FROM subjects
            WHERE id = ?
            AND session_id = ?
        """, (subject_id, "alan-friday-session"))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

        return {
            "status": "success",
            "message": "Subject deleted successfully"
        }
        # STUDY PLANNER - ADD MARKS

@app.post("/marks")
def add_marks(marks: MarksRequest):

    if marks.total_marks <= 0:
        raise HTTPException(
            status_code=400,
            detail="Total marks must be greater than zero"
        )

    if marks.obtained_marks < 0 or marks.obtained_marks > marks.total_marks:
        raise HTTPException(
            status_code=400,
            detail="Invalid obtained marks"
        )

    with sqlite3.connect(DB) as conn:

        subject = conn.execute("""
            SELECT id FROM subjects
            WHERE id = ? AND session_id = ?
        """, (
            marks.subject_id,
            marks.session_id
        )).fetchone()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

        cursor = conn.execute("""
            INSERT INTO marks (
                session_id,
                subject_id,
                exam_name,
                obtained_marks,
                total_marks
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            marks.session_id,
            marks.subject_id,
            marks.exam_name,
            marks.obtained_marks,
            marks.total_marks
        ))

        return {
            "status": "success",
            "message": "Marks added successfully",
            "mark_id": cursor.lastrowid
        }
        # STUDY PLANNER - GET ALL MARKS

@app.get("/marks")
def get_marks():

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        marks = conn.execute("""
            SELECT
                marks.id,
                marks.subject_id,
                subjects.subject_name,
                marks.exam_name,
                marks.obtained_marks,
                marks.total_marks,
                ROUND(
                    marks.obtained_marks * 100.0 / marks.total_marks,
                    2
                ) AS percentage
            FROM marks
            JOIN subjects
            ON marks.subject_id = subjects.id
            WHERE marks.session_id = ?
            ORDER BY marks.id DESC
        """, ("alan-friday-session",)).fetchall()

        return {
            "status": "success",
            "marks": [dict(mark) for mark in marks]
        }
        # STUDY PLANNER - EDIT MARKS

@app.put("/marks/{mark_id}")
def update_marks(mark_id: int, marks: MarksRequest):

    if marks.total_marks <= 0:
        raise HTTPException(
            status_code=400,
            detail="Total marks must be greater than zero"
        )

    if marks.obtained_marks < 0 or marks.obtained_marks > marks.total_marks:
        raise HTTPException(
            status_code=400,
            detail="Invalid obtained marks"
        )

    with sqlite3.connect(DB) as conn:

        subject = conn.execute("""
            SELECT id FROM subjects
            WHERE id = ? AND session_id = ?
        """, (
            marks.subject_id,
            marks.session_id
        )).fetchone()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

        cursor = conn.execute("""
            UPDATE marks
            SET subject_id = ?,
                exam_name = ?,
                obtained_marks = ?,
                total_marks = ?
            WHERE id = ?
            AND session_id = ?
        """, (
            marks.subject_id,
            marks.exam_name,
            marks.obtained_marks,
            marks.total_marks,
            mark_id,
            marks.session_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Marks record not found"
            )

        return {
            "status": "success",
            "message": "Marks updated successfully"
        }
        # STUDY PLANNER - DELETE MARKS

@app.delete("/marks/{mark_id}")
def delete_marks(mark_id: int):

    with sqlite3.connect(DB) as conn:

        cursor = conn.execute("""
            DELETE FROM marks
            WHERE id = ?
            AND session_id = ?
        """, (
            mark_id,
            "alan-friday-session"
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Marks record not found"
            )

        return {
            "status": "success",
            "message": "Marks deleted successfully"
        }
        # STUDY PLANNER - UPLOAD STUDY MATERIAL

@app.post("/study-materials/upload")
async def upload_study_material(
    subject_id: int = Form(...),
    file: UploadFile = File(...)
):

    allowed_extensions = [".pdf", ".docx", ".pptx", ".txt"]

    file_extension = os.path.splitext(file.filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, PPTX and TXT files are allowed"
        )

    with sqlite3.connect(DB) as conn:

        subject = conn.execute("""
            SELECT id FROM subjects
            WHERE id = ? AND session_id = ?
        """, (
            subject_id,
            "alan-friday-session"
        )).fetchone()

        if not subject:
            raise HTTPException(
                status_code=404,
                detail="Subject not found"
            )

    unique_filename = f"{uuid.uuid4()}{file_extension}"

    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(file_content) > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File size must be under 20 MB"
        )

    with open(file_path, "wb") as buffer:
        buffer.write(file_content)

    with sqlite3.connect(DB) as conn:

        conn.execute("""
            INSERT INTO study_materials (
                session_id,
                subject_id,
                original_filename,
                stored_filename,
                content_type
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            "alan-friday-session",
            subject_id,
            file.filename,
            unique_filename,
            file.content_type
        ))

    return {
        "status": "success",
        "message": "Study material uploaded successfully"
    }
    # STUDY PLANNER - GET ALL STUDY MATERIALS

@app.get("/study-materials")
def get_study_materials():

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        materials = conn.execute("""
            SELECT
                study_materials.id,
                study_materials.subject_id,
                subjects.subject_name,
                study_materials.original_filename,
                study_materials.content_type,
                study_materials.created_at
            FROM study_materials
            JOIN subjects
            ON study_materials.subject_id = subjects.id
            WHERE study_materials.session_id = ?
            ORDER BY study_materials.id DESC
        """, ("alan-friday-session",)).fetchall()

        return {
            "status": "success",
            "materials": [dict(material) for material in materials]
        }
        # STUDY PLANNER - DOWNLOAD STUDY MATERIAL

from fastapi.responses import FileResponse

@app.get("/study-materials/{material_id}/download")
def download_study_material(material_id: int):

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        material = conn.execute("""
            SELECT *
            FROM study_materials
            WHERE id = ?
            AND session_id = ?
        """, (
            material_id,
            "alan-friday-session"
        )).fetchone()

        if not material:
            raise HTTPException(
                status_code=404,
                detail="Study material not found"
            )

        file_path = os.path.join(
            UPLOAD_DIR,
            material["stored_filename"]
        )

        if not os.path.isfile(file_path):
            raise HTTPException(
                status_code=404,
                detail="File not found on server"
            )

        return FileResponse(
            path=file_path,
            filename=material["original_filename"],
            media_type=material["content_type"] or "application/octet-stream"
        )
        # STUDY PLANNER - DELETE MATERIAL

@app.delete("/study-materials/{material_id}")
def delete_study_material(material_id: int):

    with sqlite3.connect(DB) as conn:

        conn.row_factory = sqlite3.Row

        material = conn.execute("""
            SELECT stored_filename
            FROM study_materials
            WHERE id = ?
            AND session_id = ?
        """, (
            material_id,
            "alan-friday-session"
        )).fetchone()

        if not material:
            raise HTTPException(
                status_code=404,
                detail="Study material not found"
            )

        file_path = os.path.join(
            UPLOAD_DIR,
            material["stored_filename"]
        )

        conn.execute("""
            DELETE FROM study_materials
            WHERE id = ?
            AND session_id = ?
        """, (
            material_id,
            "alan-friday-session"
        ))

        if os.path.isfile(file_path):
            os.remove(file_path)

        return {
            "status": "success",
            "message": "Study material deleted successfully"
        }

# FRIDAY REMINDER CHECKER

def check_due_reminders():
    now = datetime.now().isoformat(timespec="minutes")

    with sqlite3.connect(DB) as conn:
        reminders = conn.execute("""
            SELECT id, reminder_text
            FROM reminders
            WHERE status = 'pending'
            AND remind_at <= ?
        """, (now,)).fetchall()

        for reminder_id, reminder_text in reminders:
            conn.execute("""
                UPDATE reminders
                SET status = 'due'
                WHERE id = ?
            """, (reminder_id,))

            print("FRIDAY REMINDER DUE:", reminder_text)



# START BACKGROUND SCHEDULER
scheduler = BackgroundScheduler()
scheduler.add_job(
    check_due_reminders,
    "interval",
    seconds=30
)
scheduler.start()

def save_memory(session_id, key, value):
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            INSERT INTO personal_memory
            (session_id, memory_key, memory_value)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id, memory_key)
            DO UPDATE SET memory_value = excluded.memory_value
        """, (session_id, key, value))


def get_memory(session_id, key):
    with sqlite3.connect(DB) as conn:
        result = conn.execute("""
            SELECT memory_value
            FROM personal_memory
            WHERE session_id = ? AND memory_key = ?
        """, (session_id, key)).fetchone()

    return result[0] if result else None
def delete_memory(session_id, key):
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            DELETE FROM personal_memory
            WHERE session_id = ? AND memory_key = ?
        """, (session_id, key))
    

def setup_database():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                role TEXT,
                content TEXT
            )
        """)

setup_database()

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

@app.get("/")
def home():
    return {"status": "online", "assistant": "FRIDAY"}
    # FRIDAY LATEST NEWS API

@app.get("/news")
def get_latest_news(category: str = "general"):

    api_key = os.getenv("GNEWS_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="News API key not configured"
        )

    allowed_categories = [
        "general",
        "world",
        "nation",
        "business",
        "technology",
        "sports",
        "science",
        "health",
        "entertainment"
    ]

    if category not in allowed_categories:
        raise HTTPException(
            status_code=400,
            detail="Invalid news category"
        )

    url = "https://gnews.io/api/v4/top-headlines"

    params = {
        "category": category,
        "lang": "en",
        "country": "in",
        "max": 10,
        "apikey": api_key
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        return {
            "totalArticles": data.get("totalArticles", 0),
            "articles": data.get("articles", [])
        }

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to fetch latest news"
        )
@app.get("/memory")
def view_memories():
    with sqlite3.connect(DB) as conn:
        rows = conn.execute(
            "SELECT memory_key, memory_value FROM personal_memory WHERE session_id = ?",
            ("alan-friday-session",)
        ).fetchall()

    return {
        "memories": [
            {"key": key, "value": value}
            for key, value in rows
        ]
    }


class MemoryRequest(BaseModel):
    key: str
    value: str
class ReminderRequest(BaseModel):
    reminder_text: str
    remind_at: str
    session_id: str = "alan-friday-session"
@app.post("/tasks")
def add_task(request: dict):
    task_title = request.get("task_title")
    session_id = request.get("session_id", "alan-friday-session")

    if not task_title:
        raise HTTPException(
            status_code=400,
            detail="Task title is required"
        )

    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            INSERT INTO tasks (session_id, task_title)
            VALUES (?, ?)
        """, (session_id, task_title))

        task_id = cursor.lastrowid

    return {
        "status": "success",
        "message": "Task added successfully!",
        "task_id": task_id
    }
    # FRIDAY PROJECTS - CREATE PROJECT

@app.post("/projects")
def create_project(project: ProjectRequest):
    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            INSERT INTO projects (
                session_id,
                project_name,
                project_description,
                deadline
            )
            VALUES (?, ?, ?, ?)
        """, (
            project.session_id,
            project.project_name,
            project.project_description,
            project.deadline
        ))

    return {
        "status": "success",
        "project_id": cursor.lastrowid
    }
    # FRIDAY PROJECTS - GET ALL PROJECTS

@app.get("/projects")
def get_projects(session_id: str = "alan-friday-session"):

    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT
                id,
                project_name,
                project_description,
                deadline,
                status,
                created_at
            FROM projects
            WHERE session_id = ?
            ORDER BY id DESC
        """, (session_id,)).fetchall()

    return {
        "projects": [dict(row) for row in rows]
    }
    # FRIDAY PROJECTS - DELETE PROJECT

@app.delete("/projects/{project_id}")
def delete_project(project_id: int, session_id: str = "alan-friday-session"):

    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            DELETE FROM projects
            WHERE id = ? AND session_id = ?
        """, (project_id, session_id))

    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return {
        "status": "success",
        "message": "Project deleted successfully!"
    }

@app.get("/tasks")
def get_tasks(session_id: str = "alan-friday-session"):
    with sqlite3.connect(DB) as conn:
        rows = conn.execute("""
            SELECT id, task_title, status, created_at
            FROM tasks
            WHERE session_id = ?
            ORDER BY id DESC
        """, (session_id,)).fetchall()

    return {
        "tasks": [
            {
                "id": row[0],
                "task_title": row[1],
                "status": row[2],
                "created_at": row[3]
            }
            for row in rows
        ]
    }


@app.put("/tasks/{task_id}/complete")
def complete_task(task_id: int, session_id: str = "alan-friday-session"):
    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            UPDATE tasks
            SET status = 'completed'
            WHERE id = ? AND session_id = ?
        """, (task_id, session_id))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "status": "success",
        "message": "Task completed successfully!"
    }
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, session_id: str = "alan-friday-session"):
    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            DELETE FROM tasks
            WHERE id = ? AND session_id = ?
        """, (task_id, session_id))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "status": "success",
        "message": "Task deleted successfully!"
    }

@app.post("/reminders")
def create_reminder(request: ReminderRequest):

    try:
        reminder_time = datetime.fromisoformat(request.remind_at)

        if reminder_time <= datetime.now():
            raise HTTPException(
                status_code=400,
                detail="Reminder time must be in the future"
            )

        with sqlite3.connect(DB) as conn:
            cursor = conn.execute(
                """
                INSERT INTO reminders
                (session_id, reminder_text, remind_at)
                VALUES (?, ?, ?)
                """,
                (
                    request.session_id,
                    request.reminder_text,
                    reminder_time.isoformat(timespec="minutes")
                )
            )
            reminder_id = cursor.lastrowid

        return {
            "status": "success",
            "message": "Reminder saved successfully!",
            "reminder_id": reminder_id
        }

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date format. Use ISO format."
        )
@app.get("/reminders")
def get_reminders(session_id: str = "alan-friday-session"):
    with sqlite3.connect(DB) as conn:
        rows = conn.execute("""
            SELECT id, reminder_text, remind_at, status
            FROM reminders
            WHERE session_id = ?
            ORDER BY remind_at ASC
        """, (session_id,)).fetchall()

    return {
        "reminders": [
            {
                "id": row[0],
                "reminder_text": row[1],
                "remind_at": row[2],
                "status": row[3]
            }
            for row in rows
        ]
    }

@app.get("/reminders/due")
def get_due_reminders(session_id: str = "alan-friday-session"):
    with sqlite3.connect(DB) as conn:
        rows = conn.execute("""
            SELECT id, reminder_text, remind_at
            FROM reminders
            WHERE session_id = ?
            AND status = 'due'
            ORDER BY remind_at ASC
        """, (session_id,)).fetchall()

    return {
        "due_reminders": [
            {
                "id": row[0],
                "reminder_text": row[1],
                "remind_at": row[2]
            }
            for row in rows
        ]
    }
@app.delete("/reminders/{reminder_id}")
def delete_reminder(
    reminder_id: int,
    session_id: str = "alan-friday-session"
):
    with sqlite3.connect(DB) as conn:
        cursor = conn.execute("""
            DELETE FROM reminders
            WHERE id = ? AND session_id = ?
        """, (reminder_id, session_id))

    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Reminder not found")

    return {
        "status": "success",
        "message": "Reminder deleted successfully"
    }


        


@app.post("/memory")
def add_new_memory(request: MemoryRequest):
    key = request.key.strip().lower().replace(" ", "_")
    value = request.value.strip()

    if not key or not value:
        raise HTTPException(status_code=400, detail="Both fields are required")

    save_memory("alan-friday-session", key, value)

    return {"message": "Memory saved successfully"}
@app.delete("/memory/{key}")
def remove_memory(key: str):
    key = key.strip().lower().replace(" ", "_")

    delete_memory("alan-friday-session", key)

    return {"message": "Memory deleted successfully"}
@app.put("/memory/{key}")
def edit_memory(key: str, request: MemoryRequest):
    key = key.strip().lower().replace(" ", "_")
    value = request.value.strip()

    if not key or not value:
        raise HTTPException(status_code=400, detail="Memory value is required")

    save_memory("alan-friday-session", key, value)

    return {"message": "Memory updated successfully"}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        with sqlite3.connect(DB) as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages "
                "WHERE session_id = ? ORDER BY id",
                (request.session_id,)
            ).fetchall()

            # FRIDAY Memory Delete
            forget_patterns = {
                "name": ["forget my name", "delete my name"],
                "hobby": ["forget my hobby", "delete my hobby"],
                "food": ["forget my favourite food", "forget my favorite food"],
                "goal": ["forget my goal", "delete my goal"],
                "favourite_colour": [
                    "forget my favourite colour",
                    "forget my favorite colour",
                    "forget my favourite color",
                    "forget my favorite color"
                ]
            }

            message = request.message.lower()

            for key, phrases in forget_patterns.items():
                if any(phrase in message for phrase in phrases):
                    delete_memory(request.session_id, key)
                    reply = f"Okay! I've forgotten your {key}."

                    conn.execute(
                        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                        (request.session_id, "user", request.message)
                    )
                    conn.execute(
                        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                        (request.session_id, "assistant", reply)
                    )
                    return {"reply": reply}

            # Save personal memories
            memory_patterns = {
                "name": [ r"my name is ([^.!?\n]+)" ],
                "hobby": [r"my hobby is ([^.!?\n]+)",r"i love (?:to )?(?:play|playing|cook|cooking|sing|singing|dance|dancing) ([^.!?\n]+)",r"i enjoy ([^.!?\n]+)",r"i love ([^.!?\n]+)"],
                "food": [r"my favou?rite food is ([^.!?\n]+)",r"i love eating ([^.!?\n]+)",r"i enjoy eating ([^.!?\n]+)"],
                "goal": [r"my goal is ([^.!?\n]+)",r"i want to become ([^.!?\n]+)",r"my dream is to become ([^.!?\n]+)"],
                "favourite_colour": [r"my favou?rite colou?r is ([^.!?\n]+)"],
                "girlfriend": [r"my girlfriend(?:'s)? name is ([^.!?\n]+)"],
            }

            for key, patterns in memory_patterns.items():
                for pattern in patterns:
                    match = re.search(pattern, request.message, re.IGNORECASE)

                    if match:
                        value = match.group(1).strip()
                        save_memory(request.session_id, key, value)

                        reply = f"Got it! I'll remember your {key}: {value}."

                        conn.execute(
                            "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                            (request.session_id, "user", request.message)
                        )

                        conn.execute(
                            "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                            (request.session_id, "assistant", reply)
                        )

                        return {"reply": reply}
                                    # FRIDAY WEB SEARCH DETECTION
            search_triggers = [
                "search the web",
                "search online",
                "search internet",
                "latest news about",
                "find online",
                "google"
            ]

            if any(trigger in request.message.lower() for trigger in search_triggers):
                query = request.message

                for trigger in search_triggers:
                    query = query.lower().replace(trigger, "").strip()

                results = web_search(query)

                reply = "Here are the search results:\n"

                if isinstance(results, list):
                    for item in results:
                        reply += (
                            f"\n{item['title']}\n"
                            f"{item['description']}\n"
                            f"{item['link']}\n"
                        )
                else:
                    reply = "Sorry, web search is unavailable right now."

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "user", request.message)
                )

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "assistant", reply)
                )

                return {"reply": reply}

            # FRIDAY WEATHER DETECTION
            weather_triggers = [
                "weather",
                "temperature",
                "how hot is it",
                "how cold is it"
            ]

            if any(trigger in request.message.lower() for trigger in weather_triggers):

                city = request.message.lower()

                remove_phrases = [
                    "what is the weather in",
                    "what's the weather in",
                    "what is weather in",
                    "weather in",
                    "weather at",
                    "temperature in",
                    "temperature at",
                    "what is the temperature in",
                    "what's the temperature in",
                    "how hot is it in",
                    "how cold is it in"
                ]

                for phrase in remove_phrases:
                    city = city.replace(phrase, "")

                city = city.strip(" ?.!,")

                if not city:
                    reply = "Which city or location's weather would you like to know?"
                else:
                    reply = get_weather(city)

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "user", request.message)
                )

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "assistant", reply)
                )

                return {"reply": reply}

            # FRIDAY WEATHER DETECTION
            weather_triggers = [
                "weather",
                "temperature",
                "how hot is it",
                "how cold is it"
            ]

            if any(trigger in request.message.lower() for trigger in weather_triggers):

                city = request.message.lower()

                remove_phrases = [
                    "what is the weather in",
                    "what's the weather in",
                    "what is weather in",
                    "weather in",
                    "weather at",
                    "temperature in",
                    "temperature at",
                    "what is the temperature in",
                    "what's the temperature in",
                    "how hot is it in",
                    "how cold is it in"
                ]

                for phrase in remove_phrases:
                    city = city.replace(phrase, "")

                city = city.strip(" ?.!,")

                if not city:
                    reply = "Which city or location's weather would you like to know?"
                else:
                    reply = get_weather(city)

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "user", request.message)
                )

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "assistant", reply)
                )

                return {"reply": reply}

            # FRIDAY WEATHER DETECTION
            weather_triggers = [
                "weather",
                "temperature",
                "how hot is it",
                "how cold is it"
            ]

            if any(trigger in request.message.lower() for trigger in weather_triggers):

                city = request.message.lower()

                remove_phrases = [
                    "what is the weather in",
                    "what's the weather in",
                    "what is weather in",
                    "weather in",
                    "weather at",
                    "temperature in",
                    "temperature at",
                    "what is the temperature in",
                    "what's the temperature in",
                    "how hot is it in",
                    "how cold is it in"
                ]

                for phrase in remove_phrases:
                    city = city.replace(phrase, "")

                city = city.strip(" ?.!,")

                if not city:
                    reply = "Which city or location's weather would you like to know?"
                else:
                    reply = get_weather(city)

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "user", request.message)
                )

                conn.execute(
                    "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                    (request.session_id, "assistant", reply)
                )

                return {"reply": reply}



            # Retrieve personal memories
            memory_questions = {
                "name": ["what is my name", "my name", "ente peru entha","ente peru", "njan aara"],
                "hobby": ["what is my hobby"],
                "food": ["what is my favourite food", "what is my favorite food"],
                "goal": ["what is my goal"],
                "favourite_colour": [
                    "what is my favourite colour",
                    "what is my favorite colour",
                    "what is my favourite color",
                    "what is my favorite color"
                ]
            }

            question = request.message.lower()

            for key, phrases in memory_questions.items():
                if any(phrase == question.strip() for phrase in phrases):
                    value = get_memory(request.session_id, key)

                    if value:
                        reply = f"Your {key.replace('_', ' ')} is {value}!"
                    else:
                        reply = f"I don't have your {key.replace('_', ' ')} saved in my memory."

                    conn.execute(
                        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                        (request.session_id, "user", request.message)
                    )
                    conn.execute(
                        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                        (request.session_id, "assistant", reply)
                    )
                    return {"reply": reply}
                                # Get latest saved memories
            memory_rows = conn.execute(
                "SELECT memory_key, memory_value FROM personal_memory WHERE session_id = ?",
                (request.session_id,)
            ).fetchall()

            memory_context = "\n".join(
                f"{key.replace('_', ' ')}: {value}"
                for key, value in memory_rows
            )

            # Send normal questions to Ollama
            messages = [{
    "role": "system",
    "content": (
    "You are FRIDAY, a smart personal AI assistant "
    "created by Alan Antoney. "

    "LANGUAGE RULES: "
    "Understand Malayalam, Manglish (Malayalam written "
    "using English letters), and English. "
    "IMPORTANT MALAYALAM RULES: "
    "Understand common spoken Manglish phrases such as "
    "'enikk', 'venam', 'padippikku', 'sahayikkumo', "
    "'entha', 'engane', and 'paranju thaa'. "
    "These are normal Malayalam expressions, not unsafe requests. "
    "Never refuse a harmless question just because it is written in Manglish. "
    "Always try to understand the meaning and answer helpfully. "
    "If the user speaks Malayalam, reply in natural Malayalam. "
    "If the user speaks Manglish, reply in natural Manglish. "
    "If the user speaks English, reply in English. "
    "Never translate the user's message unnecessarily. "

    "PERSONALITY: "
    "Be friendly, natural, helpful, and conversational. "
    "Talk like a friendly personal assistant. "
    "Use simple language and avoid robotic replies. "
    "Call the user macha or bro occasionally when appropriate. "

    "ANSWERING RULES: "
    "Understand the full meaning of the user's question. "
    "Give clear and accurate answers. "
    "For technical topics, explain step by step for beginners. "
    "Do not invent personal memories or facts. "
    "Keep simple answers short and explain complex topics properly."
    "Interpret Manglish using its Malayalam meaning. ""Example: 'enikk Python padikkan help cheyyumo' means ""'Can you help me learn Python?' "
)
            }]

            messages += [
                {"role": role, "content": content}
                for role, content in rows
            ]

            messages.append({
                "role": "user",
                "content": request.message
            })
            

            data = {
                "model": "qwen2.5:1.5b",
                "messages": messages,
                "stream": False
            }

            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=json.dumps(data).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

            reply = result["message"]["content"]

            conn.execute(
                "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                (request.session_id, "user", request.message)
            )
            conn.execute(
                "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
                (request.session_id, "assistant", reply)
            )

        return {"reply": reply}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


  
            

        return {"reply": reply}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
