@echo off
REM ========================================
REM Video Analyzer - Quick Start per Windows
REM ========================================

echo.
echo ========================================
echo   Video Analyzer - Avvio Rapido
echo ========================================
echo.

REM Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] Python non trovato!
    echo Installa Python da: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Verifica FFmpeg
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo [ERRORE] FFmpeg non trovato!
    echo Installa FFmpeg e aggiungilo al PATH
    echo Download: https://ffmpeg.org/download.html
    pause
    exit /b 1
)

echo [OK] Python trovato
echo [OK] FFmpeg trovato
echo.

REM Installa dipendenze
echo Installazione dipendenze...
pip install --quiet colorama tqdm

echo.
echo ========================================
echo   Configurazione
echo ========================================
echo.

REM Richiedi cartella da analizzare
set /p FOLDER="Inserisci percorso cartella video (es: D:\HERCAI): "

if not exist "%FOLDER%" (
    echo [ERRORE] La cartella non esiste!
    pause
    exit /b 1
)

REM Richiedi thread
echo.
echo Quanti thread usare? (raccomandato: 4-8)
set /p THREADS="Thread (premi INVIO per default=1): "
if "%THREADS%"=="" set THREADS=1

REM Richiedi formati
echo.
echo Formati report disponibili:
echo   1 = Solo TXT
echo   2 = Solo HTML
echo   3 = TXT + HTML (raccomandato)
echo   4 = Tutti (TXT + HTML + JSON)
echo.
set /p FORMAT_CHOICE="Scegli (premi INVIO per default=3): "
if "%FORMAT_CHOICE%"=="" set FORMAT_CHOICE=3

if "%FORMAT_CHOICE%"=="1" set FORMAT=txt
if "%FORMAT_CHOICE%"=="2" set FORMAT=html
if "%FORMAT_CHOICE%"=="3" set FORMAT=txt,html
if "%FORMAT_CHOICE%"=="4" set FORMAT=txt,html,json

echo.
echo ========================================
echo   Avvio Analisi
echo ========================================
echo.
echo Cartella: %FOLDER%
echo Thread: %THREADS%
echo Report: %FORMAT%
echo.
echo L'analisi potrebbe richiedere diversi minuti...
echo.

REM Esegui analisi
python analisi_video_enhanced.py -d "%FOLDER%" -t %THREADS% -f %FORMAT%

echo.
echo ========================================
echo   Analisi Completata!
echo ========================================
echo.
echo I report sono stati salvati sul Desktop.
echo.

pause
