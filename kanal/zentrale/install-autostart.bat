@echo off
rem Tiny Print Zentrale: legt C:\TinyPrint\start-zentrale.bat an und traegt sie in den Autostart ein.
rem Einmal doppelklicken (aus dem geklonten Repo heraus). Rueckgaengig: siehe Ende.
setlocal
for %%I in ("%~dp0..\..") do set "REPO=%%~fI"
if not exist "%REPO%\kanal\zentrale\bridge.mjs" (echo Repo nicht gefunden: %REPO% & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js fehlt: https://nodejs.org installieren & pause & exit /b 1)
where claude >nul 2>nul || echo Hinweis: "claude" nicht gefunden. Ohne Claude Code laeuft die Zentrale, aber "An Claude senden" nicht.
if not exist "C:\TinyPrint" mkdir "C:\TinyPrint"
> "C:\TinyPrint\start-zentrale.bat" (
  echo @echo off
  echo rem Startet die Tiny Print Zentrale ^(Repo: %REPO%^)
  echo cd /d "%REPO%"
  echo git pull --ff-only
  echo start "Tiny Print Zentrale" /min node kanal\zentrale\bridge.mjs
  echo timeout /t 3 /nobreak ^>nul
  echo start "" http://localhost:4747
)
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
> "%STARTUP%\TinyPrint-Zentrale.bat" (
  echo @echo off
  echo call "C:\TinyPrint\start-zentrale.bat"
)
echo.
echo Fertig:
echo   C:\TinyPrint\start-zentrale.bat  ^(Zentrale starten^)
echo   Autostart: %STARTUP%\TinyPrint-Zentrale.bat
echo Entfernen: diese Datei im Autostart-Ordner loeschen ^(Win+R, shell:startup^).
echo.
call "C:\TinyPrint\start-zentrale.bat"
