@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run.ps1" -EntryPoint test_act.py
if errorlevel 1 pause
