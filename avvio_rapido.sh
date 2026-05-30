#!/bin/bash

# ========================================
# Video Analyzer - Quick Start per Linux/Mac
# ========================================

echo ""
echo "========================================"
echo "  Video Analyzer - Avvio Rapido"
echo "========================================"
echo ""

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERRORE]${NC} Python3 non trovato!"
    echo "Installa Python3 con il package manager del tuo sistema"
    exit 1
fi

# Verifica FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}[ERRORE]${NC} FFmpeg non trovato!"
    echo ""
    echo "Installa FFmpeg:"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    exit 1
fi

echo -e "${GREEN}[OK]${NC} Python3 trovato"
echo -e "${GREEN}[OK]${NC} FFmpeg trovato"
echo ""

# Installa dipendenze
echo "Installazione dipendenze..."
pip3 install --quiet colorama tqdm 2>/dev/null || pip install --quiet colorama tqdm 2>/dev/null

echo ""
echo "========================================"
echo "  Configurazione"
echo "========================================"
echo ""

# Richiedi cartella
read -p "Inserisci percorso cartella video (es: ~/Videos): " FOLDER
FOLDER="${FOLDER/#\~/$HOME}"  # Espandi ~

if [ ! -d "$FOLDER" ]; then
    echo -e "${RED}[ERRORE]${NC} La cartella non esiste!"
    exit 1
fi

# Richiedi thread
echo ""
echo "Quanti thread usare? (raccomandato: 4-8)"
read -p "Thread (premi INVIO per default=1): " THREADS
THREADS=${THREADS:-1}

# Richiedi formati
echo ""
echo "Formati report disponibili:"
echo "  1 = Solo TXT"
echo "  2 = Solo HTML"
echo "  3 = TXT + HTML (raccomandato)"
echo "  4 = Tutti (TXT + HTML + JSON)"
echo ""
read -p "Scegli (premi INVIO per default=3): " FORMAT_CHOICE
FORMAT_CHOICE=${FORMAT_CHOICE:-3}

case $FORMAT_CHOICE in
    1) FORMAT="txt" ;;
    2) FORMAT="html" ;;
    3) FORMAT="txt,html" ;;
    4) FORMAT="txt,html,json" ;;
    *) FORMAT="txt,html" ;;
esac

echo ""
echo "========================================"
echo "  Avvio Analisi"
echo "========================================"
echo ""
echo "Cartella: $FOLDER"
echo "Thread: $THREADS"
echo "Report: $FORMAT"
echo ""
echo "L'analisi potrebbe richiedere diversi minuti..."
echo ""

# Esegui analisi
python3 analisi_video_enhanced.py -d "$FOLDER" -t "$THREADS" -f "$FORMAT"

echo ""
echo "========================================"
echo "  Analisi Completata!"
echo "========================================"
echo ""
echo "I report sono stati salvati sul Desktop."
echo ""

read -p "Premi INVIO per chiudere..."
