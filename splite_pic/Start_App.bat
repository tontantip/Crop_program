@echo off
echo Starting Image Classification Tool...
echo Opening browser at http://localhost:8000...
start http://localhost:8000
cd backend
python main.py
pause
