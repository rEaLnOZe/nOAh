@echo off
rem Windows: Doppelklick startet die Zentrale mit Verbindung zu Claude Code
cd /d "%~dp0\..\.."
start "" http://localhost:4747
node kanal\zentrale\bridge.mjs
