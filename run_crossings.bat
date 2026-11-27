@echo off
REM Directly activate the specified conda env
call "C:\Users\kyler\miniconda3\Scripts\activate.bat" oil-data-pipeline

REM Go to whatever folder this .bat lives in (prod/test)
cd /d "%~dp0"

REM run the python script (no using the activated env)
python "%~dp0src/load_crossings.py"

REM Exit with the same error code as the Python script
exit /b %errorlevel%