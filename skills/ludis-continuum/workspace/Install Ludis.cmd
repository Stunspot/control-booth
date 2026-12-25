@echo off
where py >nul 2>nul
if %errorlevel% equ 0 (py -3 -B -X utf8 "%~dp0companion_entry.py" install) else (python -B -X utf8 "%~dp0companion_entry.py" install)
if errorlevel 1 (echo Install Python 3.10 or newer if Python was not found. Your campaign has not been changed.) else (echo Ludis Campaign Table is ready on your desktop. Keep this product folder in place.)
pause
