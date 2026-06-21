@echo off
title HormoziGPT Unified Processing System
color 0A

echo.
echo ========================================
echo   HORMOZI GPT PROCESSING SYSTEM
echo ========================================
echo.
echo This will start the unified processing system that handles:
echo - Whisper transcription (CPU/GPU)
echo - Speaker diarization  
echo - Resource management
echo - Progress monitoring
echo.
echo All processing happens in a single coordinated process
echo with intelligent resource management and user controls.
echo.
echo ========================================
echo.

pause

echo Starting unified processing system...
echo.

REM Set up environment paths
set PATH=%PATH%;E:\HarmoziGPT
set PYTHONPATH=%PYTHONPATH%;E:\HarmoziGPT\scripts

REM Change to project directory
cd /d "E:\HarmoziGPT"

REM Activate whisper environment and run unified processor
call "E:\HarmoziGPT\whisper_env\Scripts\activate.bat"
python unified_processor.py

echo.
echo Processing complete. Press any key to exit.
pause > nul