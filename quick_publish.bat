@echo off
setlocal enabledelayedexpansion
title AI Reel Generator - Top-Level Pipeline Selector & Publisher

echo ==============================================================================
echo   AI REEL GENERATOR - FULL CONTROL PUBLISHER (YouTube Shorts + Instagram)
echo   (Supports Pipeline 1: Oggy & Diagram Reels, Pipeline 2: 3D CAD & 2.5D Motion)
echo ==============================================================================
echo.

:: 1. Activate Virtual Environment
set "PYTHON_CMD=venv\Scripts\python.exe"
if not exist "%PYTHON_CMD%" (
    set "PYTHON_CMD=python"
)

if exist "venv\Scripts\activate.bat" (
    call .\venv\Scripts\activate.bat
)

:: Preserve any CLI argument passed
set "CHOSEN_TOPIC=%~1"

:: ==============================================================================
:: TOP-LEVEL PIPELINE SELECTOR
:: ==============================================================================
echo ==============================================================================
echo   SELECT PIPELINE
echo ==============================================================================
echo   [1] Pipeline 1 - Oggy & Diagram Reels (HyperFrames, Images, Hybrid B-Roll + Oggy Overlays)
echo   [2] Pipeline 2 - Realistic 3D CAD & 2.5D Motion Graphics (Clean Modern Tech Explainers)
echo   [3] Upload Latest Video (Publish existing reel without re-generating)
echo   [4] Exit
echo.
set "TOP_CHOICE=1"
set /p "TOP_CHOICE=Select option [1-4] (default: 1): "

if "%TOP_CHOICE%"=="4" exit /b 0
if "%TOP_CHOICE%"=="3" goto UPLOAD_LATEST
if "%TOP_CHOICE%"=="2" goto PIPELINE_2
goto PIPELINE_1

:: ==============================================================================
:: PIPELINE 1: OGGY & DIAGRAM REELS
:: ==============================================================================
:PIPELINE_1
echo.
echo ==============================================================================
echo   PIPELINE 1: OGGY & DIAGRAM REELS
echo ==============================================================================
echo   [1] Quick Auto-Topic (Recommended - AI topic, 50s, Kokoro, Oggy Video 1, Auto-Upload)
echo   [2] Custom Topic Quick (50s, Kokoro TTS, Oggy Video 1, HyperFrames, Auto-Upload)
echo   [3] Manual Options (Topic, Duration 40/50/60/120s, Language, TTS, Overlay, Intro, Visuals, Upload)
echo.
set "P1_MODE=1"
set /p "P1_MODE=Select mode [1-3] (default: 1): "

if "%P1_MODE%"=="3" goto P1_MANUAL_OPTIONS
if "%P1_MODE%"=="2" goto P1_CUSTOM_TOPIC_QUICK

:: Option 1: Quick Auto-Topic
if not "!CHOSEN_TOPIC!"=="" (
    echo Using topic from command line: "!CHOSEN_TOPIC!"
) else (
    echo [INFO] AI will automatically select a fresh electronics topic.
    set "CHOSEN_TOPIC="
)
set "CHOSEN_DURATION=50"
set "CHOSEN_LANG=en"
set "CHOSEN_SPEAKER=am_adam"
set "TTS_ENGINE=kokoro"
set "OVERLAY_ASSET=oggy green screen video1.mp4"
set "USE_INTRO=no"
set "VISUAL_MODE=hyperframes"
set "UPLOAD_TARGET=both"
goto LAUNCH_PIPELINE

:P1_CUSTOM_TOPIC_QUICK
echo.
if not "!CHOSEN_TOPIC!"=="" (
    echo Using topic from command line: "!CHOSEN_TOPIC!"
) else (
    set /p "CHOSEN_TOPIC=Enter your custom topic (press Enter for AI auto-topic): "
)
set "CHOSEN_DURATION=50"
set "CHOSEN_LANG=en"
set "CHOSEN_SPEAKER=am_adam"
set "TTS_ENGINE=kokoro"
set "OVERLAY_ASSET=oggy green screen video1.mp4"
set "USE_INTRO=no"
set "VISUAL_MODE=hyperframes"
set "UPLOAD_TARGET=both"
goto LAUNCH_PIPELINE

