/* AK820 Studio — Frontend Controller (IT / EN + RGB + Per-Key + TFT + Knob) */

const SWATCHES = [
  "#FFFFFF", "#00E5FF", "#3B82F6", "#7C5CFF",
  "#FF00AA", "#FF2A55", "#FF7B00", "#FFD000",
  "#22D38A", "#00FF66", "#FF66C4", "#A855F7"
];

const I18N = {
  it: {
    app_subtitle: "AJAZZ AK820 Pro • Controllo RGB & Schermino TFT",
    status_searching: "Ricerca tastiera...",
    btn_quick_clock: "🕒 Sincronizza Ora",
    btn_refresh_title: "Ricerca dispositivo",
    nav_rgb: "Effetti RGB",
    nav_perkey: "Tasto per Tasto",
    nav_screen: "Schermino TFT",
    nav_knob: "Rotella",
    nav_system: "Impostazioni & Profili",
    hint_title: "Suggerimento",
    hint_default: "Connessione automatica via USB-C o dongle 2.4 GHz.",
    hint_usb: "Modalità USB cablata: tutte le funzioni (incluso schermino GIF ad alta velocità) sono attive.",
    hint_24g_sleep: "Ricevitore 2.4 GHz collegato, tastiera in standby: premi un tasto per svegliarla prima di inviare comandi.",
    hint_24g_ok: "Connessa via dongle 2.4 GHz. RGB e orologio sono istantanei; per GIF lunghe sullo schermino usa il cavo USB-C.",
    hint_bt: "In Bluetooth la tastiera non accetta comandi RGB/Schermino. Passa al dongle 2.4 GHz o al cavo USB-C.",
    hint_none: "Collega la AJAZZ AK820 Pro tramite cavo USB-C o ricevitore 2.4 GHz e premi Aggiorna.",
    conn_usb: "Connessa • Cavo USB",
    conn_24g_sleep: "2.4 GHz • In standby",
    conn_24g_ok: "Connessa • 2.4 GHz",
    conn_bt: "Solo Bluetooth (non configurabile)",
    conn_none: "Tastiera non trovata",
    rgb_title: "Illuminazione RGB",
    rgb_desc: "Scegli tra i 20 effetti integrati, regola colore, luminosità, velocità e direzione.",
    rgb_live_apply: "Applica subito",
    btn_apply_rgb: "Applica RGB",
    knob_tooltip: "Rotella Volume",
    rgb_modes_title: "Effetti Integrati",
    rgb_params_title: "Parametri Effetto",
    lbl_color: "Colore",
    lbl_rainbow: "Arcobaleno",
    lbl_brightness: "Luminosità",
    lbl_contrast: "Contrasto",
    lbl_speed: "Velocità Animazione",
    lbl_direction: "Direzione",
    dir_right: "→ Destra",
    dir_left: "← Sinistra",
    dir_down: "↓ Giù",
    dir_up: "↑ Su",
    pk_title: "Colori Tasto per Tasto",
    pk_desc: "Clicca o trascina sui tasti per dipingere ogni LED individualmente.",
    btn_apply_kb: "Applica sulla Tastiera",
    pk_tool: "Strumento",
    tool_brush: "🖌️ Pennello",
    tool_eraser: "🧹 Spegni",
    tool_eyedropper: "💉 Preleva",
    tool_bucket: "🪣 Tutti",
    pk_active_color: "Colore attivo",
    pk_paint_zone: "Dipingi zona",
    zone_arrows: "Frecce",
    zone_numbers: "Numeri",
    zone_mods: "Modificatori",
    pk_presets: "Preset Rapidi",
    preset_gradient: "🌈 Gradiente Neon",
    preset_rainbow: "✨ Righe Arcobaleno",
    preset_ice: "❄️ Ghiaccio",
    preset_fire: "🔥 Lava",
    preset_white: "⚪ Bianco Puro",
    preset_off: "⚫ Spegni Tutti",
    scr_title: 'Schermino TFT 0.85" (128×128)',
    scr_desc: "Carica immagini, GIF animate, animazioni procedurali, testi o pixel art direttamente sullo schermo.",
    btn_sync_clock: "🕒 Sincronizza Orologio",
    btn_upload_screen: "⬆️ Carica sullo Schermino",
    scr_preview_title: "Anteprima Dal Vivo (128×128)",
    scr_placeholder: "Carica un file o scegli un'animazione",
    scr_frames: "Fotogrammi",
    scr_size: "Dimensione",
    scr_slot: "Slot Immagine",
    slot_1: "Slot 1 (Principale)",
    scr_wireless_note: "Connessione 2.4 GHz rilevata: il caricamento wireless usa pacchetti da 28 byte ed è più lento. Per GIF con molti fotogrammi è consigliato collegare il cavo USB-C.",
    sub_media: "🖼️ Immagine / GIF",
    sub_proc: "🌌 Animazioni",
    sub_text: "✍️ Testo / Banner",
    dz_title: "Trascina qui un'immagine o una GIF animata",
    dz_sub: "oppure clicca per scegliere dal PC (PNG, JPG, WebP, GIF)",
    dz_loaded: "File caricato:",
    media_fit: "Adattamento",
    fit_cover: "Riempi (ritaglia bordi)",
    fit_contain: "Contieni (mantieni tutto)",
    fit_stretch: "Allunga a 128×128",
    media_bg: "Sfondo (trasparenza / bordi)",
    media_speed: "Velocità GIF",
    media_maxframes: "Max Fotogrammi",
    proc_fire: "🔥 Fuoco",
    proc_eq: "🎵 Equalizzatore",
    proc_rings: "🌀 Cerchi Neon",
    proc_c1: "Colore Primario",
    proc_c2: "Colore Secondario",
    proc_bg: "Sfondo",
    proc_fps: "Fluidità (FPS)",
    btn_gen_proc: "Genera Anteprima Animazione",
    txt_title_lbl: "Testo Principale (scorre automaticamente se lungo)",
    txt_sub_lbl: "Sottotitolo (opzionale)",
    txt_c1: "Colore Testo",
    txt_c2: "Colore Sottotitolo / Bordo",
    btn_gen_text: "Genera Anteprima Testo",
    px_draw: "✏️ Disegna",
    px_erase: "🧹 Cancella",
    px_mirror: "Specchio",
    px_fill: "🪣 Riempi",
    px_clear: "🗑️ Pulisci",
    btn_gen_pixel: "Aggiorna Anteprima Pixel Art",
    knob_title: "Rotella Multifunzione",
    knob_desc: "Personalizza le azioni della rotella (orario, antiorario, pressione) e gestisci lo standby wireless.",
    knob_state_default: "Volume Hardware",
    knob_state_active: "Rimappatura Attiva",
    btn_apply_knob: "Applica Funzioni Rotella",
    knob_remap_title: "Funzioni Rotella (Modalità Software Windows)",
    knob_cw_short: "Orario:",
    knob_ccw_short: "Antiorario:",
    knob_press_short: "Pressione:",
    knob_presets_lbl: "Preset Rapidi",
    kp_default: "🔊 Volume (Default)",
    kp_media: "🎵 Media",
    kp_scroll: "🖱️ Scroll Pagina",
    kp_edit: "↩️ Undo / Redo",
    kp_tabs: "📑 Schede Browser",
    knob_cw_lbl: "↻ Rotazione Oraria (destra)",
    knob_ccw_lbl: "↺ Rotazione Antioraria (sinistra)",
    knob_press_lbl: "⏎ Pressione Rotella (clic)",
    knob_win_only: "La rimappatura software della rotella è attiva su Windows (il firmware stock della AK820 Pro non espone la rotella nella tabella tasti hardware).",
    knob_standby_title: "Standby Wireless & Risveglio Rotella",
    knob_hw_limit_title: "Perché in standby la rotella non risveglia la tastiera?",
    knob_hw_limit_body: "Nel firmware originale della AJAZZ AK820 Pro, quando la tastiera entra in standby wireless (1 / 5 / 30 min), il chip spegne l'encoder rotativo e riattiva la tastiera solo alla pressione di un tasto: nessun software può cambiare questa logica interna dell'MCU.",
    knob_solution_title: "Soluzione immediata: Rotella sempre pronta",
    knob_solution_body: "Impostando lo standby automatico su Mai, la tastiera resta sempre attiva e girando la rotella in qualsiasi momento il volume (o la funzione scelta) risponde istantaneamente al primo scatto.",
    btn_keep_awake: "⚡ Disattiva Standby (Rotella Sempre Attiva)",
    btn_sleep_30: "⏱️ Standby 30 min",
    knob_fn_title: "Scorciatoia Hardware Integrata",
    knob_fn_body: "Premi Fn + Pressione Rotella sulla tastiera per passare dal controllo Volume/Funzione al menu integrato dello schermino TFT (effetti, colori, luminosità, lingua dello schermo).",
    knob_bg_note: "Nota: le funzioni personalizzate della rotella rimangono attive finché AK820 Studio è aperto. Chiudendo l'app, la rotella torna automaticamente a Volume + / − / Muto.",
    sys_title: "Impostazioni Tastiera & Profili",
    sys_desc: "Configura lingua dell'app, standby wireless, debounce, blocchi gaming e salva i tuoi preset.",
    btn_save_kb: "Salva sulla Tastiera",
    sys_hw_title: "Lingua App, Hardware & Gaming",
    lbl_language: "Lingua Interfaccia / Language",
    sys_sleep_lbl: "Standby automatico (batteria)",
    sleep_0: "Mai (sempre accesa — rotella sempre pronta)",
    sleep_1: "Dopo 1 minuto",
    sleep_2: "Dopo 5 minuti (predefinito)",
    sleep_3: "Dopo 30 minuti",
    sys_resp_lbl: "Tempo di risposta tasti (Debounce)",
    sys_resp_help: "Livello 1 = più veloce (2–3 ms), Livello 5 = anti-doppio clic massimo (17–18 ms).",
    sw_win_t: "Blocca tasto Windows",
    sw_win_d: "Evita di uscire per errore dai giochi",
    sw_altf4_t: "Blocca Alt + F4",
    sw_altf4_d: "Impedisce la chiusura accidentale delle finestre",
    sw_alttab_t: "Blocca Alt + Tab",
    sw_alttab_d: "Disabilita il cambio finestra rapido",
    sw_fn_t: "Modalità Fn Toggle",
    sw_fn_d: "Premi Fn una volta per attivare/disattivare il layer secondario",
    sw_autostart_t: "Avvia con Windows (in background)",
    sw_autostart_d: "Si avvia silenziosamente nella barra di sistema all'accensione",
    sw_tray_t: "Mantieni in background alla chiusura",
    sw_tray_d: "Resta nell'area di notifica (utile per mantenere attiva la rotella)",
    toast_autostart_on: "Avvio automatico con Windows attivato!",
    toast_autostart_off: "Avvio automatico con Windows disattivato.",
    toast_tray_ok: "Preferenza barra di sistema salvata!",
    prof_title: "Profili Salvati sul PC",
    prof_desc: "Salva insieme effetto RGB, mappa tasto-per-tasto e impostazioni tastiera per richiamarli in 1 clic.",
    prof_placeholder: "Nome profilo (es. Gaming Notte)",
    btn_save: "💾 Salva",
    prof_empty: "Nessun profilo salvato. Crea il tuo primo preset qui sopra!",
    prof_saved_on: "Salvato il",
    btn_load: "Carica",
    resp_lvl: {
      1: "Livello 1 (2–3 ms)",
      2: "Livello 2 (5–6 ms)",
      3: "Livello 3 (8–9 ms)",
      4: "Livello 4 (13–14 ms)",
      5: "Livello 5 (17–18 ms)",
    },
    toast_refreshed: "Stato tastiera aggiornato.",
    toast_rgb_ok: "Illuminazione RGB applicata alla tastiera!",
    toast_color_picked: "Colore prelevato:",
    toast_clock_ok: "Orologio sincronizzato!",
    toast_done: "Operazione completata!",
    toast_sys_ok: "Impostazioni salvate sulla tastiera!",
    toast_awake_ok: "Standby disattivato! La rotella ora risponde sempre al primo scatto.",
    toast_sleep30_ok: "Standby impostato a 30 minuti.",
    toast_knob_default: "Rotella ripristinata su Volume Hardware predefinito.",
    toast_knob_custom: "Nuove funzioni rotella attive! (Finché l'app resta aperta)",
    toast_lang_ok: "Lingua aggiornata: Italiano",
    toast_prof_name_req: "Inserisci un nome per il profilo.",
    toast_prof_saved: "Profilo salvato!",
    toast_prof_loaded: "Profilo caricato e applicato!",
    toast_prof_deleted: "Profilo eliminato.",
    upd_title: "Aggiornamenti Automatici (GitHub)",
    upd_current: "Versione attuale:",
    upd_idle: "Pronto",
    upd_checking: "Controllo...",
    upd_up_to_date: "Aggiornata",
    upd_avail_short: "Nuova versione:",
    upd_banner_prefix: "Nuova versione disponibile:",
    upd_notes: "Note di rilascio",
    btn_update_now: "⬇️ Aggiorna Ora",
    btn_check_update: "🔄 Controlla Aggiornamenti",
    upd_autocheck_t: "Controlla aggiornamenti all'avvio",
    upd_autocheck_d: "Mostra una notifica quando esce una nuova release su GitHub",
    upd_autoinstall_t: "Aggiorna automaticamente all'avvio",
    upd_autoinstall_d: "Scarica e installa da sola le nuove versioni senza chiedere",
    toast_upd_latest: "Hai già l'ultima versione di AK820 Studio!",
    toast_upd_avail: "Nuova versione disponibile:",
    toast_upd_pref: "Preferenze aggiornamenti salvate!",
    toast_upd_starting: "Download e installazione aggiornamento avviati...",
  },
  en: {
    app_subtitle: "AJAZZ AK820 Pro • RGB & TFT Screen Controller",
    status_searching: "Searching keyboard...",
    btn_quick_clock: "🕒 Sync Clock",
    btn_refresh_title: "Refresh device",
    nav_rgb: "RGB Effects",
    nav_perkey: "Per-Key RGB",
    nav_screen: "TFT Screen",
    nav_knob: "Rotary Knob",
    nav_system: "Settings & Profiles",
    hint_title: "Tip",
    hint_default: "Auto-connects via USB-C cable or 2.4 GHz dongle.",
    hint_usb: "USB wired mode: all features (including high-speed GIF screen upload) are active.",
    hint_24g_sleep: "2.4 GHz receiver connected, keyboard is asleep: press any key to wake it before sending commands.",
    hint_24g_ok: "Connected via 2.4 GHz dongle. RGB & clock are instant; use USB-C cable for faster multi-frame GIF uploads.",
    hint_bt: "Bluetooth mode does not support RGB/Screen commands. Switch to 2.4 GHz dongle or USB-C cable.",
    hint_none: "Connect your AJAZZ AK820 Pro via USB-C cable or 2.4 GHz dongle and press Refresh.",
    conn_usb: "Connected • USB Cable",
    conn_24g_sleep: "2.4 GHz • Standby",
    conn_24g_ok: "Connected • 2.4 GHz",
    conn_bt: "Bluetooth Only (not configurable)",
    conn_none: "Keyboard not found",
    rgb_title: "RGB Lighting",
    rgb_desc: "Choose from 20 built-in hardware effects, adjust color, brightness, speed, and direction.",
    rgb_live_apply: "Live apply",
    btn_apply_rgb: "Apply RGB",
    knob_tooltip: "Rotary Knob",
    rgb_modes_title: "Built-in Effects",
    rgb_params_title: "Effect Parameters",
    lbl_color: "Color",
    lbl_rainbow: "Rainbow",
    lbl_brightness: "Brightness",
    lbl_contrast: "Contrast",
    lbl_speed: "Animation Speed",
    lbl_direction: "Direction",
    dir_right: "→ Right",
    dir_left: "← Left",
    dir_down: "↓ Down",
    dir_up: "↑ Up",
    pk_title: "Per-Key RGB Colors",
    pk_desc: "Click or drag across keys to paint each LED individually.",
    btn_apply_kb: "Apply to Keyboard",
    pk_tool: "Tool",
    tool_brush: "🖌️ Brush",
    tool_eraser: "🧹 Turn Off",
    tool_eyedropper: "💉 Pick",
    tool_bucket: "🪣 Fill All",
    pk_active_color: "Active color",
    pk_paint_zone: "Paint zone",
    zone_arrows: "Arrows",
    zone_numbers: "Numbers",
    zone_mods: "Modifiers",
    pk_presets: "Quick Presets",
    preset_gradient: "🌈 Neon Gradient",
    preset_rainbow: "✨ Rainbow Rows",
    preset_ice: "❄️ Ice",
    preset_fire: "🔥 Lava",
    preset_white: "⚪ Pure White",
    preset_off: "⚫ All Off",
    scr_title: '0.85" TFT Screen (128×128)',
    scr_desc: "Upload static images, animated GIFs, procedural animations, scrolling text, or pixel art.",
    btn_sync_clock: "🕒 Sync Clock",
    btn_upload_screen: "⬆️ Upload to Screen",
    scr_preview_title: "Live Preview (128×128)",
    scr_placeholder: "Drop a file or generate an animation",
    scr_frames: "Frames",
    scr_size: "Size",
    scr_slot: "Image Slot",
    slot_1: "Slot 1 (Primary)",
    scr_wireless_note: "2.4 GHz connection detected: wireless upload uses 28-byte packets and is slower. Plug in USB-C for long animated GIFs.",
    sub_media: "🖼️ Image / GIF",
    sub_proc: "🌌 Animations",
    sub_text: "✍️ Text / Banner",
    dz_title: "Drop an image or animated GIF here",
    dz_sub: "or click to browse your PC (PNG, JPG, WebP, GIF)",
    dz_loaded: "Loaded file:",
    media_fit: "Fit mode",
    fit_cover: "Cover (fill & crop)",
    fit_contain: "Contain (keep full image)",
    fit_stretch: "Stretch to 128×128",
    media_bg: "Background (alpha / padding)",
    media_speed: "GIF Speed",
    media_maxframes: "Max Frames",
    proc_fire: "🔥 Fire",
    proc_eq: "🎵 Equalizer",
    proc_rings: "🌀 Neon Rings",
    proc_c1: "Primary Color",
    proc_c2: "Secondary Color",
    proc_bg: "Background",
    proc_fps: "Frame Rate (FPS)",
    btn_gen_proc: "Generate Animation Preview",
    txt_title_lbl: "Main Text (auto-scrolls if wide)",
    txt_sub_lbl: "Subtitle (optional)",
    txt_c1: "Text Color",
    txt_c2: "Subtitle / Border Color",
    btn_gen_text: "Generate Text Preview",
    px_draw: "✏️ Draw",
    px_erase: "🧹 Erase",
    px_mirror: "Mirror",
    px_fill: "🪣 Fill",
    px_clear: "🗑️ Clear",
    btn_gen_pixel: "Update Pixel Art Preview",
    knob_title: "Multifunction Rotary Knob",
    knob_desc: "Customize knob actions (clockwise, counter-clockwise, press) and manage wireless standby.",
    knob_state_default: "Hardware Volume",
    knob_state_active: "Remap Active",
    btn_apply_knob: "Apply Knob Functions",
    knob_remap_title: "Knob Actions (Windows Software Mode)",
    knob_cw_short: "Clockwise:",
    knob_ccw_short: "Counter-CW:",
    knob_press_short: "Press:",
    knob_presets_lbl: "Quick Presets",
    kp_default: "🔊 Volume (Default)",
    kp_media: "🎵 Media",
    kp_scroll: "🖱️ Page Scroll",
    kp_edit: "↩️ Undo / Redo",
    kp_tabs: "📑 Browser Tabs",
    knob_cw_lbl: "↻ Rotate Clockwise (right)",
    knob_ccw_lbl: "↺ Rotate Counter-Clockwise (left)",
    knob_press_lbl: "⏎ Press Knob (click)",
    knob_win_only: "Software knob remapping is available on Windows (the stock AK820 Pro firmware does not expose the knob in its hardware keymap table).",
    knob_standby_title: "Wireless Standby & Knob Wake",
    knob_hw_limit_title: "Why doesn't turning the knob wake the keyboard from standby?",
    knob_hw_limit_body: "In the stock AJAZZ AK820 Pro firmware, wireless sleep (1 / 5 / 30 min) powers down the rotary encoder and only wakes on a regular key press. No host software can alter that internal MCU sleep behavior.",
    knob_solution_title: "Instant fix: Keep Knob Always Ready",
    knob_solution_body: "Setting auto-sleep to Never keeps the keyboard awake so turning the knob immediately adjusts volume (or your custom action) on the very first click.",
    btn_keep_awake: "⚡ Disable Standby (Knob Always Ready)",
    btn_sleep_30: "⏱️ 30 min Standby",
    knob_fn_title: "Built-in Hardware Shortcut",
    knob_fn_body: "Press Fn + Knob Click on the keyboard to switch between Volume/Custom mode and the built-in TFT screen menu (effects, colors, brightness, screen language).",
    knob_bg_note: "Note: custom knob actions remain active while AK820 Studio is open. Closing the app restores default hardware Volume Up / Down / Mute.",
    sys_title: "Keyboard Settings & Profiles",
    sys_desc: "Configure app language, wireless standby, debounce level, gaming locks, and saved presets.",
    btn_save_kb: "Save to Keyboard",
    sys_hw_title: "App Language, Hardware & Gaming",
    lbl_language: "App Language / Lingua",
    sys_sleep_lbl: "Auto-standby (battery)",
    sleep_0: "Never (always awake — knob always ready)",
    sleep_1: "After 1 minute",
    sleep_2: "After 5 minutes (default)",
    sleep_3: "After 30 minutes",
    sys_resp_lbl: "Key response time (Debounce)",
    sys_resp_help: "Level 1 = fastest (2–3 ms), Level 5 = strongest anti-chatter (17–18 ms).",
    sw_win_t: "Lock Windows Key",
    sw_win_d: "Prevent accidental game exits",
    sw_altf4_t: "Lock Alt + F4",
    sw_altf4_d: "Prevent accidental window closure",
    sw_alttab_t: "Lock Alt + Tab",
    sw_alttab_d: "Disable quick window switching",
    sw_fn_t: "Fn Toggle Mode",
    sw_fn_d: "Tap Fn once to toggle the secondary layer",
    sw_autostart_t: "Start with Windows (background tray)",
    sw_autostart_d: "Launches silently in the system tray when you sign in",
    sw_tray_t: "Keep running in system tray on close",
    sw_tray_d: "Stay in the notification area (keeps custom knob active)",
    toast_autostart_on: "Windows auto-start enabled!",
    toast_autostart_off: "Windows auto-start disabled.",
    toast_tray_ok: "System tray preference saved!",
    prof_title: "Saved Local Profiles",
    prof_desc: "Save RGB effect, per-key map, and keyboard settings together for 1-click recall.",
    prof_placeholder: "Profile name (e.g. Night Gaming)",
    btn_save: "💾 Save",
    prof_empty: "No saved profiles yet. Create your first preset above!",
    prof_saved_on: "Saved on",
    btn_load: "Load",
    resp_lvl: {
      1: "Level 1 (2–3 ms)",
      2: "Level 2 (5–6 ms)",
      3: "Level 3 (8–9 ms)",
      4: "Level 4 (13–14 ms)",
      5: "Level 5 (17–18 ms)",
    },
    toast_refreshed: "Keyboard status refreshed.",
    toast_rgb_ok: "RGB lighting applied to keyboard!",
    toast_color_picked: "Picked color:",
    toast_clock_ok: "Clock synced!",
    toast_done: "Operation completed!",
    toast_sys_ok: "Settings saved to keyboard!",
    toast_awake_ok: "Standby disabled! Your knob will now respond immediately.",
    toast_sleep30_ok: "Standby set to 30 minutes.",
    toast_knob_default: "Knob restored to default hardware Volume.",
    toast_knob_custom: "Custom knob actions active! (While AK820 Studio is open)",
    toast_lang_ok: "Language updated: English",
    toast_prof_name_req: "Please enter a profile name.",
    toast_prof_saved: "Profile saved!",
    toast_prof_loaded: "Profile loaded and applied!",
    toast_prof_deleted: "Profile deleted.",
    upd_title: "Automatic Updates (GitHub)",
    upd_current: "Current version:",
    upd_idle: "Ready",
    upd_checking: "Checking...",
    upd_up_to_date: "Up to date",
    upd_avail_short: "New version:",
    upd_banner_prefix: "New version available:",
    upd_notes: "Release notes",
    btn_update_now: "⬇️ Update Now",
    btn_check_update: "🔄 Check for Updates",
    upd_autocheck_t: "Check for updates on startup",
    upd_autocheck_d: "Show a notification when a new GitHub release is published",
    upd_autoinstall_t: "Auto-update silently on startup",
    upd_autoinstall_d: "Automatically download and install new releases",
    toast_upd_latest: "You are already running the latest version of AK820 Studio!",
    toast_upd_avail: "New version available:",
    toast_upd_pref: "Update preferences saved!",
    toast_upd_starting: "Downloading and installing update...",
  },
};

