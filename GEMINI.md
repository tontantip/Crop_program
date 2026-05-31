# Project Overview: Manual Image Cropping Tool

A Python-based utility designed for manual image cropping, specifically optimized for preparing datasets for deep learning training. The tool ensures high-quality, consistent data by enforcing square crops (1:1 aspect ratio) and providing interactive real-time previews.

## Architecture & Technologies
- **Backend:** Python
- **Web UI:** FastAPI, Jinja2 Templates, Cropper.js (JavaScript)
- **Desktop UI:** OpenCV (cv2.imshow)
- **Image Processing:** OpenCV (cv2)
- **Utilities:** Tkinter (for native folder selection dialogs), Pathlib

## Key Features
- **Dual Interfaces:** Choose between a modern browser-based UI or a lightweight desktop window.
- **Enforced 1:1 Aspect Ratio:** All crops are guaranteed to be square.
- **Dynamic Configuration:** Adjust output size and source/destination folders directly in the web UI.
- **Batch Processing:** Sequentially processes all images in a directory.
- **Robustness:** Automatically cleans up zombie processes on the target port before starting the web server.

## Building and Running

### Prerequisites
- Python 3.x
- pip

### Setup
Install the necessary dependencies:
```bash
pip install -r requirements.txt
```

### Running the Web Version (Recommended)
You can launch the web version in two ways:
1.  **Via Batch File (Windows):** Double-click `Start_Web_Cropper.bat`. This will automatically handle port cleanup and launch your browser.
2.  **Via Command Line:**
    ```bash
    python web_crop_tool.py
    ```

### Running the Desktop Version
For a simpler, terminal-integrated experience:
```bash
python crop_tool.py
```

## Development Conventions

### Interactive Controls
Both versions share a consistent set of keyboard shortcuts:
- **'S'**: Save the current crop and advance to the next image.
- **'Q'**: Skip the current image without saving.
- **'R'**: Reset the selection to try again.
- **'Esc'**: (Desktop version) Exit the program.

### File Naming
Saved images are saved using their original filename: `{original_name}{extension}`.

### Folder Selection
If no directory paths are provided as command-line arguments, the tool will automatically open a native system folder dialog for both input and output paths.
