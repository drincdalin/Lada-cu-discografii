@echo off
rem Porneste Lada cu discografii pe http://127.0.0.1:5500/
cd /d "%~dp0.."
start "" "http://127.0.0.1:5500/"
npx.cmd http-server -p 5500 -c-1