const app = {
  lang: localStorage.getItem("ak820_lang") || "it",
  platform: "win32",
  version: "1.3.0",
  autostart: false,
  keepInTray: false,
  autoCheckUpdates: true,
  autoInstallUpdates: false,
  updateInfo: null,
  modes: [],
  keys: [],
  knobActions: [],
  knobPresets: {},
  knob: { supported: true, enabled: false, preset: "default", cw: "vol_up", ccw: "vol_down", press: "vol_mute" },
  device: null,
  lighting: { mode: 0x0B, color: "#00E5FF", rainbow: true, brightness: 5, speed: 3, direction: 0 },
  perKey: { brightness: 5, colors: {} },
  system: { disable_win: false, disable_alt_f4: false, disable_alt_tab: false, fn_toggle: false, sleep_time: 2, response_level: 2 },
  profiles: [],
  pkTool: "brush",
  pkColor: "#00E5FF",
  pkDrawing: false,
  mediaBase64: null,
  mediaFileName: null,
  procKind: "matrix",
  pixelGrid: Array.from({ length: 16 }, () => Array(16).fill("#000000")),
  pixelDrawing: false,
  pixelErase: false,
  rgbDebounce: null,
  taskPoller: null,
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function t(key) {
  const dict = I18N[app.lang] || I18N.it;
  return dict[key] ?? I18N.it[key] ?? key;
}

function applyLanguage() {
  document.documentElement.lang = app.lang;
  $$("[data-i18n]").forEach((el) => {
    const key = el.dataset.i18n;
    const val = t(key);
    if (typeof val === "string") el.textContent = val;
  });
  $$("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  $$("[data-i18n-title]").forEach((el) => {
    el.title = t(el.dataset.i18nTitle);
  });

  if (app.mediaFileName) {
    $("#dropzone-title").textContent = `${t("dz_loaded")} ${app.mediaFileName}`;
  }

  // Update dynamic mode labels, knob dropdowns, system labels, profiles, and device status
  renderModeButtons();
  syncRgbControlsFromState();
  populateKnobSelects();
  syncKnobUI();
  syncSystemControlsFromState();
  renderProfiles();
  renderUpdateUI();
  if (app.device) renderDeviceStatus(app.device);
}

