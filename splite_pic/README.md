# Web-based Image Classification Tool

A modern, high-performance tool for classifying images into 'Clean' and 'Noise' categories.

## Features
- **Real-time Classification**: Move and rename images with a single click or keypress.
- **Modern UI**: Dark theme, responsive design, and smooth animations.
- **Interactive Image Viewer**: Zoom and pan capabilities for detailed inspection.
- **Keyboard Shortcuts**:
  - `1`: Classify as **Clean** (adds `_01` suffix).
  - `2`: Classify as **Noise** (adds `_02` suffix).
  - `Arrow Left/Right`: Navigate through images.
  - `Ctrl + Z`: Undo last classification.
- **Configurable**: Set source and destination folders via the UI.
- **Statistics**: Track your progress with real-time counters.
- **Export**: Download classification reports in CSV format.

## Setup & Running

### Prerequisites
- Python 3.12+
- Node.js (only for development/building)

### Installation
1. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

### Running the App
Run the backend server:
```bash
python backend/main.py
```
The app will be available at [http://localhost:8000](http://localhost:8000).

## Tech Stack
- **Backend**: FastAPI (Python)
- **Frontend**: React + TypeScript + Tailwind CSS
- **Icons**: Lucide React
- **Build Tool**: Vite
