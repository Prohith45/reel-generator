@echo off
setlocal enabledelayedexpansion
title AI Reel Generator - Unified Full-Control Publisher

REM ============================================================================
REM   🎬 AI REEL GENERATOR - UNIFIED PIPELINE & FULL-CONTROL PUBLISHER
REM ============================================================================
REM CLI Usage:
REM   run_pipeline.bat "Why MOSFETs overheat"
REM   run_pipeline.bat "Why MOSFETs overheat" --upload youtube
REM   run_pipeline.bat "Why MOSFETs overheat" --upload instagram
REM   run_pipeline.bat "Why MOSFETs overheat" --upload none
REM   run_pipeline.bat --dry-run
REM
REM Interactive Usage:
REM   Double-click or run run_pipeline.bat with no arguments for full menu.
REM ============================================================================

set "PYTHON_CMD=venv\Scripts\python.exe"
if not exist "%PYTHON_CMD%" (
    set "PYTHON_CMD=python"
)

if exist "venv\Scripts\activate.bat" (
    call .\venv\Scripts\activate.bat
)

REM If arguments were passed via CLI, jump directly to CLI execution
if not "%~1"=="" goto CLI_MODE

:: ==============================================================================
:: INTERACTIVE MENU MODE (When launched with no arguments)
:: ==============================================================================
:MAIN_MENU
cls
echo ==============================================================================
echo   AI REEL GENERATOR - FULL CONTROL PUBLISHER
echo   (YouTube Shorts + Instagram Reels ^| HyperFrames Engine Active)
echo ==============================================================================
echo.
echo   [1] Quick Auto-Topic (Recommended - Fresh AI electronics topic, 50s, HyperFrames, Auto-Upload)
echo   [2] Custom Topic     (Enter topic, 50s, Kokoro TTS, HyperFrames + Diagrams, Auto-Upload)
echo   [3] Manual Settings  (Full control: topic, duration 40/50/60/120s, TTS, overlay, visuals, upload)
echo   [4] Upload Latest    (Skip generation - publish latest rendered reel in outputs\videos\)
echo   [5] Exit
echo.
set "MENU_CHOICE=1"
set /p "MENU_CHOICE=Select option [1-5] (default: 1): "

if "%MENU_CHOICE%"=="1" goto AUTO_TOPIC
if "%MENU_CHOICE%"=="2" goto CUSTOM_TOPIC
if "%MENU_CHOICE%"=="3" goto MANUAL_SETTINGS
if "%MENU_CHOICE%"=="4" goto UPLOAD_LATEST
if "%MENU_CHOICE%"=="5" exit /b 0
goto AUTO_TOPIC

:: ==============================================================================
:: OPTION 1: QUICK AUTO-TOPIC (Recommended)
:: ==============================================================================
:AUTO_TOPIC
echo.
echo ==============================================================================
echo   QUICK AUTO-TOPIC MODE (AI TopicPlanner + HyperFrames + Auto-Upload)
echo ==============================================================================
echo [INFO] AI will select a fresh, unrepeated topic from the electronics niche.
set "CHOSEN_TOPIC="
set "CHOSEN_DURATION=50"
set "TTS_ENGINE=kokoro"
set "OVERLAY_ASSET=oggy green screen video1.mp4"
set "USE_INTRO=no"
set "VISUAL_MODE=hyperframes"
set "UPLOAD_TARGET=both"
goto LAUNCH_PIPELINE

:: ==============================================================================
:: OPTION 2: CUSTOM TOPIC
:: ==============================================================================
:CUSTOM_TOPIC
echo.
echo ==============================================================================
echo   CUSTOM TOPIC MODE (50s, HyperFrames, Auto-Upload)
echo ==============================================================================
set "CHOSEN_TOPIC="
set /p "CHOSEN_TOPIC=Enter your custom topic (press Enter for AI auto-topic): "
if "!CHOSEN_TOPIC!"=="" (
    echo [INFO] No topic entered. AI will select a fresh electronics topic.
)
set "CHOSEN_DURATION=50"
set "TTS_ENGINE=kokoro"
set "OVERLAY_ASSET=oggy green screen video1.mp4"
set "USE_INTRO=no"
set "VISUAL_MODE=hyperframes"
set "UPLOAD_TARGET=both"
goto LAUNCH_PIPELINE

:: ==============================================================================
:: OPTION 3: MANUAL SETTINGS (Full Control)
:: ==============================================================================
:MANUAL_SETTINGS
echo.
echo ==============================================================================
echo   MANUAL SETTINGS / FULL CONFIGURATION
echo ==============================================================================

:: Step A: Topic
set "CHOSEN_TOPIC="
set /p "CHOSEN_TOPIC=Enter custom topic (press Enter for AI auto-topic): "

:: Step B: Duration
echo.
echo ── Reel Duration ─────────────────────────────────────────────────────────
echo   [1] 40 seconds  (Fast-paced Short / High retention)
echo   [2] 50 seconds  (Standard Reel - Default)
echo   [3] 60 seconds  (Full 1-Minute Reel)
echo   [4] 120 seconds (2-Minute In-Depth Educational Reel)
echo   [5] Custom duration in seconds
set "DUR_CHOICE=2"
set /p "DUR_CHOICE=Select duration [1-5] (default: 2): "