function toast(msg, type = "ok") {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  $("#toast-container").appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transform = "translateY(8px)";
    el.style.transition = "all 0.2s ease";
    setTimeout(() => el.remove(), 220);
  }, 3800);
}

async function apiGet(url) {
  const res = await fetch(url);
  return await res.json();
}

async function apiPost(url, payload = {}) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok || data.ok === false) {
    throw new Error(data.error || `HTTP ${res.status}`);
  }
  return data;
}

/* ---------- Init ---------- */

async function init() {
  setupNavigation();
  setupClockTicker();

  const meta = await apiGet("/api/meta");
  app.modes = meta.modes || [];
  app.keys = meta.keys || [];
  app.knobActions = meta.knob_actions || [];
  app.knobPresets = meta.knob_presets || {};
  app.platform = meta.platform || "win32";
  app.version = meta.version || "1.3.0";
  app.autostart = !!meta.autostart;
  app.updateInfo = meta.update_info || null;
  if (meta.knob_status) Object.assign(app.knob, meta.knob_status);

  if (meta.state) {
    if (meta.state.language) {
      app.lang = meta.state.language;
      localStorage.setItem("ak820_lang", app.lang);
    }
    app.keepInTray = !!meta.state.keep_in_tray;
    app.autoCheckUpdates = meta.state.auto_check_updates !== false;
    app.autoInstallUpdates = !!meta.state.auto_install_updates;
    if (meta.state.lighting) Object.assign(app.lighting, meta.state.lighting);
    if (meta.state.per_key) Object.assign(app.perKey, meta.state.per_key);
    if (meta.state.knob) Object.assign(app.knob, meta.state.knob);
    if (meta.state.system) Object.assign(app.system, meta.state.system);
    if (meta.state.profiles) app.profiles = meta.state.profiles;
  }

  buildRgbUI();
  buildPerKeyUI();
  buildScreenUI();
  buildKnobUI();
  buildSystemUI();
  buildUpdateUI();
  applyLanguage();

  await refreshDeviceStatus();
  setInterval(() => refreshDeviceStatus(true), 8000);
  if (app.autoCheckUpdates && !app.updateInfo) {
    checkForUpdates(true);
  }
  requestAnimationFrame(animateRgbPreview);
}

