@echo off
rem ==============================================================
rem  Flamzys: double-click this file to start the website.
rem  The first run sets everything up (about a minute).
rem  After that it just starts the site.
rem ==============================================================

cd /d "%~dp0"
title Flamzys
set PY=venv\Scripts\python.exe

rem ---- 1. Create the virtual environment (first run only) ----
if not exist "%PY%" (
    echo Creating the virtual environment...
    py -3 -m venv venv 2>nul || python -m venv venv
)
if not exist "%PY%" goto :no_python

rem ---- 2. Install Django and Pillow (first run only) ----
if not exist "venv\installed.txt" (
    echo Installing packages...
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 goto :failed
    echo Packages installed from requirements.txt> "venv\installed.txt"
)

rem ---- 3. Set up the database ----
"%PY%" manage.py migrate
if errorlevel 1 goto :failed

rem Adds the sample menu only if the menu is empty
"%PY%" manage.py seed_menu --if-empty
if errorlevel 1 goto :failed

rem Creates the admin login only if there isn't one
"%PY%" manage.py create_demo_admin
if errorlevel 1 goto :failed

rem ---- 4. Start the site ----
echo.
echo   Site:   http://127.0.0.1:8000
echo   Admin:  http://127.0.0.1:8000/admin   (admin / admin12345)
echo   To stop the site, press Ctrl+C in this window.
echo.

rem Open the browser after 3 seconds, once the server has started
start "" /b cmd /c "ping -n 4 127.0.0.1 >nul & start http://127.0.0.1:8000/"

"%PY%" manage.py runserver
exit /b 0


:no_python
echo.
echo Python was not found.
echo Install Python 3.10 or newer from https://www.python.org/downloads/
echo and tick "Add python.exe to PATH" on the first screen of the installer.
echo Then run this file again.
pause
exit /b 1

:failed
echo.
echo Something went wrong. Read the error message above, fix it, then run this file again.
echo If the packages failed to install, delete the venv folder and try again.
pause
exit /b 1
