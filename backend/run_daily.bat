
@echo off
cd /d "D:\Placement Prep\TokenTrail\backend"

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