function setupNavigation() {
  $$(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$(".nav-item").forEach((b) => b.classList.remove("active"));
      $$(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      $(`#tab-${btn.dataset.tab}`).classList.add("active");
    });
  });

  $$(".subtab").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$(".subtab").forEach((b) => b.classList.remove("active"));
      $$(".subtab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      $(`#subtab-${btn.dataset.subtab}`).classList.add("active");
    });
  });

  $("#btn-refresh").addEventListener("click", async () => {
    await refreshDeviceStatus(false);
    toast(t("toast_refreshed"));
  });

  $("#btn-quick-clock").addEventListener("click", syncClockNow);
}

function setupClockTicker() {
  const tick = () => {
    const now = new Date();
    const hh = String(now.getHours()).padStart(2, "0");
    const mm = String(now.getMinutes()).padStart(2, "0");
    const el = $("#mini-clock-time");
    if (el) el.textContent = `${hh}:${mm}`;
  };
  tick();
  setInterval(tick, 10000);
}

function renderDeviceStatus(st) {
  const pill = $("#conn-pill");
  const text = $("#conn-text");
  const battPill = $("#batt-pill");
  const hint = $("#mode-hint-text");
  const wirelessNote = $("#wireless-screen-note");

  pill.className = "status-pill";
  if (st.connected && st.mode === "usb") {
    pill.classList.add("status-ok");
    text.textContent = `${t("conn_usb")} (${st.vid_pid})`;
    battPill.classList.add("hidden");
    wirelessNote.classList.add("hidden");
    hint.textContent = t("hint_usb");
  } else if (st.connected && st.mode === "wireless_24g") {
    if (st.awake === false) {
      pill.classList.add("status-warn");
      text.textContent = `${t("conn_24g_sleep")} (${st.vid_pid})`;
      hint.textContent = t("hint_24g_sleep");
    } else {
      pill.classList.add("status-ok");
      text.textContent = `${t("conn_24g_ok")} (${st.vid_pid})`;
      hint.textContent = t("hint_24g_ok");
    }
    if (typeof st.battery === "number") {
      battPill.classList.remove("hidden");
      $("#batt-text").textContent = `🔋 ${st.battery}%`;
    } else {
      battPill.classList.add("hidden");
    }
    wirelessNote.classList.remove("hidden");
  } else if (st.bluetooth_only) {
    pill.classList.add("status-warn");
    text.textContent = t("conn_bt");
    battPill.classList.add("hidden");
    hint.textContent = t("hint_bt");
  } else {
    pill.classList.add("status-err");
    text.textContent = t("conn_none");
    battPill.classList.add("hidden");
    hint.textContent = t("hint_none");
  }
}

async function refreshDeviceStatus(silent = false) {
  try {
    const st = await apiGet("/api/status");
    app.device = st;
    renderDeviceStatus(st);
  } catch (e) {
    if (!silent) toast(e.message, "err");
  }
}

/* ---------- Virtual Keyboard Renderer ---------- */

function renderKeyboardKeys(containerId, interactive = false) {
  const container = $(containerId);
  const scale = 1.2;
  app.keys.forEach((k) => {
    const el = document.createElement("div");
    el.className = "kb-key";
    el.dataset.idx = k.idx;
    el.dataset.cat = k.cat;
    el.dataset.row = k.row;
    if (k.wasd) el.dataset.wasd = "1";
    el.style.left = `${Math.round(k.x * scale)}px`;
    el.style.top = `${Math.round(k.y * scale)}px`;
    el.style.width = `${Math.round(k.w * scale)}px`;
    el.style.height = `${Math.round(k.h * scale)}px`;
    el.textContent = k.name;

    if (interactive) {
      el.addEventListener("mousedown", (e) => {
        e.preventDefault();
        app.pkDrawing = true;
        handlePerKeyClick(k.idx);
      });
      el.addEventListener("mouseenter", () => {
        if (app.pkDrawing && (app.pkTool === "brush" || app.pkTool === "eraser")) {
          handlePerKeyClick(k.idx);
        }
      });
    }
    container.appendChild(el);
  });
}

/* ---------- TAB 1: RGB EFFECTS ---------- */

function renderModeButtons() {
  const modesGrid = $("#modes-grid");
  if (!modesGrid) return;
  modesGrid.innerHTML = "";
  app.modes.forEach((m) => {
    const b = document.createElement("button");
    b.className = "mode-btn";
    b.dataset.mode = m.id;
    b.textContent = app.lang === "en" ? (m.label_en || m.label) : m.label;
    b.classList.toggle("active", m.id === app.lighting.mode);
    b.addEventListener("click", () => {
      app.lighting.mode = m.id;
      syncRgbControlsFromState();
      maybeAutoApplyRgb();
    });
    modesGrid.appendChild(b);
  });
}

