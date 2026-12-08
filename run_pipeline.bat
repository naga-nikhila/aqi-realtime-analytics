@echo off
cd /d "C:\Users\Pesala Ajay Kumar\Documents\aqi-realtime-analytics"
"venv\Scripts\python.exe" -m src.main >> logs\pipeline.log 2>&1