if "%DUR_CHOICE%"=="1" (
    set "CHOSEN_DURATION=40"
) else if "%DUR_CHOICE%"=="3" (
    set "CHOSEN_DURATION=60"
) else if "%DUR_CHOICE%"=="4" (
    set "CHOSEN_DURATION=120"
) else if "%DUR_CHOICE%"=="5" (
    set /p "CHOSEN_DURATION=Enter custom duration in seconds: "
    if "!CHOSEN_DURATION!"=="" set "CHOSEN_DURATION=50"
) else (
    set "CHOSEN_DURATION=50"
)

:: Step C: TTS Engine
echo.
echo ── Voice / TTS Engine ─────────────────────────────────────────────────────
echo   [1] Kokoro TTS (Premium Educational ^& International - Default)
echo   [2] Supertonic (Fast English ^& International Neural TTS)
echo   [3] Indic TTS  (Local Indian Regional Languages)
set "TTS_CHOICE=1"
set /p "TTS_CHOICE=Select TTS Engine [1-3] (default: 1): "
if "%TTS_CHOICE%"=="2" (
    set "TTS_ENGINE=supertonic"
) else if "%TTS_CHOICE%"=="3" (
    set "TTS_ENGINE=indic"
) else (
    set "TTS_ENGINE=kokoro"
)

:: Step D: Green Screen Overlay
echo.
echo ── Green Screen Character Overlay ─────────────────────────────────────────
echo   [1] Oggy Video 1 (Widescreen Professor variant 1 - Default)
echo   [2] Oggy Video 2 (Widescreen Professor variant 2)
echo   [3] Cat Overlay
echo   [4] Oggy Horizontal Overlay
echo   [5] No overlay   (Pure visuals, character hidden)
set "OVERLAY_CHOICE=1"
set /p "OVERLAY_CHOICE=Select Overlay [1-5] (default: 1): "
if "%OVERLAY_CHOICE%"=="2" (
    set "OVERLAY_ASSET=oggy green screen video2.mp4"
) else if "%OVERLAY_CHOICE%"=="3" (
    set "OVERLAY_ASSET=cat.mp4"
) else if "%OVERLAY_CHOICE%"=="4" (
    set "OVERLAY_ASSET=oggy horizontal.mp4"
) else if "%OVERLAY_CHOICE%"=="5" (
    set "OVERLAY_ASSET=None"
) else (
    set "OVERLAY_ASSET=oggy green screen video1.mp4"
)

:: Step E: Chalkboard Intro
echo.
echo ── Chalkboard Intro Animation ─────────────────────────────────────────────
echo   [1] Add 10s chalkboard intro animation
echo   [2] No intro (Start directly - Default)
set "INTRO_CHOICE=2"
set /p "INTRO_CHOICE=Select intro option [1-2] (default: 2): "
if "%INTRO_CHOICE%"=="1" (
    set "USE_INTRO=yes"
) else (
    set "USE_INTRO=no"
)

:: Step F: Visual Media Mode
echo.
echo ── Visual Media Mode ──────────────────────────────────────────────────────
echo   [1] HyperFrames + Images (Kinetic Hook ^& Animated Diagrams + Images - Recommended)
echo   [2] Full HyperFrames     (100%% Programmatic HTML/CSS/SVG Video)
echo   [3] Only Images          (100%% Static Technical Diagrams)
echo   [4] Videos + Images      (Hybrid B-Roll + Technical Diagrams)
set "VISUAL_CHOICE=1"
set /p "VISUAL_CHOICE=Select visual mode [1-4] (default: 1): "
if "%VISUAL_CHOICE%"=="2" (
    set "VISUAL_MODE=hyperframes_full"
) else if "%VISUAL_CHOICE%"=="3" (
    set "VISUAL_MODE=images"
) else if "%VISUAL_CHOICE%"=="4" (
    set "VISUAL_MODE=hybrid"
) else (
    set "VISUAL_MODE=hyperframes"
)

:: Step G: Upload Target
echo.
echo ── Upload Target ──────────────────────────────────────────────────────────
echo   [1] YouTube Shorts + Instagram Reels (Both - Default)
echo   [2] YouTube Shorts only
echo   [3] Instagram Reels only
echo   [4] Generate locally without uploading (None)
set "UPLOAD_CHOICE=1"
set /p "UPLOAD_CHOICE=Select upload target [1-4] (default: 1): "
if "%UPLOAD_CHOICE%"=="2" (
    set "UPLOAD_TARGET=youtube"
) else if "%UPLOAD_CHOICE%"=="3" (
    set "UPLOAD_TARGET=instagram"
) else if "%UPLOAD_CHOICE%"=="4" (
    set "UPLOAD_TARGET=none"
) else (
    set "UPLOAD_TARGET=both"
)

goto LAUNCH_PIPELINE