function buildRgbUI() {
  renderKeyboardKeys("#rgb-kb-preview", false);
  renderModeButtons();

  const swatchesEl = $("#rgb-swatches");
  SWATCHES.forEach((hex) => {
    const s = document.createElement("button");
    s.className = "swatch";
    s.style.background = hex;
    s.title = hex;
    s.addEventListener("click", () => {
      app.lighting.color = hex;
      app.lighting.rainbow = false;
      syncRgbControlsFromState();
      maybeAutoApplyRgb();
    });
    swatchesEl.appendChild(s);
  });

  $("#rgb-color").addEventListener("input", (e) => {
    app.lighting.color = e.target.value.toUpperCase();
    app.lighting.rainbow = false;
    syncRgbControlsFromState();
    maybeAutoApplyRgb();
  });

  $("#rgb-color-hex").addEventListener("change", (e) => {
    const val = e.target.value.trim();
    if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
      app.lighting.color = val.toUpperCase();
      app.lighting.rainbow = false;
      syncRgbControlsFromState();
      maybeAutoApplyRgb();
    }
  });

  $("#rgb-rainbow").addEventListener("change", (e) => {
    app.lighting.rainbow = e.target.checked;
    syncRgbControlsFromState();
    maybeAutoApplyRgb();
  });

  $("#rgb-brightness").addEventListener("input", (e) => {
    app.lighting.brightness = Number(e.target.value);
    syncRgbControlsFromState();
    maybeAutoApplyRgb();
  });

  $("#rgb-speed").addEventListener("input", (e) => {
    app.lighting.speed = Number(e.target.value);
    syncRgbControlsFromState();
    maybeAutoApplyRgb();
  });

  $$("#rgb-direction-btns .seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      app.lighting.direction = Number(b.dataset.dir);
      syncRgbControlsFromState();
      maybeAutoApplyRgb();
    });
  });

  $("#btn-apply-rgb").addEventListener("click", () => applyLightingNow(false));
  syncRgbControlsFromState();
}

function syncRgbControlsFromState() {
  const m = app.modes.find((x) => x.id === app.lighting.mode) || app.modes[1];
  if (!m) return;
  $$("#modes-grid .mode-btn").forEach((b) => {
    b.classList.toggle("active", Number(b.dataset.mode) === app.lighting.mode);
  });

  $("#rgb-color").value = app.lighting.color;
  $("#rgb-color-hex").value = app.lighting.color;
  $("#rgb-rainbow").checked = !!app.lighting.rainbow;
  $("#rgb-brightness").value = app.lighting.brightness;
  $("#rgb-brightness-val").textContent = `${app.lighting.brightness} / 5`;
  $("#rgb-speed").value = app.lighting.speed;
  $("#rgb-speed-val").textContent = `${app.lighting.speed} / 5`;

  $("#ctrl-color-wrap").classList.toggle("hidden", !m.color);
  $("#ctrl-brightness-wrap").classList.toggle("hidden", !m.brightness);
  $("#ctrl-speed-wrap").classList.toggle("hidden", !m.speed);
  $("#ctrl-direction-wrap").classList.toggle("hidden", !m.axis);

  if (m.axis === "vertical") {
    $("#dir-btn-0").textContent = t("dir_down");
    $("#dir-btn-1").textContent = t("dir_up");
  } else {
    $("#dir-btn-0").textContent = t("dir_right");
    $("#dir-btn-1").textContent = t("dir_left");
  }
  $$("#rgb-direction-btns .seg-btn").forEach((b) => {
    b.classList.toggle("active", Number(b.dataset.dir) === app.lighting.direction);
  });
}

function maybeAutoApplyRgb() {
  if (!$("#rgb-live-apply").checked) return;
  clearTimeout(app.rgbDebounce);
  app.rgbDebounce = setTimeout(() => applyLightingNow(true), 220);
}

async function applyLightingNow(silent = false) {
  try {
    await apiPost("/api/lighting", app.lighting);
    if (!silent) toast(t("toast_rgb_ok"));
  } catch (e) {
    toast(e.message, "err");
  }
}

function hslToCss(h, s = 92, l = 56, alpha = 1) {
  return `hsla(${Math.round(h % 360)}, ${s}%, ${l}%, ${alpha})`;
}

function hexToRgbTuple(hex) {
  const h = (hex || "#00E5FF").replace("#", "");
  return [
    parseInt(h.slice(0, 2), 16) || 0,
    parseInt(h.slice(2, 4), 16) || 0,
    parseInt(h.slice(4, 6), 16) || 0,
  ];
}

function animateRgbPreview(ts) {
  const panel = $("#tab-rgb");
  if (panel && panel.classList.contains("active")) {
    const keys = $$("#rgb-kb-preview .kb-key");
    const mode = app.lighting.mode;
    const bright = app.lighting.brightness / 5;
    const spd = 0.4 + app.lighting.speed * 0.45;
    const tSec = (ts / 1000) * spd;
    const dir = app.lighting.direction === 1 ? -1 : 1;
    const [r, g, b] = hexToRgbTuple(app.lighting.color);

    keys.forEach((el, i) => {
      const k = app.keys[i];
      if (!k) return;
      if (mode === 0 || bright <= 0.01) {
        el.style.boxShadow = "inset 0 -2px 0 rgba(0,0,0,0.5)";
        el.style.borderColor = "rgba(255,255,255,0.08)";
        el.style.color = "rgba(255,255,255,0.45)";
        return;
      }

      let col;
      let glow = bright;
      if (mode === 0x08 || mode === 0x06 || app.lighting.rainbow) {
        const nx = k.x / 600;
        const ny = k.y / 240;
        let hue = (tSec * 70) % 360;
        if (mode === 0x0B || mode === 0x10 || mode === 0x0C) {
          hue = (nx * 300 - tSec * 90 * dir + 720) % 360;
        } else if (mode === 0x0A) {
          hue = (ny * 300 - tSec * 90 * dir + 720) % 360;
        } else if (mode === 0x12) {
          hue = ((nx + ny) * 200 - tSec * 90 * dir + 720) % 360;
        } else if (mode === 0x09 || mode === 0x0F || mode === 0x0D) {
          const dist = Math.hypot(nx - 0.5, ny - 0.5);
          hue = (dist * 420 - tSec * 110 + 720) % 360;
        } else if (mode === 0x06 || mode === 0x04) {
          hue = (i * 37 + tSec * 80) % 360;
        }
        if (mode === 0x07 || mode === 0x11) {
          glow *= 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(tSec * 2.2));
        }
        col = hslToCss(hue, 95, 58, glow);
      } else {
        if (mode === 0x07 || mode === 0x11) {
          glow *= 0.2 + 0.8 * (0.5 + 0.5 * Math.sin(tSec * 2.2));
        } else if (mode === 0x0B || mode === 0x10 || mode === 0x0A) {
          const pos = mode === 0x0A ? k.y / 240 : k.x / 600;
          glow *= 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(pos * 6 - tSec * 3 * dir));
        } else if (mode === 0x04 || mode === 0x05) {
          glow *= 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(tSec * 4 + i * 1.9));
        }
        col = `rgba(${r}, ${g}, ${b}, ${glow.toFixed(2)})`;
      }

      el.style.borderColor = col;
      el.style.boxShadow = `0 0 ${Math.round(12 * glow)}px ${col}, inset 0 -2px 0 rgba(0,0,0,0.35)`;
      el.style.color = "#fff";
    });
  }
  requestAnimationFrame(animateRgbPreview);
}

/* ---------- TAB 2: PER-KEY RGB ---------- */

