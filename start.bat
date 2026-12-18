@echo off
REM Double-click this file to start the bookstore and open it in your browser.
cd /d "%~dp0"
python server.py --open
if errorlevel 1 pause