:: ==============================================================================
:: LAUNCH ORCHESTRATOR
:: ==============================================================================
:LAUNCH_PIPELINE
echo.
echo ==============================================================================
if "!CHOSEN_TOPIC!"=="" (
    echo [LAUNCHING] AI Reel Generator with Auto-Topic Planner...
) else (
    echo [LAUNCHING] AI Reel Generator for topic: "!CHOSEN_TOPIC!"
)
echo   - Duration:    !CHOSEN_DURATION!s
echo   - TTS Engine:  !TTS_ENGINE!
echo   - Overlay:     !OVERLAY_ASSET!
echo   - Intro:       !USE_INTRO!
echo   - Visuals:     !VISUAL_MODE!
echo   - Upload:      !UPLOAD_TARGET!
echo ==============================================================================
echo.

if not "!CHOSEN_TOPIC!"=="" (
    set TOPIC_PARAM=--topic "!CHOSEN_TOPIC!"
) else (
    set TOPIC_PARAM=
)

"%PYTHON_CMD%" orchestrate.py !TOPIC_PARAM! --duration !CHOSEN_DURATION! --llm api --tts "!TTS_ENGINE!" --overlay "!OVERLAY_ASSET!" --visuals "!VISUAL_MODE!" --upload "!UPLOAD_TARGET!" --intro "!USE_INTRO!"

set PIPELINE_EXIT=%ERRORLEVEL%
if %PIPELINE_EXIT% NEQ 0 (
    echo.
    echo [FATAL] Pipeline failed with exit code %PIPELINE_EXIT%.
    echo.
    pause
    exit /b %PIPELINE_EXIT%
)

echo.
echo ==============================================================================
echo [SUCCESS] Reel generated and uploaded successfully!
echo ==============================================================================
echo.
pause
exit /b 0

:: ==============================================================================
:: OPTION 4: UPLOAD LATEST ALREADY-GENERATED VIDEO
:: ==============================================================================
:UPLOAD_LATEST
echo.
echo ==============================================================================
echo [SCANNING] Finding latest generated video in outputs\videos\...
echo ==============================================================================

set "LATEST_VIDEO="
for /f "delims=" %%F in ('dir /b /a:-d /o:-d outputs\videos\*.mp4 2^>nul') do (
    set "LATEST_VIDEO=outputs\videos\%%F"
    goto FOUND_VIDEO
)

if not defined LATEST_VIDEO (
    echo [ERROR] No .mp4 files found in outputs\videos\
    echo.
    pause
    exit /b 1
)

:FOUND_VIDEO
echo Found latest video: !LATEST_VIDEO!
echo.
echo Select upload destination:
echo   [1] YouTube Shorts + Instagram Reels (Both - Default)
echo   [2] YouTube Shorts only
echo   [3] Instagram Reels only
echo.
set "UL_CHOICE=1"
set /p "UL_CHOICE=Select target [1-3] (default: 1): "

if "%UL_CHOICE%"=="2" goto UPLOAD_YT_ONLY
if "%UL_CHOICE%"=="3" goto UPLOAD_IG_ONLY

:UPLOAD_BOTH
echo.
echo [1/2] Uploading to YouTube Shorts...
"%PYTHON_CMD%" youtube_uploader.py --video "!LATEST_VIDEO!"
echo.
echo [2/2] Uploading to Instagram Reels...
"%PYTHON_CMD%" instagram_uploader.py --video "!LATEST_VIDEO!"
goto UPLOAD_DONE

:UPLOAD_YT_ONLY
echo.
echo Uploading to YouTube Shorts...
"%PYTHON_CMD%" youtube_uploader.py --video "!LATEST_VIDEO!"
goto UPLOAD_DONE

:UPLOAD_IG_ONLY
echo.
echo Uploading to Instagram Reels...
"%PYTHON_CMD%" instagram_uploader.py --video "!LATEST_VIDEO!"
goto UPLOAD_DONE

:UPLOAD_DONE
echo.
echo ==============================================================================
echo [COMPLETE] Upload finished!
echo ==============================================================================
echo.
pause
exit /b 0

:: ==============================================================================
:: CLI MODE (When arguments were passed via command line)
:: ==============================================================================
:CLI_MODE
set FIRST=%~1
if "%FIRST:~0,2%"=="--" (
    REM First arg is a flag (e.g. --dry-run, --upload youtube)
    "%PYTHON_CMD%" orchestrate.py --visuals hyperframes --llm api %*
) else (
    REM First arg is a topic string
    "%PYTHON_CMD%" orchestrate.py --topic "%~1" --visuals hyperframes --llm api %2 %3 %4 %5 %6 %7 %8 %9
)

set PIPELINE_EXIT=%ERRORLEVEL%
if %PIPELINE_EXIT% NEQ 0 (
    echo.
    echo [FATAL] Pipeline failed with exit code %PIPELINE_EXIT%.
    exit /b %PIPELINE_EXIT%
)

echo.
echo [SUCCESS] Pipeline execution completed successfully.
exit /b 0