:P1_MANUAL_OPTIONS
echo.
echo ==============================================================================
echo   PIPELINE 1: MANUAL OPTIONS CONFIGURATION
echo ==============================================================================
if not "!CHOSEN_TOPIC!"=="" (
    echo Using topic from command line: "!CHOSEN_TOPIC!"
) else (
    set /p "CHOSEN_TOPIC=Enter your custom topic (press Enter for AI auto-topic): "
)

:: Duration
echo.
echo Select Reel Duration:
echo   [1] 40 seconds  (Fast-paced Short / Viral retention)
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

:: Language
echo.
echo Select Language:
echo   [1] English (Default)
echo   [2] Telugu (తెలుగు)
echo   [3] Hindi (हिन्दी)
set "LANG_CHOICE=1"
set /p "LANG_CHOICE=Select language [1-3] (default: 1): "
if "%LANG_CHOICE%"=="2" (
    set "CHOSEN_LANG=te"
) else if "%LANG_CHOICE%"=="3" (
    set "CHOSEN_LANG=hi"
) else (
    set "CHOSEN_LANG=en"
)

:: TTS Engine
echo.
echo Select TTS Engine:
echo   [1] Kokoro TTS (Premium Educational & International - Default)
echo   [2] Supertonic (Fast English & International Neural TTS)
echo   [3] Indic Parler-TTS (Local Indian Regional Languages on GPU)
echo   [4] Gnani AI Cloud TTS (Indian Regional Languages Cloud API)
set "TTS_CHOICE=1"
set /p "TTS_CHOICE=Select TTS Engine [1-4] (default: 1): "
if "%TTS_CHOICE%"=="2" (
    set "TTS_ENGINE=supertonic"
    set "CHOSEN_SPEAKER=M1.json"
) else if "%TTS_CHOICE%"=="3" (
    set "TTS_ENGINE=indic"
    set "CHOSEN_SPEAKER=Prakash"
) else if "%TTS_CHOICE%"=="4" (
    set "TTS_ENGINE=gnani"
    set "CHOSEN_SPEAKER=male"
) else (
    set "TTS_ENGINE=kokoro"
    set "CHOSEN_SPEAKER=am_adam"
)

:: Overlay
echo.
echo Select Green Screen Overlay:
echo   [1] Video 1 (Widescreen Professor variant 1 - Default)
echo   [2] Video 2 (Widescreen Professor variant 2)
echo   [3] Cat Overlay
echo   [4] Oggy Horizontal Overlay
echo   [5] No overlay (Character hidden, pure visuals)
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

:: Intro
echo.
echo Select Intro Option:
echo   [1] Add 10s chalkboard intro animation
echo   [2] No intro (Start directly - Default)
set "INTRO_CHOICE=2"
set /p "INTRO_CHOICE=Select intro option [1-2] (default: 2): "
if "%INTRO_CHOICE%"=="1" (
    set "USE_INTRO=yes"
) else (
    set "USE_INTRO=no"
)

:: Visual Media Mode
echo.
echo Select Visual Media Mode:
echo   [1] HyperFrames + Images (Kinetic Hook & Diagrams + Scraped Images - Recommended)
echo   [2] Full HyperFrames (100%% Programmatic HTML/CSS/SVG Video)
echo   [3] Only Images (100%% Static Technical Diagrams)
echo   [4] Videos + Images (Hybrid B-Roll + Technical Diagrams)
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

:: Upload Target
echo.
echo Select Upload Target:
echo   [1] YouTube Shorts + Instagram Reels (Both - Default)
echo   [2] YouTube Shorts only
echo   [3] Instagram Reels only
echo   [4] Generate locally without uploading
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
:: PIPELINE 2: REALISTIC 3D CAD & 2.5D MOTION GRAPHICS
:: ==============================================================================
:PIPELINE_2
echo.
echo ==============================================================================
echo   PIPELINE 2: REALISTIC 3D CAD & 2.5D MOTION GRAPHICS
echo   (Clean Modern Tech Explainers without Oggy Overlays)
echo ==============================================================================
echo   [1] Motion 2.5D Interactive UI & Architecture Rig (--visuals motion_25d)
echo       Continuous 2.5D perspective stage, morphing components, animated data flows & reaction avatar
echo   [2] Blender 3D CAD Cutaway Animation (--visuals blender_3d)
echo       Headless Blender EEVEE cutaway reveal with exploded view, lighting & mechanical shaders
echo.
set "P2_RIG=1"
set /p "P2_RIG=Select 3D/2.5D visual rig [1-2] (default: 1): "
if "%P2_RIG%"=="2" (
    set "VISUAL_MODE=blender_3d"
) else (
    set "VISUAL_MODE=motion_25d"
)

