@echo off
rem Doppelklick: installiert alles fuer die Tiny Print Zentrale (siehe install-tinyprint.ps1)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install-tinyprint.ps1"
pause
