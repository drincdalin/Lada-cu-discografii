@echo off
rem Lada cu discografii - curatenie: arata ce nu mai foloseste site-ul si sterge doar daca confirmi.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripturi\curatenie.ps1"
echo.
pause
