@echo off
rem Windows: startet die Zentrale ohne Autostart (fuer Autostart: install-autostart.bat)
cd /d "%~dp0\..\.."
git pull --ff-only
start "Tiny Print Zentrale" /min node kanal\zentrale\bridge.mjs
timeout /t 3 /nobreak >nul
start "" http://localhost:4747
