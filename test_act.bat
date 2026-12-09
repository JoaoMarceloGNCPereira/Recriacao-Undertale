@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run.ps1" -EntryPoint scripts/act_console.py
if errorlevel 1 pause
