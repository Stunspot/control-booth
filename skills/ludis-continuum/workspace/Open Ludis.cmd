@echo off
where py >nul 2>nul
if %errorlevel% equ 0 (py -3 -B -X utf8 "%~dp0companion_entry.py" launch %*) else (python -B -X utf8 "%~dp0companion_entry.py" launch %*)
if errorlevel 1 pause
