import argparse
import cv2
import os
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
import webbrowser

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Global configuration
config = {
    "input_dir": "",
    "output_dir": "",
    "size": 224
}

class CropRequest(BaseModel):
    filename: str
    x: int
    y: int
    width: int
    height: int

class ConfigUpdate(BaseModel):
    input_dir: str
    output_dir: str
    size: int

@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    return templates.TemplateResponse(request, "index.html")

@app.get("/api/config")
async def get_config():
    return config

@app.post("/api/config")
async def update_config(new_config: ConfigUpdate):
    config["input_dir"] = new_config.input_dir
    config["output_dir"] = new_config.output_dir
    config["size"] = new_config.size
    
    # Ensure output dir exists
    if config["output_dir"]:
        Path(config["output_dir"]).mkdir(parents=True, exist_ok=True)
        
    return {"status": "success"}

@app.post("/api/select-folder")
def api_select_folder():
    path = select_folder("Select Folder")
    return {"path": path}

@app.get("/api/images")
async def get_images():
    if not config["input_dir"]:
        return []
    input_path = Path(config["input_dir"])
    if not input_path.exists():
        return []
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
    images = sorted([f.name for f in input_path.iterdir() if f.suffix.lower() in valid_extensions])
    return images

@app.get("/api/output-images")
async def get_output_images():
    if not config["output_dir"]:
        return {"count": 0, "images": []}
    output_path = Path(config["output_dir"])
    if not output_path.exists():
        return {"count": 0, "images": []}
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp')
    images = sorted([f.name for f in output_path.iterdir() if f.suffix.lower() in valid_extensions], reverse=True)
    return {"count": len(images), "images": images}

@app.get("/image/{filename}")
async def get_image(filename: str):
    file_path = Path(config["input_dir"]) / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)

@app.post("/api/crop")
async def crop_image(req: CropRequest):
    input_path = Path(config["input_dir"]) / req.filename
    output_dir = Path(config["output_dir"])
    
    if input_path.parent.resolve() == output_dir.resolve():
        raise HTTPException(status_code=400, detail="Input and Output folders are the same. Overwriting is disabled.")

    if not input_path.exists():
        raise HTTPException(status_code=404, detail="Source image not found")

    image = cv2.imread(str(input_path))
    if image is None:
        raise HTTPException(status_code=500, detail="Error loading image")

    h, w = image.shape[:2]
    
    # Coordinates from Cropper.js
    x, y, cw, ch = req.x, req.y, req.width, req.height
    
    # Ensure within bounds
    x = max(0, x)
    y = max(0, y)
    cw = min(cw, w - x)
    ch = min(ch, h - y)

    if cw <= 0 or ch <= 0:
        raise HTTPException(status_code=400, detail="Invalid crop dimensions")

    # Crop
    roi = image[y:y+ch, x:x+cw]
    
    # Resize
    final_img = cv2.resize(roi, (config["size"], config["size"]), interpolation=cv2.INTER_AREA)
    
    # Save
    output_path = output_dir / input_path.name
    cv2.imwrite(str(output_path), final_img)
    
    return {"status": "success", "path": str(output_path)}

def select_folder(title):
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)  # Force dialog to the front
    folder_selected = filedialog.askdirectory(title=title)
    root.destroy()
    return folder_selected

def kill_process_on_port(port):
    import subprocess
    import os
    try:
        # Find PID using port
        cmd = f"netstat -aon | findstr :{port}"
        result = subprocess.check_output(cmd, shell=True).decode()
        for line in result.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                pid = line.strip().split()[-1]
                print(f"[INFO] Killing old process on port {port} (PID: {pid})...")
                subprocess.run(f"taskkill /F /PID {pid} /T", shell=True, capture_output=True)
    except Exception:
        pass

def main():
    parser = argparse.ArgumentParser(description="Web-based Image Cropping Tool")
    parser.add_argument("--input_dir", type=str, help="Path to source images folder")
    parser.add_argument("--output_dir", type=str, help="Path to save cropped images")
    parser.add_argument("--size", type=int, default=224, help="Target output size (square)")
    parser.add_argument("--port", type=int, default=8000, help="Port to run the server on")
    
    args = parser.parse_args()

    # Kill old process if exists
    kill_process_on_port(args.port)

    # Set globals
    config["input_dir"] = args.input_dir if args.input_dir else ""
    config["output_dir"] = args.output_dir if args.output_dir else ""
    config["size"] = args.size

    # Ensure output dir exists if provided
    if config["output_dir"]:
        Path(config["output_dir"]).mkdir(parents=True, exist_ok=True)

    print(f"Starting server at http://localhost:{args.port}")
    print(f"Input Directory: {config['input_dir'] if config['input_dir'] else 'Not set'}")
    print(f"Output Directory: {config['output_dir'] if config['output_dir'] else 'Not set'}")
    print(f"Target Size: {config['size']}x{config['size']}")
    
    # Automatically open the browser
    webbrowser.open(f"http://localhost:{args.port}")
    
    uvicorn.run(app, host="127.0.0.1", port=args.port)

if __name__ == "__main__":
    main()
