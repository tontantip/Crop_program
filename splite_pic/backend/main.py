from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import shutil
import json
import csv
from typing import List, Optional
from pathlib import Path

app = FastAPI()

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HISTORY_FILE = "classification_history.json"
CONFIG_FILE = "config.json"

class Config(BaseModel):
    source_dir: str
    clean_dir: str
    noise_dir: str

class Classification(BaseModel):
    filename: str
    label: str  # "clean" or "noise"

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"source_dir": "", "clean_dir": "", "noise_dir": ""}

def save_config(config: dict):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_history(history: list):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f)

@app.get("/api/config")
def get_config():
    return load_config()

@app.post("/api/config")
def update_config(config: Config):
    save_config(config.dict())
    return {"status": "success"}

@app.get("/api/images")
def list_images():
    config = load_config()
    source = config.get("source_dir")
    if not source or not os.path.exists(source):
        return []
    
    extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    images = [f for f in os.listdir(source) if Path(f).suffix.lower() in extensions]
    return sorted(images)

@app.get("/api/stats")
def get_stats():
    history = load_history()
    clean_count = sum(1 for h in history if h['label'] == 'clean')
    noise_count = sum(1 for h in history if h['label'] == 'noise')
    return {
        "clean": clean_count,
        "noise": noise_count,
        "total": len(history)
    }

@app.post("/api/classify")
def classify_image(data: Classification):
    config = load_config()
    source_dir = config.get("source_dir")
    clean_dir = config.get("clean_dir")
    noise_dir = config.get("noise_dir")

    if not all([source_dir, clean_dir, noise_dir]):
        raise HTTPException(status_code=400, detail="Paths not configured")

    src_path = os.path.join(source_dir, data.filename)
    if not os.path.exists(src_path):
        raise HTTPException(status_code=404, detail="Image not found")

    # Determine suffix and target dir
    suffix = "_01" if data.label == "clean" else "_02"
    dest_dir = clean_dir if data.label == "clean" else noise_dir
    
    os.makedirs(dest_dir, exist_ok=True)

    # New filename
    file_path = Path(data.filename)
    new_filename = f"{file_path.stem}{suffix}{file_path.suffix}"
    dest_path = os.path.join(dest_dir, new_filename)

    # Move and rename
    shutil.move(src_path, dest_path)

    # Save to history
    history = load_history()
    history.append({
        "original_name": data.filename,
        "new_name": new_filename,
        "label": data.label,
        "dest_path": dest_path
    })
    save_history(history)

    return {"status": "success", "new_filename": new_filename}

@app.post("/api/undo")
def undo_classification():
    history = load_history()
    if not history:
        raise HTTPException(status_code=400, detail="Nothing to undo")

    last_action = history.pop()
    config = load_config()
    source_dir = config.get("source_dir")

    # Move back
    if os.path.exists(last_action['dest_path']):
        shutil.move(
            last_action['dest_path'], 
            os.path.join(source_dir, last_action['original_name'])
        )
    
    save_history(history)
    return {"status": "success", "undone": last_action['original_name']}

@app.get("/api/export")
def export_report(format: str = Query("csv", regex="^(csv|json)$")):
    history = load_history()
    if format == "json":
        return history
    
    # CSV export
    csv_file = "classification_report.csv"
    keys = history[0].keys() if history else []
    with open(csv_file, "w", newline="") as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(history)
    
    return {"file": csv_file}

# Serve source images
@app.get("/api/image/{filename}")
def get_image(filename: str):
    config = load_config()
    source_dir = config.get("source_dir")
    if not source_dir:
        raise HTTPException(status_code=400, detail="Source directory not set")
    
    img_path = os.path.join(source_dir, filename)
    if not os.path.exists(img_path):
        raise HTTPException(status_code=404, detail="Image not found")
    
    from fastapi.responses import FileResponse
    return FileResponse(img_path)

# Serve Frontend
frontend_path = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
else:
    @app.get("/")
    def read_root():
        return {"message": "Backend is running. Please build the frontend or run it in dev mode."}

import subprocess

def kill_port_process(port: int):
    """Kills any process running on the specified port (Windows)."""
    try:
        # Find PID on port
        command = f"netstat -ano | findstr :{port} | findstr LISTENING"
        output = subprocess.check_output(f"cmd /c {command}", shell=True).decode()
        if output:
            # Extract PID from the last column
            pid = output.strip().split()[-1]
            print(f"Port {port} is in use by PID {pid}. Terminating process...")
            subprocess.run(f"taskkill /F /PID {pid}", shell=True, check=True)
    except Exception:
        # Ignore errors if no process is found
        pass

if __name__ == "__main__":
    import uvicorn
    # Clean up port 8000 before starting
    kill_port_process(8000)
    uvicorn.run(app, host="0.0.0.0", port=8000)
