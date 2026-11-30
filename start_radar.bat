@echo off
cd /d "%~dp0"
set "PYTHON_EXE="
if exist "C:\Users\Dean\AppData\Local\Programs\Python\Python312\pythonw.exe" (
    set "PYTHON_EXE=C:\Users\Dean\AppData\Local\Programs\Python\Python312\pythonw.exe"
) else (
    where pythonw >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_EXE=pythonw"
    ) else (
        where python >nul 2>&1
        if not errorlevel 1 (
            set "PYTHON_EXE=python"
        )
    )
)

if "%PYTHON_EXE%"=="" (
    echo [ERROR] Python was not found on your system PATH or in AppData.
    pause
    exit /b 1
)

start "" "%PYTHON_EXE%" "%~dp0main.py"
exit
