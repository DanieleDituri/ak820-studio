# AK820 Studio

Applicazione desktop leggera, open-source e **100% in italiano** per gestire **colori RGB**, **illuminazione tasto-per-tasto**, **schermino TFT 128×128** e **impostazioni hardware** della tastiera **AJAZZ AK820 Pro** su **Windows, Linux e macOS** — senza il software ufficiale cinese.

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
- **Lingua Italiano / English:** cambio lingua istantaneo dalle impostazioni dell'app.
- **Rotella Multifunzione (Knob Studio):** rimappatura software su Windows (Media, Scroll, Zoom, Undo/Redo, Schede Browser, Timeline o azioni personalizzate per Orario / Antiorario / Pressione) + pulsante rapido per disattivare lo standby wireless e avere la rotella sempre pronta.
- **Tastiera & Profili:** timer standby wireless, debounce (`1–5`), blocco `Win` / `Alt+F4` / `Alt+Tab`, `Fn Toggle` e salvataggio profili locali.

---

## Avvio e Installazione

### Windows (zero terminale visibile)
1. **Installazione Permanente (`Setup.exe`, consigliata):** scarica **`AK820-Studio-Windows-Setup.exe`** dalla pagina [Releases](../../releases) — installa l'app in `%LOCALAPPDATA%\Programs\AK820 Studio` (senza diritti di amministratore), aggiunge Menu Start, Desktop, voce in *App installate / Disinstalla*, **System Tray** e opzione **Avvia automaticamente con Windows in background**. *(In locale puoi anche usare `windows\Installa_Permanente_Windows.bat`.)*
2. **Versione Portable (`.exe`):** scarica `AK820-Studio-Windows-Portable.exe` dalla pagina [Releases](../../releases) (o compilala in 1 clic con `windows\Build_Portable_EXE.bat`) e fai doppio clic — **nessuna installazione, nessuna finestra terminale, non richiede Python**.
3. **Da sorgente (Python 3.10+):**
   - Doppio clic su **`Avvia AK820 Studio.vbs`** (avvio silenzioso senza console).
   - Dipendenze: solo `pip install Pillow` (il backend HID usa le DLL native di Windows `hid.dll` / `setupapi.dll`).

### Linux (nativo `/dev/hidraw*`, zero dipendenze C)
```bash
git clone https://github.com/DanieleDituri/ak820-studio.git
cd ak820-studio
chmod +x linux/install-linux.sh linux/avvia-linux.sh
./linux/install-linux.sh
```
Lo script installa automaticamente:
- la regola `udev` (`linux/70-ajazz-ak820.rules`) per accedere alla tastiera senza `sudo` *(scollega e ricollega la tastiera dopo l'installazione)*;
- `Pillow` in un ambiente virtuale locale `.venv` se mancante;
- la voce **AK820 Studio** nel menu applicazioni.

Oppure avvia manualmente con `./linux/avvia-linux.sh`.

### macOS (Apple Silicon & Intel)
1. Clona o scarica il repository.
2. Fai doppio clic su **`macos/Avvia AK820 Studio.command`** (alla prima apertura crea automaticamente `.venv` e installa `Pillow` e `hidapi`), oppure esegui **`macos/Crea App macOS.command`** per creare l'app nativa **`AK820 Studio.app`**.
3. Alla prima apertura concedi il permesso **Monitoraggio input** (*Impostazioni di Sistema → Privacy e Sicurezza → Monitoraggio input*).

*(In alternativa, scarica `AK820-Studio-macOS.zip` dalla sezione Releases.)*

---

## Note utili su 2.4 GHz vs Cavo USB-C
- In modalità **2.4 GHz**, se la tastiera è in risparmio energetico, premi un tasto qualsiasi per svegliarla prima di applicare modifiche.
- Effetti RGB, orologio e impostazioni sono istantanei sia via USB sia via 2.4 GHz.
- Per caricare **GIF lunghe sullo schermino** (o se la tua revisione firmware limita l'upload schermo wireless), collegare il **cavo USB-C** rende il trasferimento circa 10× più veloce e sempre affidabile.
- In modalità **Bluetooth** il firmware della AK820 Pro non espone interfacce di configurazione.

## Licenza
MIT License — vedi [LICENSE](LICENSE).