function buildPerKeyUI() {
  renderKeyboardKeys("#pk-kb-editor", true);
  window.addEventListener("mouseup", () => {
    app.pkDrawing = false;
    app.pixelDrawing = false;
  });

  if (Object.keys(app.perKey.colors).length === 0) {
    applyPerKeyPreset("cyberpunk");
  } else {
    refreshPerKeyVisuals();
  }

  $("#pk-brightness").value = app.perKey.brightness || 5;
  $("#pk-brightness-val").textContent = app.perKey.brightness || 5;
  $("#pk-brightness").addEventListener("input", (e) => {
    app.perKey.brightness = Number(e.target.value);
    $("#pk-brightness-val").textContent = app.perKey.brightness;
  });

  $$("#tab-perkey .segmented .seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      $$("#tab-perkey .segmented .seg-btn").forEach((x) => x.classList.remove("active"));
      b.classList.add("active");
      app.pkTool = b.dataset.tool;
    });
  });

  $("#pk-color").addEventListener("input", (e) => {
    app.pkColor = e.target.value.toUpperCase();
    $("#pk-color-hex").value = app.pkColor;
  });
  $("#pk-color-hex").addEventListener("change", (e) => {
    const val = e.target.value.trim();
    if (/^#[0-9A-Fa-f]{6}$/.test(val)) {
      app.pkColor = val.toUpperCase();
      $("#pk-color").value = app.pkColor;
    }
  });

  $$("[data-zone]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const z = btn.dataset.zone;
      app.keys.forEach((k) => {
        if ((z === "wasd" && k.wasd) || k.cat === z) {
          app.perKey.colors[String(k.idx)] = app.pkColor;
        }
      });
      refreshPerKeyVisuals();
    });
  });

  $$("[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => applyPerKeyPreset(btn.dataset.preset));
  });

  $("#btn-apply-perkey").addEventListener("click", uploadPerKeyNow);
}

function handlePerKeyClick(idx) {
  const key = String(idx);
  if (app.pkTool === "brush") {
    app.perKey.colors[key] = app.pkColor;
  } else if (app.pkTool === "eraser") {
    app.perKey.colors[key] = "#000000";
  } else if (app.pkTool === "eyedropper") {
    const c = app.perKey.colors[key] || "#000000";
    app.pkColor = c;
    $("#pk-color").value = c;
    $("#pk-color-hex").value = c;
    toast(`${t("toast_color_picked")} ${c}`);
    return;
  } else if (app.pkTool === "bucket") {
    app.keys.forEach((k) => {
      app.perKey.colors[String(k.idx)] = app.pkColor;
    });
  }
  refreshPerKeyVisuals();
}

function lerpHex(hexA, hexB, f) {
  const [r1, g1, b1] = hexToRgbTuple(hexA);
  const [r2, g2, b2] = hexToRgbTuple(hexB);
  const r = Math.round(r1 + (r2 - r1) * f);
  const g = Math.round(g1 + (g2 - g1) * f);
  const b = Math.round(b1 + (b2 - b1) * f);
  return "#" + [r, g, b].map((x) => x.toString(16).padStart(2, "0")).join("").toUpperCase();
}

function applyPerKeyPreset(name) {
  const rows = ["#FF2A55", "#FF8C00", "#F0DC00", "#00E676", "#00B4FF", "#AA3CFF"];
  app.keys.forEach((k) => {
    let c = "#00E5FF";
    if (name === "cyberpunk") {
      c = k.wasd ? "#00FFF0" : k.cat === "arrow" ? "#FFDC00" : (k.cat === "mod" || k.cat === "func" || k.cat === "nav") ? "#FF008C" : "#00AAFF";
    } else if (name === "gamer") {
      c = k.wasd ? "#FF2A55" : k.cat === "arrow" ? "#FFC800" : k.cat === "func" ? "#785AFF" : k.cat === "num" ? "#00DCA0" : "#1E50A0";
    } else if (name === "gradient") {
      const f = Math.max(0, Math.min(1, (k.x - 10) / 574));
      c = lerpHex("#FF3278", "#00D2FF", f);
    } else if (name === "rainbow") {
      c = rows[k.row] || "#AA3CFF";
    } else if (name === "ice") {
      const f = Math.max(0, Math.min(1, (k.y - 10) / 210));
      c = lerpHex("#E0FAFF", "#0077FF", f);
    } else if (name === "fire") {
      const f = Math.max(0, Math.min(1, (k.y - 10) / 210));
      c = lerpHex("#FFEE55", "#FF1E00", f);
    } else if (name === "white") {
      c = "#FFFFFF";
    } else if (name === "off") {
      c = "#000000";
    }
    app.perKey.colors[String(k.idx)] = c;
  });
  refreshPerKeyVisuals();
}

function refreshPerKeyVisuals() {
  $$("#pk-kb-editor .kb-key").forEach((el) => {
    const c = app.perKey.colors[el.dataset.idx] || "#000000";
    if (c === "#000000") {
      el.style.borderColor = "rgba(255,255,255,0.1)";
      el.style.boxShadow = "inset 0 -2px 0 rgba(0,0,0,0.45)";
      el.style.background = "#141824";
    } else {
      el.style.borderColor = c;
      el.style.boxShadow = `0 0 11px ${c}, inset 0 -2px 0 rgba(0,0,0,0.35)`;
      el.style.background = "#1e2538";
    }
  });
}

async function uploadPerKeyNow() {
  try {
    await apiPost("/api/per-key", app.perKey);
    startProgressPolling("pk");
  } catch (e) {
    toast(e.message, "err");
  }
}

/* ---------- TAB 3: TFT SCREEN STUDIO ---------- */

function buildScreenUI() {
  const dz = $("#dropzone");
  const fileInput = $("#media-file-input");

  dz.addEventListener("click", () => fileInput.click());
  dz.addEventListener("dragover", (e) => {
    e.preventDefault();
    dz.classList.add("dragover");
  });
  dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
  dz.addEventListener("drop", (e) => {
    e.preventDefault();
    dz.classList.remove("dragover");
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      loadMediaFile(e.dataTransfer.files[0]);
    }
  });
  fileInput.addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) {
      loadMediaFile(e.target.files[0]);
    }
  });

  const mediaIds = ["#media-fit", "#media-bg", "#media-bright", "#media-contrast", "#media-speed", "#media-maxframes"];
  mediaIds.forEach((id) => {
    $(id).addEventListener("input", () => {
      $("#media-bg-label").textContent = $("#media-bg").value.toUpperCase();
      $("#media-bright-val").textContent = `${Math.round(Number($("#media-bright").value) * 100)}%`;
      $("#media-contrast-val").textContent = `${Math.round(Number($("#media-contrast").value) * 100)}%`;
      $("#media-speed-val").textContent = `${Number($("#media-speed").value).toFixed(1)}×`;
      $("#media-maxframes-val").textContent = $("#media-maxframes").value;
    });
    $(id).addEventListener("change", () => {
      if (app.mediaBase64) requestMediaPreview();
    });
  });

  $$("#proc-kind-grid .proc-card").forEach((c) => {
    c.addEventListener("click", () => {
      $$("#proc-kind-grid .proc-card").forEach((x) => x.classList.remove("active"));
      c.classList.add("active");
      app.procKind = c.dataset.kind;
      generateProceduralPreview();
    });
  });
  $("#proc-frames").addEventListener("input", (e) => ($("#proc-frames-val").textContent = e.target.value));
  $("#proc-fps").addEventListener("input", (e) => ($("#proc-fps-val").textContent = e.target.value));
  $("#btn-gen-proc").addEventListener("click", generateProceduralPreview);
  $("#btn-gen-text").addEventListener("click", generateTextPreview);

  buildPixelCanvas();
  $("#btn-gen-pixel").addEventListener("click", generatePixelPreview);

  $("#btn-sync-clock").addEventListener("click", syncClockNow);
  $("#btn-upload-screen").addEventListener("click", uploadScreenNow);
}

function loadMediaFile(file) {
  const reader = new FileReader();
  reader.onload = () => {
    app.mediaBase64 = reader.result;
    app.mediaFileName = file.name;
    $("#dropzone-title").textContent = `${t("dz_loaded")} ${file.name}`;
    requestMediaPreview();
  };
  reader.readAsDataURL(file);
}

async function requestMediaPreview() {
  if (!app.mediaBase64) return;
  try {
    const res = await apiPost("/api/screen/preview-media", {
      data_base64: app.mediaBase64,
      fit_mode: $("#media-fit").value,
      bg_hex: $("#media-bg").value,
      brightness: Number($("#media-bright").value),
      contrast: Number($("#media-contrast").value),
      sharpness: 1.0,
      speed_mult: Number($("#media-speed").value),
      max_frames: Number($("#media-maxframes").value),
    });
    updateTftPreview(res);
  } catch (e) {
    toast(e.message, "err");
  }
}

async function generateProceduralPreview() {
  try {
    const res = await apiPost("/api/screen/preview-procedural", {
      kind: app.procKind,
      primary_hex: $("#proc-c1").value,
      secondary_hex: $("#proc-c2").value,
      bg_hex: $("#proc-bg").value,
      frame_count: Number($("#proc-frames").value),
      fps: Number($("#proc-fps").value),
    });
    updateTftPreview(res);
  } catch (e) {
    toast(e.message, "err");
  }
}

