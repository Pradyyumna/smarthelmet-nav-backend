@echo off
start "SmartHelmet Backend" cmd /k "%~dp0run_backend.bat"
start "SmartHelmet Frontend" cmd /k "%~dp0run_frontend.bat"

