@echo off
rem Lada cu discografii - curatenie
rem Muta in folderul _de_sters tot ce nu mai trebuie site-ului.
rem Nu sterge nimic definitiv. Dupa ce verifici, stergi tu folderul _de_sters.
cd /d "%~dp0.."
if not exist "_de_sters" mkdir "_de_sters"
if not exist "_de_sters\animate-originale" mkdir "_de_sters\animate-originale"
for %%f in (lada-spotify-*.json lada-test.json) do if exist "%%f" move /y "%%f" "_de_sters\" >nul
if exist "_raw" move /y "_raw" "_de_sters\_raw" >nul
for %%f in ("animate\*_animated_square_*.mp4" "animate\*_artwork_square*.mp4") do move /y "%%~f" "_de_sters\animate-originale\" >nul
echo.
echo Gata. Tot ce nu mai trebuie e in folderul _de_sters.
echo Daca site-ul merge bine, poti sterge folderul _de_sters.
echo.
pause
