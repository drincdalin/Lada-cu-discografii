@echo off
rem Lada cu discografii - organizeaza folderul (o singura data)
rem Nu sterge nimic: ce nu mai trebuie ajunge in _de_sters, pe care il golesti tu.
cd /d "%~dp0"
if not exist "sql" mkdir "sql"
if not exist "unelte" mkdir "unelte"
if not exist "docs" mkdir "docs"
if not exist "_de_sters\animate-originale" mkdir "_de_sters\animate-originale"
if exist "supabase-fix-prieteni.sql" move /y "supabase-fix-prieteni.sql" "_de_sters\" >nul
for %%f in (supabase*.sql) do move /y "%%f" "sql\" >nul
if exist "Publica site-ul.bat" move /y "Publica site-ul.bat" "_de_sters\" >nul
if exist "backup-pentru-github.yml" move /y "backup-pentru-github.yml" "_de_sters\" >nul
if exist "unelte\Porneste site-ul.bat" if exist "Porneste site-ul.bat" move /y "Porneste site-ul.bat" "_de_sters\" >nul
if exist "unelte\Curata folderul.bat" if exist "Curata folderul.bat" move /y "Curata folderul.bat" "_de_sters\" >nul
for %%f in ("animate\*_artwork_square*.mp4" "animate\*_animated_square*.mp4") do move /y "%%~f" "_de_sters\animate-originale\" >nul
if exist "animate\CITESTE.txt" move /y "animate\CITESTE.txt" "docs\CITESTE-coperti-animate.txt" >nul
echo.
echo Gata. SQL-urile sunt in sql\, scripturile in unelte\.
echo Ce nu mai trebuie e in _de_sters. Verifica si sterge-l tu.
echo.
pause
(goto) 2>nul & move /y "%~f0" "_de_sters\" >nul
