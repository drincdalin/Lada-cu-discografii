@echo off
rem Sterge din date\ fisierele vechi pe care site-ul nu le mai foloseste.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripturi\curata_date.ps1"
pause
