@echo off
rem Starts the table. Open the address it prints, on this PC or on a phone on the same wifi.
cd /d "%~dp0"
python -m server.app
pause
