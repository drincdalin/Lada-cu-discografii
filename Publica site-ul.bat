@echo off
title Publica Lada cu discografii
rem Publica Lada cu discografii pe Vercel (prima data te logheaza si te intreaba cateva lucruri).
cd /d "%~dp0"
echo Folder: %CD%
echo.
call npx.cmd --yes vercel@latest whoami >nul 2>&1
if errorlevel 1 (
  echo Nu esti logat in Vercel. Se deschide browserul ca sa te loghezi...
  echo.
  call npx.cmd --yes vercel@latest login
  echo.
)
call npx.cmd --yes vercel@latest --prod
echo.
echo ------------------------------------------------------------
echo Gata. Daca vezi o eroare mai sus, fa-i o poza si trimite-o.
echo ------------------------------------------------------------
pause
