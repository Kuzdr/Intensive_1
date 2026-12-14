@echo off
chcp 65001 >nul
cd /d "%~dp0\.."
python -X utf8 tools\check_brajnik.py --cdp --save --notify
echo.
echo Готово. Окно выше можно закрыть.
pause
