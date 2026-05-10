# Manual Image Cropping Tool (Web & Desktop Versions)

This tool provides two ways to manually crop images to prepare data for training deep learning models. Both versions enforce a 1:1 aspect ratio (square) and support batch processing.

## 🚀 Web Version (JavaScript UI) - Recommended
A modern, browser-based interface using **FastAPI** and **Cropper.js**.

### Features:
- Professional, interactive cropping in your web browser.
- Smooth mouse-driven square selection.
- Sidebar with image queue and progress tracking.
- Hotkey support (S, Q, R).

### How to Run:
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Start the tool:**
   ```bash
   python web_crop_tool.py --input_dir ./path/to/images --output_dir ./path/to/cropped --size 224
   ```
3. The tool will automatically open your default web browser to `http://localhost:8000`.

---

## 🖥️ Desktop Version (OpenCV UI)
A lightweight version that runs directly in an OpenCV window.

### How to Run:
```bash
python crop_tool.py --input_dir ./path/to/images --output_dir ./path/to/cropped --size 224
```

---

## Shared Key Features:
- **Enforces 1:1 aspect ratio** (square selection only).
- **Batch Processing:** Sequentially processes all images in the input directory.
- **Customizable Output:** Resize all crops to a specific dimension (e.g., 224, 512).
- **Common Formats:** Supports `.jpg`, `.jpeg`, `.png`, `.bmp`.

## Interactive Controls (Both Versions):
- **S**: Save the current crop and move to the next image.
- **Q**: Skip the current image.
- **R**: Reset the current selection.
- **Esc** (Desktop) or close browser tab (Web): Stop the program.
