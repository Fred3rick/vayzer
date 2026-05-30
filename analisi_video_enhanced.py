#!/usr/bin/env python3
"""
Video Analyzer - Analizzatore avanzato di file video con FFmpeg
Rileva corruzione, errori e problemi nei file video
"""

import subprocess
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple, Dict
import json

try:
    from colorama import init, Fore, Style
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    print("⚠️  Colorama non disponibile. Installare con: pip install colorama")

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    print("⚠️  tqdm non disponibile. Installare con: pip install tqdm")


class VideoAnalyzer:
    """Analizzatore di file video con FFmpeg"""
    
    # Estensioni video supportate
    VIDEO_EXTENSIONS = ('.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', 
                       '.webm', '.m4v', '.mpg', '.mpeg', '.3gp', '.ts')
    
    def __init__(self, directory: str, output_dir: str = None, 
                 threads: int = 1, verbose: bool = False):
        """
        Inizializza l'analizzatore
        
        Args:
            directory: Cartella da scansionare
            output_dir: Cartella per i report (default: Desktop)
            threads: Numero di thread per analisi parallela
            verbose: Mostra output dettagliato
        """
        self.directory = Path(directory)
        self.output_dir = Path(output_dir) if output_dir else Path.home() / "Desktop"
        self.threads = max(1, threads)
        self.verbose = verbose
        
        # Statistiche
        self.stats = {
            'totali': 0,
            'ok': 0,
            'errori': 0,
            'inaccessibili': 0,
            'peso_totale_bytes': 0
        }
        
        # Risultati
        self.risultati = []
        
        # Verifica directory
        if not self.directory.exists():
            raise ValueError(f"❌ La cartella {self.directory} non esiste!")
        
        # Crea cartella output se non esiste
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Verifica FFmpeg
        if not self._check_ffmpeg():
            raise RuntimeError("❌ FFmpeg non trovato! Installarlo e aggiungerlo al PATH.")
    
    def _check_ffmpeg(self) -> bool:
        """Verifica se FFmpeg è disponibile"""
        try:
            subprocess.run(['ffmpeg', '-version'], 
                         stdout=subprocess.DEVNULL, 
                         stderr=subprocess.DEVNULL,
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False
    
    def _get_video_files(self) -> List[Path]:
        """Trova tutti i file video nella cartella"""
        video_files = []
        
        print(f"🔍 Scansione cartella: {self.directory}")
        
        for ext in self.VIDEO_EXTENSIONS:
            video_files.extend(self.directory.rglob(f"*{ext}"))
            video_files.extend(self.directory.rglob(f"*{ext.upper()}"))
        
        # Rimuovi duplicati
        video_files = list(set(video_files))
        
        return sorted(video_files)
    
    def _analyze_single_video(self, video_path: Path) -> Dict:
        """
        Analizza un singolo video con FFmpeg
        
        Returns:
            Dict con risultati dell'analisi
        """
        risultato = {
            'path': str(video_path),
            'nome': video_path.name,
            'dimensione_bytes': 0,
            'status': 'unknown',
            'errori': '',
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            # Ottieni dimensione file
            risultato['dimensione_bytes'] = video_path.stat().st_size
            
            if self.verbose:
                print(f"🔍 Controllo: {video_path.name}")
            
            # Comando FFmpeg per verificare integrità
            comando = [
                'ffmpeg',
                '-v', 'error',
                '-i', str(video_path),
                '-f', 'null',
                '-'
            ]
            
            processo = subprocess.run(
                comando,
                stderr=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                text=True,
                timeout=300  # Timeout 5 minuti
            )
            
            output = processo.stderr.strip()
            
            if output:
                risultato['status'] = 'errore'
                risultato['errori'] = output
                self.stats['errori'] += 1
            else:
                risultato['status'] = 'ok'
                self.stats['ok'] += 1
            
            self.stats['peso_totale_bytes'] += risultato['dimensione_bytes']
            
        except subprocess.TimeoutExpired:
            risultato['status'] = 'timeout'
            risultato['errori'] = 'Timeout durante l\'analisi (>5 minuti)'
            self.stats['errori'] += 1
            
        except PermissionError:
            risultato['status'] = 'inaccessibile'
            risultato['errori'] = 'Permessi insufficienti per leggere il file'
            self.stats['inaccessibili'] += 1
            
        except Exception as e:
            risultato['status'] = 'errore'
            risultato['errori'] = f'Errore imprevisto: {str(e)}'
            self.stats['errori'] += 1
        
        return risultato
    
    def analyze(self) -> List[Dict]:
        """
        Esegue l'analisi di tutti i video
        
        Returns:
            Lista di risultati
        """
        video_files = self._get_video_files()
        self.stats['totali'] = len(video_files)
        
        if self.stats['totali'] == 0:
            print("⚠️  Nessun file video trovato!")
            return []
        
        print(f"📊 Trovati {self.stats['totali']} file video")
        print(f"⚙️  Analisi con {self.threads} thread\n")
        
        # Analisi con o senza barra di progresso
        if TQDM_AVAILABLE and not self.verbose:
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = {executor.submit(self._analyze_single_video, vf): vf 
                          for vf in video_files}
                
                with tqdm(total=len(video_files), desc="Analisi", unit="video") as pbar:
                    for future in as_completed(futures):
                        risultato = future.result()
                        self.risultati.append(risultato)
                        pbar.update(1)
        else:
            # Senza barra di progresso
            with ThreadPoolExecutor(max_workers=self.threads) as executor:
                futures = [executor.submit(self._analyze_single_video, vf) 
                          for vf in video_files]
                
                for future in as_completed(futures):
                    risultato = future.result()
                    self.risultati.append(risultato)
        
        return self.risultati
    
    def _format_bytes(self, bytes_value: int) -> str:
        """Formatta i byte in formato leggibile"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"
    
    def print_results(self):
        """Stampa i risultati a console"""
        print("\n" + "="*70)
        print("📋 RISULTATI ANALISI")
        print("="*70 + "\n")
        
        # Ordina per status (errori prima)
        risultati_ordinati = sorted(self.risultati, 
                                   key=lambda x: (x['status'] != 'errore', x['nome']))
        
        for r in risultati_ordinati:
            simbolo = {
                'ok': '✅',
                'errore': '❌',
                'timeout': '⏱️',
                'inaccessibile': '🔒'
            }.get(r['status'], '❓')
            
            dimensione = self._format_bytes(r['dimensione_bytes'])
            
            if COLORS_AVAILABLE:
                if r['status'] == 'ok':
                    print(f"{Fore.GREEN}{simbolo} {r['nome']} ({dimensione}){Style.RESET_ALL}")
                elif r['status'] == 'errore':
                    print(f"{Fore.RED}{simbolo} {r['nome']} ({dimensione}){Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}{simbolo} {r['nome']} ({dimensione}){Style.RESET_ALL}")
            else:
                print(f"{simbolo} {r['nome']} ({dimensione})")
        
        # Statistiche finali
        print("\n" + "="*70)
        print("📊 STATISTICHE")
        print("="*70)
        print(f"📁 Totale file analizzati: {self.stats['totali']}")
        print(f"✅ File OK: {self.stats['ok']}")
        print(f"❌ File con errori: {self.stats['errori']}")
        print(f"🔒 File inaccessibili: {self.stats['inaccessibili']}")
        print(f"📦 Peso totale: {self._format_bytes(self.stats['peso_totale_bytes'])}")
        
        if self.stats['totali'] > 0:
            percentuale_ok = (self.stats['ok'] / self.stats['totali']) * 100
            print(f"📈 Percentuale OK: {percentuale_ok:.1f}%")
    
    def save_txt_report(self) -> Path:
        """Salva report in formato TXT"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.output_dir / f"report_video_{timestamp}.txt"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("REPORT ANALISI VIDEO\n")
            f.write(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write(f"Cartella analizzata: {self.directory}\n")
            f.write("="*70 + "\n\n")
            
            # Statistiche
            f.write("STATISTICHE\n")
            f.write("-"*70 + "\n")
            f.write(f"Totale file: {self.stats['totali']}\n")
            f.write(f"File OK: {self.stats['ok']}\n")
            f.write(f"File con errori: {self.stats['errori']}\n")
            f.write(f"File inaccessibili: {self.stats['inaccessibili']}\n")
            f.write(f"Peso totale: {self._format_bytes(self.stats['peso_totale_bytes'])}\n\n")
            
            # Dettagli errori
            if self.stats['errori'] > 0:
                f.write("="*70 + "\n")
                f.write("FILE CON ERRORI\n")
                f.write("="*70 + "\n\n")
                
                for r in self.risultati:
                    if r['status'] == 'errore':
                        f.write(f"❌ {r['nome']}\n")
                        f.write(f"   Percorso: {r['path']}\n")
                        f.write(f"   Dimensione: {self._format_bytes(r['dimensione_bytes'])}\n")
                        f.write(f"   Errori:\n")
                        f.write(f"{r['errori']}\n")
                        f.write("-"*70 + "\n\n")
            
            # Tutti i file
            f.write("="*70 + "\n")
            f.write("ELENCO COMPLETO\n")
            f.write("="*70 + "\n\n")
            
            for r in sorted(self.risultati, key=lambda x: x['nome']):
                simbolo = {
                    'ok': '✅',
                    'errore': '❌',
                    'timeout': '⏱️',
                    'inaccessibile': '🔒'
                }.get(r['status'], '❓')
                
                f.write(f"{simbolo} {r['nome']} - {self._format_bytes(r['dimensione_bytes'])}\n")
        
        return report_path
    
    def save_json_report(self) -> Path:
        """Salva report in formato JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.output_dir / f"report_video_{timestamp}.json"
        
        report_data = {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'directory': str(self.directory),
                'statistics': self.stats
            },
            'results': self.risultati
        }
        
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_path
    
    def save_html_report(self) -> Path:
        """Salva report in formato HTML interattivo"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.output_dir / f"report_video_{timestamp}.html"
        
        # Calcola percentuali
        perc_ok = (self.stats['ok'] / self.stats['totali'] * 100) if self.stats['totali'] > 0 else 0
        perc_err = (self.stats['errori'] / self.stats['totali'] * 100) if self.stats['totali'] > 0 else 0
        
        html_content = f"""<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Report Analisi Video - {datetime.now().strftime('%d/%m/%Y')}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 16px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{ font-size: 2.5em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; font-size: 1.1em; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.2s;
        }}
        .stat-card:hover {{ transform: translateY(-5px); }}
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            margin: 10px 0;
        }}
        .stat-label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .ok {{ color: #28a745; }}
        .error {{ color: #dc3545; }}
        .warning {{ color: #ffc107; }}
        .content {{
            padding: 40px;
        }}
        .section-title {{
            font-size: 1.8em;
            margin-bottom: 20px;
            color: #333;
            border-bottom: 3px solid #667eea;
            padding-bottom: 10px;
        }}
        .file-list {{
            list-style: none;
        }}
        .file-item {{
            padding: 15px;
            margin: 10px 0;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #ddd;
            transition: all 0.2s;
        }}
        .file-item:hover {{
            background: #e9ecef;
            transform: translateX(5px);
        }}
        .file-item.ok {{ border-left-color: #28a745; }}
        .file-item.error {{ border-left-color: #dc3545; }}
        .file-item.warning {{ border-left-color: #ffc107; }}
        .file-name {{
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 5px;
        }}
        .file-details {{
            color: #666;
            font-size: 0.9em;
        }}
        .error-detail {{
            background: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 6px;
            padding: 10px;
            margin-top: 10px;
            font-family: monospace;
            font-size: 0.85em;
            white-space: pre-wrap;
            word-wrap: break-word;
        }}
        .filter-buttons {{
            margin: 20px 0;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .filter-btn {{
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            background: #667eea;
            color: white;
            cursor: pointer;
            font-size: 1em;
            transition: all 0.2s;
        }}
        .filter-btn:hover {{ background: #5568d3; }}
        .filter-btn.active {{ background: #764ba2; }}
        .search-box {{
            width: 100%;
            padding: 12px 20px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 1em;
            margin-bottom: 20px;
        }}
        .search-box:focus {{
            outline: none;
            border-color: #667eea;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📹 Report Analisi Video</h1>
            <p>{datetime.now().strftime('%d/%m/%Y alle %H:%M:%S')}</p>
            <p>Cartella: {self.directory}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Totale File</div>
                <div class="stat-number">{self.stats['totali']}</div>
            </div>
            <div class="stat-card">
                <div class="stat-number ok">✅ {self.stats['ok']}</div>
                <div class="stat-label">File OK ({perc_ok:.1f}%)</div>
            </div>
            <div class="stat-card">
                <div class="stat-number error">❌ {self.stats['errori']}</div>
                <div class="stat-label">Con Errori ({perc_err:.1f}%)</div>
            </div>
            <div class="stat-card">
                <div class="stat-number warning">🔒 {self.stats['inaccessibili']}</div>
                <div class="stat-label">Inaccessibili</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Peso Totale</div>
                <div class="stat-number" style="font-size: 1.5em;">{self._format_bytes(self.stats['peso_totale_bytes'])}</div>
            </div>
        </div>
        
        <div class="content">
            <h2 class="section-title">📋 Elenco File</h2>
            
            <input type="text" class="search-box" id="searchBox" placeholder="🔍 Cerca file per nome...">
            
            <div class="filter-buttons">
                <button class="filter-btn active" onclick="filterFiles('all')">Tutti</button>
                <button class="filter-btn" onclick="filterFiles('ok')">✅ Solo OK</button>
                <button class="filter-btn" onclick="filterFiles('error')">❌ Solo Errori</button>
                <button class="filter-btn" onclick="filterFiles('warning')">⚠️ Problematici</button>
            </div>
            
            <ul class="file-list" id="fileList">
"""
        
        # Aggiungi file
        for r in sorted(self.risultati, key=lambda x: (x['status'] != 'errore', x['nome'])):
            status_class = 'ok' if r['status'] == 'ok' else ('error' if r['status'] == 'errore' else 'warning')
            simbolo = {
                'ok': '✅',
                'errore': '❌',
                'timeout': '⏱️',
                'inaccessibile': '🔒'
            }.get(r['status'], '❓')
            
            html_content += f"""
                <li class="file-item {status_class}" data-status="{r['status']}">
                    <div class="file-name">{simbolo} {r['nome']}</div>
                    <div class="file-details">
                        📦 {self._format_bytes(r['dimensione_bytes'])} | 
                        📂 {r['path']}
                    </div>
"""
            
            if r['errori']:
                html_content += f"""
                    <div class="error-detail">
                        {r['errori']}
                    </div>
"""
            
            html_content += "                </li>\n"
        
        html_content += """
            </ul>
        </div>
    </div>
    
    <script>
        // Filtro file
        function filterFiles(filter) {
            const items = document.querySelectorAll('.file-item');
            const buttons = document.querySelectorAll('.filter-btn');
            
            buttons.forEach(btn => btn.classList.remove('active'));
            event.target.classList.add('active');
            
            items.forEach(item => {
                const status = item.dataset.status;
                if (filter === 'all') {
                    item.style.display = 'block';
                } else if (filter === 'ok' && status === 'ok') {
                    item.style.display = 'block';
                } else if (filter === 'error' && status === 'errore') {
                    item.style.display = 'block';
                } else if (filter === 'warning' && (status === 'timeout' || status === 'inaccessibile')) {
                    item.style.display = 'block';
                } else {
                    item.style.display = 'none';
                }
            });
        }
        
        // Ricerca
        document.getElementById('searchBox').addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const items = document.querySelectorAll('.file-item');
            
            items.forEach(item => {
                const text = item.textContent.toLowerCase();
                item.style.display = text.includes(searchTerm) ? 'block' : 'none';
            });
        });
    </script>
</body>
</html>
"""
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return report_path


def main():
    """Funzione principale"""
    parser = argparse.ArgumentParser(
        description='Analizzatore avanzato di file video con FFmpeg',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi di utilizzo:
  %(prog)s -d "D:\\Video"                    # Analisi base
  %(prog)s -d "C:\\Movies" -t 4               # Con 4 thread
  %(prog)s -d "E:\\Archive" -o "C:\\Reports"  # Output personalizzato
  %(prog)s -d "/home/user/videos" -v          # Con output verbose
  %(prog)s -d "~/Downloads" -f html,json      # Report multipli
        """
    )
    
    parser.add_argument('-d', '--directory', 
                       type=str,
                       required=True,
                       help='Cartella da analizzare')
    
    parser.add_argument('-o', '--output',
                       type=str,
                       default=None,
                       help='Cartella per i report (default: Desktop)')
    
    parser.add_argument('-t', '--threads',
                       type=int,
                       default=1,
                       help='Numero di thread per analisi parallela (default: 1)')
    
    parser.add_argument('-f', '--format',
                       type=str,
                       default='txt,html',
                       help='Formati report: txt,html,json (default: txt,html)')
    
    parser.add_argument('-v', '--verbose',
                       action='store_true',
                       help='Output dettagliato durante l\'analisi')
    
    parser.add_argument('--version',
                       action='version',
                       version='%(prog)s 2.0')
    
    args = parser.parse_args()
    
    try:
        # Crea analyzer
        analyzer = VideoAnalyzer(
            directory=args.directory,
            output_dir=args.output,
            threads=args.threads,
            verbose=args.verbose
        )
        
        # Esegui analisi
        print("🎬 Video Analyzer v2.0")
        print("="*70 + "\n")
        
        analyzer.analyze()
        
        # Mostra risultati
        analyzer.print_results()
        
        # Salva report
        print("\n" + "="*70)
        print("💾 Salvataggio report...")
        print("="*70)
        
        formati = [f.strip().lower() for f in args.format.split(',')]
        
        if 'txt' in formati:
            txt_path = analyzer.save_txt_report()
            print(f"📄 Report TXT: {txt_path}")
        
        if 'html' in formati:
            html_path = analyzer.save_html_report()
            print(f"🌐 Report HTML: {html_path}")
        
        if 'json' in formati:
            json_path = analyzer.save_json_report()
            print(f"📊 Report JSON: {json_path}")
        
        print("\n✅ Analisi completata!\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Analisi interrotta dall'utente")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n❌ Errore: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