async function generateTextPreview() {
  try {
    const res = await apiPost("/api/screen/preview-procedural", {
      kind: "text_banner",
      text: $("#txt-title").value,
      subtext: $("#txt-sub").value,
      primary_hex: $("#txt-c1").value,
      secondary_hex: $("#txt-c2").value,
      bg_hex: $("#txt-bg").value,
      frame_count: 24,
      fps: 12,
    });
    updateTftPreview(res);
  } catch (e) {
    toast(e.message, "err");
  }
}

function buildPixelCanvas() {
  const canvas = $("#pixel-canvas");
  canvas.innerHTML = "";
  for (let y = 0; y < 16; y++) {
    for (let x = 0; x < 16; x++) {
      const cell = document.createElement("div");
      cell.className = "px-cell";
      cell.dataset.x = x;
      cell.dataset.y = y;
      cell.style.background = app.pixelGrid[y][x];
      const paint = () => {
        const col = app.pixelErase ? "#000000" : $("#px-color").value;
        app.pixelGrid[y][x] = col;
        cell.style.background = col;
        if ($("#px-mirror").checked) {
          const mx = 15 - x;
          app.pixelGrid[y][mx] = col;
          const mCell = canvas.children[y * 16 + mx];
          if (mCell) mCell.style.background = col;
        }
      };
      cell.addEventListener("mousedown", (e) => {
        e.preventDefault();
        app.pixelDrawing = true;
        paint();
      });
      cell.addEventListener("mouseenter", () => {
        if (app.pixelDrawing) paint();
      });
      canvas.appendChild(cell);
    }
  }

  $("#px-mode-draw").addEventListener("click", () => {
    app.pixelErase = false;
    $("#px-mode-draw").classList.add("active");
    $("#px-mode-erase").classList.remove("active");
  });
  $("#px-mode-erase").addEventListener("click", () => {
    app.pixelErase = true;
    $("#px-mode-erase").classList.add("active");
    $("#px-mode-draw").classList.remove("active");
  });
  $("#px-fill").addEventListener("click", () => {
    const col = $("#px-color").value;
    for (let y = 0; y < 16; y++) {
      for (let x = 0; x < 16; x++) {
        app.pixelGrid[y][x] = col;
        canvas.children[y * 16 + x].style.background = col;
      }
    }
  });
  $("#px-clear").addEventListener("click", () => {
    for (let y = 0; y < 16; y++) {
      for (let x = 0; x < 16; x++) {
        app.pixelGrid[y][x] = "#000000";
        canvas.children[y * 16 + x].style.background = "#000000";
      }
    }
  });
}

async function generatePixelPreview() {
  try {
    const res = await apiPost("/api/screen/preview-pixel", { grid: app.pixelGrid });
    updateTftPreview(res);
  } catch (e) {
    toast(e.message, "err");
  }
}

function updateTftPreview(res) {
  const img = $("#tft-preview-img");
  img.src = res.preview;
  img.classList.remove("hidden");
  $("#tft-placeholder").classList.add("hidden");
  $("#tft-meta-frames").textContent = res.frame_count;
  $("#tft-meta-size").textContent = `${res.size_kb} KB`;
}

async function syncClockNow() {
  try {
    await apiPost("/api/clock/sync");
    toast(t("toast_clock_ok"));
  } catch (e) {
    toast(e.message, "err");
  }
}

async function uploadScreenNow() {
  try {
    const slotId = Number($("#tft-slot").value || 1);
    await apiPost("/api/screen/upload", { slot_id: slotId });
    startProgressPolling("screen");
  } catch (e) {
    toast(e.message, "err");
  }
}

function startProgressPolling(prefix) {
  const wrap = $(`#${prefix}-progress-wrap`);
  const bar = $(`#${prefix}-progress-bar`);
  const pctEl = $(`#${prefix}-progress-pct`);
  const msgEl = $(`#${prefix}-progress-msg`);
  wrap.classList.remove("hidden");
  bar.style.width = "2%";
  pctEl.textContent = "2%";
  msgEl.textContent = "...";

  clearInterval(app.taskPoller);
  app.taskPoller = setInterval(async () => {
    try {
      const tk = await apiGet("/api/task");
      const p = Math.max(0, Math.min(100, tk.percent || 0));
      bar.style.width = `${p}%`;
      pctEl.textContent = `${p}%`;
      msgEl.textContent = tk.message || "";

      if (!tk.running && tk.done) {
        clearInterval(app.taskPoller);
        if (tk.error) {
          toast(tk.error, "err");
        } else {
          toast(tk.message || t("toast_done"));
        }
        setTimeout(() => wrap.classList.add("hidden"), 2500);
      }
    } catch {
      clearInterval(app.taskPoller);
    }
  }, 220);
}

/* ---------- TAB 4: ROTARY KNOB ---------- */

function knobActionLabel(id) {
  const found = app.knobActions.find((a) => a.id === id);
  if (!found) return id;
  return app.lang === "en" ? found.en : found.it;
}

function populateKnobSelects() {
  ["#knob-cw", "#knob-ccw", "#knob-press"].forEach((sel) => {
    const el = $(sel);
    if (!el) return;
    el.innerHTML = "";
    app.knobActions.forEach((a) => {
      const opt = document.createElement("option");
      opt.value = a.id;
      opt.textContent = app.lang === "en" ? a.en : a.it;
      el.appendChild(opt);
    });
  });
}

function syncKnobUI() {
  if (!$("#knob-cw")) return;
  $("#knob-cw").value = app.knob.cw || "vol_up";
  $("#knob-ccw").value = app.knob.ccw || "vol_down";
  $("#knob-press").value = app.knob.press || "vol_mute";

  $("#knob-lbl-cw").textContent = knobActionLabel(app.knob.cw);
  $("#knob-lbl-ccw").textContent = knobActionLabel(app.knob.ccw);
  $("#knob-lbl-press").textContent = knobActionLabel(app.knob.press);

  $$("#knob-presets-row .chip").forEach((c) => {
    c.classList.toggle("active", c.dataset.kpreset === app.knob.preset);
  });

  const pill = $("#knob-status-pill");
  const txt = $("#knob-status-text");
  pill.className = "status-pill";
  if (app.knob.enabled) {
    pill.classList.add("status-ok");
    txt.textContent = t("knob_state_active");
  } else {
    txt.textContent = t("knob_state_default");
  }

  const supported = app.knob.supported !== false && app.platform === "win32";
  $("#knob-platform-note").classList.toggle("hidden", supported);
  $("#btn-apply-knob").disabled = !supported;
}

function buildKnobUI() {
  populateKnobSelects();

  $$("#knob-presets-row .chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pName = btn.dataset.kpreset;
      const p = app.knobPresets[pName];
      if (!p) return;
      app.knob.preset = pName;
      app.knob.cw = p.cw;
      app.knob.ccw = p.ccw;
      app.knob.press = p.press;
      syncKnobUI();
    });
  });

  ["#knob-cw", "#knob-ccw", "#knob-press"].forEach((sel) => {
    $(sel).addEventListener("change", () => {
      app.knob.cw = $("#knob-cw").value;
      app.knob.ccw = $("#knob-ccw").value;
      app.knob.press = $("#knob-press").value;
      app.knob.preset = "custom";
      syncKnobUI();
    });
  });

  $("#btn-apply-knob").addEventListener("click", async () => {
    const isDefault =
      app.knob.cw === "vol_up" && app.knob.ccw === "vol_down" && app.knob.press === "vol_mute";
    try {
      const res = await apiPost("/api/knob", {
        enabled: !isDefault,
        preset: isDefault ? "default" : app.knob.preset,
        cw: app.knob.cw,
        ccw: app.knob.ccw,
        press: app.knob.press,
      });
      Object.assign(app.knob, res.knob);
      syncKnobUI();
      toast(isDefault ? t("toast_knob_default") : t("toast_knob_custom"));
    } catch (e) {
      toast(e.message, "err");
    }
  });

  $("#btn-keep-awake").addEventListener("click", async () => {
    app.system.sleep_time = 0;
    syncSystemControlsFromState();
    try {
      await apiPost("/api/system", app.system);
      toast(t("toast_awake_ok"));
    } catch (e) {
      toast(e.message, "err");
    }
  });

  $("#btn-sleep-30").addEventListener("click", async () => {
    app.system.sleep_time = 3;
    syncSystemControlsFromState();
    try {
      await apiPost("/api/system", app.system);
      toast(t("toast_sleep30_ok"));
    } catch (e) {
      toast(e.message, "err");
    }
  });

  syncKnobUI();
}

/* ---------- TAB 5: SYSTEM & PROFILES ---------- */

