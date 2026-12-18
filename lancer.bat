@echo off
setlocal
cd /d "%~dp0"
title Vanilla Card Tracker
set "PYTHONPATH=%~dp0src"

where py >nul 2>nul
if errorlevel 1 (
  echo Python n'a pas ete trouve. Installe Python 3.11+ depuis python.org,
  echo en cochant "Add python.exe to PATH", puis relance ce fichier.
  pause
  exit /b 1
)

pyw -m vanilla_card_tracker.ui
if errorlevel 1 py -m vanilla_card_tracker.ui
exit /b 0
