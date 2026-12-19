
@echo off
cd /d "E:\TokenTrail\backend"

if not exist "E:\TokenTrail\backend\.venv\Scripts\activate.bat" (
    echo Missing virtual environment: E:\TokenTrail\backend\.venv
    exit /b 1
)

call ".venv\Scripts\activate.bat"

echo Starting TokenTrail daily pipeline...

echo.
echo Step 1: Refreshing articles...
python -m app.automation.ingest

if errorlevel 1 (
    echo Article ingestion failed. Stopping pipeline.
    exit /b 1
)

echo.
echo Step 2: Generating snippets...
python -m app.automation.generate_snippets

echo.
echo TokenTrail pipeline finished.