function buildSystemUI() {
  syncSystemControlsFromState();

  $("#app-language").value = app.lang;
  $("#app-language").addEventListener("change", async (e) => {
    const newLang = e.target.value;
    app.lang = newLang;
    localStorage.setItem("ak820_lang", newLang);
    applyLanguage();
    try {
      await apiPost("/api/preferences", { language: newLang });
    } catch {}
    toast(t("toast_lang_ok"));
  });

  if (app.platform === "win32") {
    $("#win-app-prefs").classList.remove("hidden");
    $("#app-autostart").checked = !!app.autostart;
    $("#app-keep-tray").checked = !!app.keepInTray;

    $("#app-autostart").addEventListener("change", async (e) => {
      const val = e.target.checked;
      try {
        const res = await apiPost("/api/preferences", { autostart: val });
        app.autostart = !!res.autostart;
        toast(app.autostart ? t("toast_autostart_on") : t("toast_autostart_off"));
      } catch (err) {
        e.target.checked = !val;
        toast(err.message, "err");
      }
    });

    $("#app-keep-tray").addEventListener("change", async (e) => {
      const val = e.target.checked;
      try {
        const res = await apiPost("/api/preferences", { keep_in_tray: val });
        app.keepInTray = !!res.keep_in_tray;
        toast(t("toast_tray_ok"));
      } catch (err) {
        e.target.checked = !val;
        toast(err.message, "err");
      }
    });
  }

  $("#sys-response").addEventListener("input", (e) => {
    const lvl = Number(e.target.value);
    app.system.response_level = lvl;
    $("#sys-response-val").textContent = t("resp_lvl")[lvl] || `${lvl}`;
  });

  $("#btn-apply-system").addEventListener("click", async () => {
    app.system = {
      sleep_time: Number($("#sys-sleep").value),
      response_level: Number($("#sys-response").value),
      disable_win: $("#sys-win").checked,
      disable_alt_f4: $("#sys-altf4").checked,
      disable_alt_tab: $("#sys-alttab").checked,
      fn_toggle: $("#sys-fn").checked,
    };
    try {
      await apiPost("/api/system", app.system);
      toast(t("toast_sys_ok"));
    } catch (e) {
      toast(e.message, "err");
    }
  });

  $("#btn-save-profile").addEventListener("click", async () => {
    const name = $("#profile-name").value.trim();
    if (!name) {
      toast(t("toast_prof_name_req"), "err");
      return;
    }
    try {
      const res = await apiPost("/api/profiles/save", {
        name,
        lighting: app.lighting,
        per_key: app.perKey,
        system: app.system,
      });
      app.profiles = res.profiles || [];
      $("#profile-name").value = "";
      renderProfiles();
      toast(t("toast_prof_saved"));
    } catch (e) {
      toast(e.message, "err");
    }
  });
}

function syncSystemControlsFromState() {
  if (!$("#sys-sleep")) return;
  $("#app-language").value = app.lang;
  $("#sys-sleep").value = String(app.system.sleep_time ?? 2);
  const lvl = Number(app.system.response_level ?? 2);
  $("#sys-response").value = String(lvl);
  $("#sys-response-val").textContent = t("resp_lvl")[lvl] || `${lvl}`;
  $("#sys-win").checked = !!app.system.disable_win;
  $("#sys-altf4").checked = !!app.system.disable_alt_f4;
  $("#sys-alttab").checked = !!app.system.disable_alt_tab;
  $("#sys-fn").checked = !!app.system.fn_toggle;
}

function renderProfiles() {
  const list = $("#profiles-list");
  if (!list) return;
  list.innerHTML = "";
  if (!app.profiles.length) {
    list.innerHTML = `<div class="help-text">${escapeHtml(t("prof_empty"))}</div>`;
    return;
  }
  app.profiles.forEach((p) => {
    const row = document.createElement("div");
    row.className = "profile-item";
    row.innerHTML = `
      <div>
        <strong>${escapeHtml(p.name)}</strong>
        <small>${escapeHtml(t("prof_saved_on"))} ${escapeHtml(p.saved_at || "")}</small>
      </div>
      <div class="profile-actions">
        <button class="btn btn-ghost btn-load">${escapeHtml(t("btn_load"))}</button>
        <button class="btn btn-ghost btn-del">🗑️</button>
      </div>
    `;
    row.querySelector(".btn-load").addEventListener("click", async () => {
      if (p.lighting) {
        Object.assign(app.lighting, p.lighting);
        syncRgbControlsFromState();
      }
      if (p.per_key) {
        Object.assign(app.perKey, p.per_key);
        refreshPerKeyVisuals();
      }
      if (p.system) {
        Object.assign(app.system, p.system);
        syncSystemControlsFromState();
      }
      await applyLightingNow(true);
      toast(t("toast_prof_loaded"));
    });
    row.querySelector(".btn-del").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/profiles/delete", { name: p.name });
        app.profiles = res.profiles || [];
        renderProfiles();
        toast(t("toast_prof_deleted"));
      } catch (e) {
        toast(e.message, "err");
      }
    });
    list.appendChild(row);
  });
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* ---------- AUTO-UPDATER ---------- */

function buildUpdateUI() {
  $("#upd-cur-ver").textContent = `v${app.version}`;
  $("#upd-autocheck").checked = !!app.autoCheckUpdates;
  $("#upd-autoinstall").checked = !!app.autoInstallUpdates;

  $("#upd-autocheck").addEventListener("change", async (e) => {
    app.autoCheckUpdates = e.target.checked;
    try {
      await apiPost("/api/preferences", { auto_check_updates: app.autoCheckUpdates });
      toast(t("toast_upd_pref"));
    } catch (err) {
      toast(err.message, "err");
    }
  });

  $("#upd-autoinstall").addEventListener("change", async (e) => {
    app.autoInstallUpdates = e.target.checked;
    try {
      await apiPost("/api/preferences", { auto_install_updates: app.autoInstallUpdates });
      toast(t("toast_upd_pref"));
    } catch (err) {
      toast(err.message, "err");
    }
  });

  $("#btn-check-update").addEventListener("click", () => checkForUpdates(false));
  $("#btn-install-update").addEventListener("click", startSelfUpdate);
  $("#btn-banner-update").addEventListener("click", startSelfUpdate);
  $("#btn-banner-close").addEventListener("click", () => $("#update-banner").classList.add("hidden"));
  renderUpdateUI();
}

function renderUpdateUI() {
  const curEl = $("#upd-cur-ver");
  if (!curEl) return;
  curEl.textContent = `v${app.version}`;

  const info = app.updateInfo;
  const banner = $("#update-banner");
  const badge = $("#upd-status-badge");
  const installBtn = $("#btn-install-update");
  const bannerBtn = $("#btn-banner-update");

  if (!info || info.ok === false) {
    badge.textContent = t("upd_idle");
    banner.classList.add("hidden");
    installBtn.classList.add("hidden");
    return;
  }

  if (info.update_available) {
    const verLabel = `v${info.latest_version}`;
    badge.textContent = `${t("upd_avail_short")} ${verLabel}`;
    $("#update-banner-text").textContent = `${t("upd_banner_prefix")} ${verLabel} (v${app.version})`;
    $("#update-banner-link").href = info.release_url || "#";
    banner.classList.remove("hidden");
    const canSelf = !!info.can_self_update;
    installBtn.classList.toggle("hidden", !canSelf);
    bannerBtn.classList.toggle("hidden", !canSelf);
  } else {
    badge.textContent = t("upd_up_to_date");
    banner.classList.add("hidden");
    installBtn.classList.add("hidden");
  }
}

async function checkForUpdates(silent = false) {
  const badge = $("#upd-status-badge");
  if (badge) badge.textContent = t("upd_checking");
  try {
    const info = await apiGet("/api/update/check");
    app.updateInfo = info;
    renderUpdateUI();
    if (!silent) {
      if (info.ok === false) {
        toast(info.error || "Update check failed", "err");
      } else if (info.update_available) {
        toast(`${t("toast_upd_avail")} v${info.latest_version}`);
      } else {
        toast(t("toast_upd_latest"));
      }
    }
  } catch (e) {
    if (!silent) toast(e.message, "err");
  }
}

async function startSelfUpdate() {
  try {
    await apiPost("/api/update/install", {});
    toast(t("toast_upd_starting"));
    // Switch to Settings tab or show progress bar right there
    $$(".nav-item").forEach((b) => b.classList.toggle("active", b.dataset.tab === "system"));
    $$(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === "tab-system"));
    startProgressPolling("update");
  } catch (e) {
    toast(e.message, "err");
  }
}

init();
