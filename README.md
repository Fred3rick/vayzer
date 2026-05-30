# 🎬 Video Analyzer - Analizzatore Avanzato Video

Script Python avanzato per analizzare file video e rilevare errori/corruzione usando FFmpeg.

## ✨ Caratteristiche Principali

### Rispetto alla versione originale:
- ✅ **Argomenti da linea di comando** - Non più percorsi hardcoded
- ✅ **Multithreading** - Analisi parallela fino a N thread
- ✅ **Barra di progresso** - Visualizzazione in tempo reale
- ✅ **Gestione errori robusta** - Timeout, permessi, eccezioni
- ✅ **Report multipli** - TXT, HTML interattivo, JSON
- ✅ **Statistiche avanzate** - Percentuali, dimensioni formattate
- ✅ **Ricerca e filtri** - Nel report HTML
- ✅ **Cross-platform** - Windows, Linux, macOS

## 📋 Requisiti

### Obbligatori
- Python 3.7+
- FFmpeg (nel PATH di sistema)

### Librerie Python
```bash
# Obbligatorie (funziona anche senza, ma con funzionalità ridotte)
pip install colorama  # Per colori in console
pip install tqdm      # Per barra di progresso
```

## 🚀 Installazione

### 1. Installa FFmpeg

**Windows:**
- Scarica da [ffmpeg.org](https://ffmpeg.org/download.html)
- Aggiungi la cartella `bin` al PATH

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### 2. Installa dipendenze Python
```bash
pip install colorama tqdm
```

### 3. Scarica lo script
Salva `analisi_video_enhanced.py` in una cartella a tua scelta.

## 💡 Utilizzo

### Esempi Base

**Analisi semplice:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl"
```

**Con 4 thread paralleli (più veloce):**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -t 4
```

**Output verbose (mostra ogni file in tempo reale):**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -v
```

**Specifica cartella output personalizzata:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -o "C:\Report"
```

### Formati Report

**Solo report TXT:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -f txt
```

**Report HTML + JSON:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -f html,json
```

**Tutti i formati:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -f txt,html,json
```

### Combinazioni Avanzate

**Analisi veloce con report completo:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -t 8 -f txt,html,json
```

**Analisi dettagliata per debugging:**
```bash
python analisi_video_enhanced.py -d "D:\Supergirl" -v -f txt,html
```

## 📊 Report Generati

### 1. Report TXT
- Statistiche complete
- Elenco dettagliato errori
- Lista completa file
- Facile da leggere e condividere

### 2. Report HTML
- **Interattivo** con ricerca e filtri
- Statistiche visuali con card
- Design responsive e moderno
- Filtra per: Tutti, OK, Errori, Problematici
- Ricerca in tempo reale per nome file

### 3. Report JSON
- Formato strutturato per parsing
- Include metadati timestamp
- Utile per integrazioni con altri tool
- Statistiche complete

## 🎯 Opzioni Disponibili

```
-d, --directory    Cartella da analizzare (OBBLIGATORIO)
-o, --output       Cartella per salvare i report (default: Desktop)
-t, --threads      Numero di thread paralleli (default: 1)
-f, --format       Formati report: txt,html,json (default: txt,html)
-v, --verbose      Output dettagliato durante analisi
--version          Mostra versione
-h, --help         Mostra aiuto
```

## 📈 Performance

### Tempi stimati (1000 video, ~100GB):
- **1 thread**: ~30-45 minuti
- **4 threads**: ~10-15 minuti  
- **8 threads**: ~6-8 minuti

*I tempi variano in base a CPU, disco e dimensioni video*

## 🔍 Estensioni Supportate

`.mp4`, `.avi`, `.mkv`, `.mov`, `.wmv`, `.flv`, `.webm`, `.m4v`, `.mpg`, `.mpeg`, `.3gp`, `.ts`

## ⚙️ Come Funziona

1. **Scansione ricorsiva** della cartella specificata
2. **Trova tutti i video** con estensioni supportate
3. **Analizza con FFmpeg** usando il comando `ffmpeg -v error -i file -f null -`
4. **Rileva errori** di formato, corruzione, codec
5. **Genera statistiche** e report
6. **Salva risultati** nei formati richiesti

## 🐛 Risoluzione Problemi

### "FFmpeg non trovato"
- Verifica installazione: `ffmpeg -version`
- Aggiungi FFmpeg al PATH di sistema

### "Permission denied"
- Esegui con permessi adeguati
- Controlla permessi cartella

### Report non generato
- Verifica permessi sulla cartella Desktop
- Usa `-o` per specificare altra cartella

### Analisi lenta
- Aumenta threads con `-t 4` o `-t 8`
- Verifica velocità disco
- Alcuni video richiedono più tempo (corrotti/grandi)

## 📝 Confronto con Versione Originale

| Caratteristica | Originale | Enhanced |
|----------------|-----------|----------|
| Percorso fisso | ✅ | ❌ (argomenti) |
| Multithreading | ❌ | ✅ |
| Barra progresso | ❌ | ✅ |
| Report HTML | ❌ | ✅ |
| Report JSON | ❌ | ✅ |
| Gestione errori | Base | Avanzata |
| Statistiche | Base | Complete |
| Timeout | ❌ | ✅ (5 min) |
| Ricerca/Filtri | ❌ | ✅ (HTML) |
| Cross-platform | ✅ | ✅ |

## 🎨 Screenshot Report HTML

Il report HTML include:
- 📊 Dashboard statistiche con card colorate
- 🔍 Ricerca in tempo reale
- 🎚️ Filtri: Tutti / Solo OK / Solo Errori / Problematici
- 📱 Design responsive
- 🎨 Gradiente moderno
- ⚡ Interattività JavaScript

## 📞 Supporto

Per problemi o domande:
1. Verifica di avere FFmpeg installato
2. Controlla i permessi delle cartelle
3. Usa `-v` per output dettagliato
4. Controlla log errori nel report TXT

## 📄 Licenza

Script fornito "as-is" per uso personale e professionale.

## 🚀 Roadmap Future

- [ ] Estrazione metadati video (codec, bitrate, risoluzione)
- [ ] Confronto con backup/duplicati
- [ ] Riparazione automatica errori minori
- [ ] Dashboard web in tempo reale
- [ ] Notifiche email al completamento
- [ ] Integrazione cloud storage

---

**Versione:** 2.0  
**Autore:** Federico Giurdanella  
**Data:** Febbraio 2026
