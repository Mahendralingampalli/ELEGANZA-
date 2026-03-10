@echo off
echo Starting Backend Server...
cd server
pip install -r requirements.txt
python app.py
pause