:: Automatically enforce no Oggy overlay and no cartoon intro for Pipeline 2
set "OVERLAY_ASSET=None"
set "USE_INTRO=no"

:: Topic
echo.
echo ==============================================================================
echo   TOPIC SELECTION
echo ==============================================================================
if not "!CHOSEN_TOPIC!"=="" (
    echo Using topic from command line: "!CHOSEN_TOPIC!"
) else (
    set /p "CHOSEN_TOPIC=Enter your custom topic (e.g. How DNS Finds Any Website, How Transistors Work): "
)

:: Duration
echo.
echo Select Reel Duration:
echo   [1] 35-40 seconds (Fast-paced Short / Viral retention)
echo   [2] 50 seconds    (Standard Reel - Default)
echo   [3] 60 seconds    (Full 1-Minute Reel)
echo   [4] 120 seconds   (2-Minute In-Depth Educational Reel)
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

:: Language
echo.
echo Select Language:
echo   [1] English (Default)
echo   [2] Telugu (తెలుగు)
echo   [3] Hindi (हिन्दी)
set "LANG_CHOICE=1"
set /p "LANG_CHOICE=Select language [1-3] (default: 1): "
if "%LANG_CHOICE%"=="2" (
    set "CHOSEN_LANG=te"
) else if "%LANG_CHOICE%"=="3" (
    set "CHOSEN_LANG=hi"
) else (
    set "CHOSEN_LANG=en"
)

:: TTS Engine
echo.
echo Select TTS Engine:
echo   [1] Kokoro TTS (Premium Educational & International - Default)
echo   [2] Supertonic (Fast English & International Neural TTS)
echo   [3] Indic Parler-TTS (Local Indian Regional Languages on GPU)
echo   [4] Gnani AI Cloud TTS (Indian Regional Languages Cloud API)
set "TTS_CHOICE=1"
set /p "TTS_CHOICE=Select TTS Engine [1-4] (default: 1): "
if "%TTS_CHOICE%"=="2" (
    set "TTS_ENGINE=supertonic"
    set "CHOSEN_SPEAKER=M1.json"
) else if "%TTS_CHOICE%"=="3" (
    set "TTS_ENGINE=indic"
    set "CHOSEN_SPEAKER=Prakash"
) else if "%TTS_CHOICE%"=="4" (
    set "TTS_ENGINE=gnani"
    set "CHOSEN_SPEAKER=male"
) else (
    set "TTS_ENGINE=kokoro"
    set "CHOSEN_SPEAKER=am_adam"
)

:: Upload Target
echo.
echo Select Upload Target:
echo   [1] YouTube Shorts + Instagram Reels (Both - Default)
echo   [2] YouTube Shorts only
echo   [3] Instagram Reels only
echo   [4] Generate locally without uploading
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
echo   - Duration:    !CHOSEN_DURATION! seconds
echo   - Language:    !CHOSEN_LANG!
echo   - TTS Engine:  !TTS_ENGINE!
echo   - Speaker:     !CHOSEN_SPEAKER!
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

"%PYTHON_CMD%" orchestrate.py !TOPIC_PARAM! --duration !CHOSEN_DURATION! --lang "!CHOSEN_LANG!" --speaker "!CHOSEN_SPEAKER!" --llm api --tts "!TTS_ENGINE!" --overlay "!OVERLAY_ASSET!" --visuals "!VISUAL_MODE!" --upload "!UPLOAD_TARGET!" --intro "!USE_INTRO!"

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Pipeline failed with exit code %ERRORLEVEL%
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ==============================================================================
echo [SUCCESS] Reel generated and processed successfully!
echo ==============================================================================
echo.
pause
exit /b 0

:: ==============================================================================
:: OPTION 3: UPLOAD LATEST ALREADY-GENERATED VIDEO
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
pause
exit /b 0
