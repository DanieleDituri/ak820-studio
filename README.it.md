# AK820 Studio

[English](README.md) · **Italiano**

Applicazione desktop leggera, open-source e bilingue (**Italiano / English**) per gestire **colori RGB**, **illuminazione tasto-per-tasto**, **schermino TFT 128×128**, **rotella del volume** e **impostazioni hardware** della tastiera **AJAZZ AK820 Pro** su **Windows, Linux e macOS** — senza il software ufficiale cinese.

---

## Funzionalità principali

- **Rilevamento automatico USB-C e 2.4 GHz:** supporta sia la modalità cablata (`0C45:8009` / `0C45:800A`) sia il dongle wireless 2.4 GHz (`0C45:FDFD`), con lettura del livello batteria e avviso standby.
- **20 Effetti RGB integrati:** anteprima live sulla tastiera virtuale, colore personalizzato, modalità Arcobaleno, luminosità (`0–5`), velocità (`0–5`), direzione e applicazione istantanea.
- **Colori Tasto per Tasto (Per-Key RGB):** editor 1:1 degli 81 tasti con pennello a trascinamento, gomma, contagocce, riempimento, selezione zone (`WASD`, `Frecce`, `F1–F12`, `Numeri`, `Modificatori`) e 8 preset pronti.
- **Schermino TFT 0.85" (`128×128` RGB565):**
  - Caricamento **immagini (PNG, JPG, WebP, BMP)** e **GIF animate** fino a 140 fotogrammi con ritaglio, luminosità, contrasto e controllo velocità.
  - **7 Animazioni procedurali pronte:** Matrix, Plasma, Synthwave, Fuoco, Equalizzatore, Radar, Cerchi Neon.
  - **Testo / Banner animato** personalizzabile con scorrimento automatico.
  - **Editor Pixel Art 16×16** con modalità specchio.
  - **Sincronizzazione Ora e Data** del PC sullo schermino in 1 clic.
- **Rotella Multifunzione (Knob Studio):** rimappatura software su Windows (Media, Scroll, Zoom, Undo/Redo, Schede Browser, Timeline o 21 azioni personalizzate per Orario / Antiorario / Pressione) + pulsante rapido per disattivare lo standby wireless.
- **Aggiornamenti Automatici (GitHub):** su Windows, Linux e macOS l'app notifica le nuove release e supporta l'auto-aggiornamento in 1 clic (o silenzioso all'avvio).
- **Lingua Italiano / English, System Tray & Profili:** cambio lingua dalle Impostazioni, avvio automatico con Windows in background, timer standby, debounce (`1–5`), blocchi gaming (`Win`/`Alt+F4`/`Alt+Tab`), `Fn Toggle` e profili salvati localmente.

---

## Download e Installazione

I file pronti per tutte le piattaforme sono nella pagina **[Releases](https://github.com/DanieleDituri/ak820-studio/releases)**.

### Windows (zero terminale visibile)
1. **Installazione Permanente (`Setup.exe`, consigliata):** scarica **`AK820-Studio-Windows-Setup.exe`** dalle [Releases](https://github.com/DanieleDituri/ak820-studio/releases) — installa l'app in `%LOCALAPPDATA%\Programs\AK820 Studio` (senza diritti di amministratore), aggiunge Menu Start, Desktop, voce in *App installate / Disinstalla*, **System Tray** e opzione **Avvia automaticamente con Windows in background**. *(In locale puoi usare anche `windows\Install_Windows.bat`.)*
2. **Versione Portable (`.exe`):** scarica **`AK820-Studio-Windows-Portable.exe`** dalle [Releases](https://github.com/DanieleDituri/ak820-studio/releases) e fai doppio clic — nessuna installazione, nessun terminale, non richiede Python.
3. **Da sorgente (Python 3.10+):** installa `pip install Pillow` e fai doppio clic su **`Launch AK820 Studio.vbs`**.

### Linux (nativo `/dev/hidraw*`, zero dipendenze C)
```bash
git clone https://github.com/DanieleDituri/ak820-studio.git
cd ak820-studio
chmod +x linux/install-linux.sh linux/launch-linux.sh
./linux/install-linux.sh
```
Lo script installa la regola `udev` (`linux/70-ajazz-ak820.rules`), `Pillow` tramite `apt`/`dnf`/`pacman` (o `venv`) e la voce nel menu applicazioni. Scollega e ricollega la tastiera dopo l'installazione.

### macOS (Apple Silicon & Intel)
1. Scarica **`AK820-Studio-macOS.zip`** dalle [Releases](https://github.com/DanieleDituri/ak820-studio/releases) oppure usa **`macos/Launch AK820 Studio.command`** / **`macos/Build macOS App.command`**.
2. Alla prima apertura concedi il permesso **Monitoraggio input** (*Impostazioni di Sistema → Privacy e Sicurezza → Monitoraggio input*).

## Licenza
MIT License — vedi [LICENSE](LICENSE).
