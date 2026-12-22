/* AK820 Studio — Frontend Controller */

const SWATCHES = [
  "#FFFFFF", "#00E5FF", "#3B82F6", "#7C5CFF",
  "#FF00AA", "#FF2A55", "#FF7B00", "#FFD000",
  "#22D38A", "#00FF66", "#FF66C4", "#A855F7"
];

const RESPONSE_LABELS = {
  1: "Livello 1 (2–3 ms)",
  2: "Livello 2 (5–6 ms)",
  3: "Livello 3 (8–9 ms)",
  4: "Livello 4 (13–14 ms)",
  5: "Livello 5 (17–18 ms)",
};

const app = {
  modes: [],
  keys: [],
  device: null,
  lighting: { mode: 0x0B, color: "#00E5FF", rainbow: true, brightness: 5, speed: 3, direction: 0 },
  perKey: { brightness: 5, colors: {} },
  system: { disable_win: false, disable_alt_f4: false, disable_alt_tab: false, fn_toggle: false, sleep_time: 2, response_level: 2 },
  profiles: [],
  pkTool: "brush",
  pkColor: "#00E5FF",
  pkDrawing: false,
  mediaBase64: null,
  procKind: "matrix",
  pixelGrid: Array.from({ length: 16 }, () => Array(16).fill("#000000")),
  pixelDrawing: false,
  pixelErase: false,
  rgbDebounce: null,
  taskPoller: null,
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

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
    throw new Error(data.error || `Errore HTTP ${res.status}`);
  }
  return data;
}

/* ---------- Init ---------- */

async function init() {
  setupNavigation();
  setupClockTicker();

  const meta = await apiGet("/api/meta");
  app.modes = meta.modes;
  app.keys = meta.keys;
  if (meta.state) {
    if (meta.state.lighting) Object.assign(app.lighting, meta.state.lighting);
    if (meta.state.per_key) Object.assign(app.perKey, meta.state.per_key);
    if (meta.state.system) Object.assign(app.system, meta.state.system);
    if (meta.state.profiles) app.profiles = meta.state.profiles;
  }

  buildRgbUI();
  buildPerKeyUI();
  buildScreenUI();
  buildSystemUI();
  renderProfiles();

  await refreshDeviceStatus();
  setInterval(() => refreshDeviceStatus(true), 8000);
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
    toast("Stato tastiera aggiornato.");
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

async function refreshDeviceStatus(silent = false) {
  try {
    const st = await apiGet("/api/status");
    app.device = st;
    const pill = $("#conn-pill");
    const text = $("#conn-text");
    const battPill = $("#batt-pill");
    const hint = $("#mode-hint-text");
    const wirelessNote = $("#wireless-screen-note");

    pill.className = "status-pill";
    if (st.connected && st.mode === "usb") {
      pill.classList.add("status-ok");
      text.textContent = `Connessa • Cavo USB (${st.vid_pid})`;
      battPill.classList.add("hidden");
      wirelessNote.classList.add("hidden");
      hint.textContent = "Modalità USB cablata: tutte le funzioni (incluso schermino GIF ad alta velocità) sono attive.";
    } else if (st.connected && st.mode === "wireless_24g") {
      if (st.awake === false) {
        pill.classList.add("status-warn");
        text.textContent = `2.4 GHz • In standby (${st.vid_pid})`;
        hint.textContent = "Ricevitore 2.4 GHz collegato, tastiera in risparmio energetico: premi un tasto per svegliarla prima di inviare comandi.";
      } else {
        pill.classList.add("status-ok");
        text.textContent = `Connessa • 2.4 GHz (${st.vid_pid})`;
        hint.textContent = "Connessa via dongle 2.4 GHz. RGB e orologio sono istantanei; per GIF lunghe sullo schermino usa il cavo USB-C.";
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
      text.textContent = "Solo Bluetooth (non configurabile)";
      battPill.classList.add("hidden");
      hint.textContent = "In Bluetooth la tastiera non accetta comandi RGB/Schermino. Passa al dongle 2.4 GHz o al cavo USB-C.";
    } else {
      pill.classList.add("status-err");
      text.textContent = "Tastiera non trovata";
      battPill.classList.add("hidden");
      hint.textContent = "Collega la AJAZZ AK820 Pro tramite cavo USB-C o ricevitore 2.4 GHz e premi Aggiorna.";
    }
  } catch (e) {
    if (!silent) toast("Errore controllo dispositivo: " + e.message, "err");
  }
}

/* ---------- Virtual Keyboard Renderer ---------- */

function renderKeyboardKeys(containerId, interactive = false) {
  const container = $(containerId);
  const scale = 1.2; // 640x260 -> 768x312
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

function buildRgbUI() {
  renderKeyboardKeys("#rgb-kb-preview", false);

  const modesGrid = $("#modes-grid");
  app.modes.forEach((m) => {
    const b = document.createElement("button");
    b.className = "mode-btn";
    b.dataset.mode = m.id;
    b.textContent = m.label;
    b.addEventListener("click", () => {
      app.lighting.mode = m.id;
      syncRgbControlsFromState();
      maybeAutoApplyRgb();
    });
    modesGrid.appendChild(b);
  });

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
    $("#dir-btn-0").textContent = "↓ Giù";
    $("#dir-btn-1").textContent = "↑ Su";
  } else {
    $("#dir-btn-0").textContent = "→ Destra";
    $("#dir-btn-1").textContent = "← Sinistra";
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
    if (!silent) toast("Illuminazione RGB applicata alla tastiera!");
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
    const t = (ts / 1000) * spd;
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
        let hue = (t * 70) % 360;
        if (mode === 0x0B || mode === 0x10 || mode === 0x0C) {
          hue = (nx * 300 - t * 90 * dir + 720) % 360;
        } else if (mode === 0x0A) {
          hue = (ny * 300 - t * 90 * dir + 720) % 360;
        } else if (mode === 0x12) {
          hue = ((nx + ny) * 200 - t * 90 * dir + 720) % 360;
        } else if (mode === 0x09 || mode === 0x0F || mode === 0x0D) {
          const dist = Math.hypot(nx - 0.5, ny - 0.5);
          hue = (dist * 420 - t * 110 + 720) % 360;
        } else if (mode === 0x06 || mode === 0x04) {
          hue = ((i * 37 + t * 80) % 360);
        }
        if (mode === 0x07 || mode === 0x11) {
          glow *= 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(t * 2.2));
        }
        col = hslToCss(hue, 95, 58, glow);
      } else {
        if (mode === 0x07 || mode === 0x11) {
          glow *= 0.2 + 0.8 * (0.5 + 0.5 * Math.sin(t * 2.2));
        } else if (mode === 0x0B || mode === 0x10 || mode === 0x0A) {
          const pos = mode === 0x0A ? k.y / 240 : k.x / 600;
          glow *= 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(pos * 6 - t * 3 * dir));
        } else if (mode === 0x04 || mode === 0x05) {
          glow *= 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(t * 4 + i * 1.9));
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

  // Ensure default colors exist if empty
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
    toast(`Colore prelevato: ${c}`);
    return;
  } else if (app.pkTool === "bucket") {
    app.keys.forEach((k) => {
      app.perKey.colors[String(k.idx)] = app.pkColor;
    });
  }
  refreshPerKeyVisuals();
}

function lerpHex(hexA, hexB, t) {
  const [r1, g1, b1] = hexToRgbTuple(hexA);
  const [r2, g2, b2] = hexToRgbTuple(hexB);
  const r = Math.round(r1 + (r2 - r1) * t);
  const g = Math.round(g1 + (g2 - g1) * t);
  const b = Math.round(b1 + (b2 - b1) * t);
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
      const t = Math.max(0, Math.min(1, (k.x - 10) / 574));
      c = lerpHex("#FF3278", "#00D2FF", t);
    } else if (name === "rainbow") {
      c = rows[k.row] || "#AA3CFF";
    } else if (name === "ice") {
      const t = Math.max(0, Math.min(1, (k.y - 10) / 210));
      c = lerpHex("#E0FAFF", "#0077FF", t);
    } else if (name === "fire") {
      const t = Math.max(0, Math.min(1, (k.y - 10) / 210));
      c = lerpHex("#FFEE55", "#FF1E00", t);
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
  // Dropzone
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

  // Media option listeners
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

  // Procedural cards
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

  // Text banner
  $("#btn-gen-text").addEventListener("click", generateTextPreview);

  // Pixel art 16x16
  buildPixelCanvas();
  $("#btn-gen-pixel").addEventListener("click", generatePixelPreview);

  // Upload & clock
  $("#btn-sync-clock").addEventListener("click", syncClockNow);
  $("#btn-upload-screen").addEventListener("click", uploadScreenNow);
}

function loadMediaFile(file) {
  const reader = new FileReader();
  reader.onload = () => {
    app.mediaBase64 = reader.result;
    $("#dropzone strong").textContent = `File caricato: ${file.name}`;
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
    toast("Errore elaborazione immagine: " + e.message, "err");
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
    toast("Errore generazione animazione: " + e.message, "err");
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
    toast("Errore generazione testo: " + e.message, "err");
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
    toast("Errore anteprima pixel art: " + e.message, "err");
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
    const res = await apiPost("/api/clock/sync");
    toast(res.message || "Orologio sincronizzato!");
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
  msgEl.textContent = "Avvio...";

  clearInterval(app.taskPoller);
  app.taskPoller = setInterval(async () => {
    try {
      const t = await apiGet("/api/task");
      const p = Math.max(0, Math.min(100, t.percent || 0));
      bar.style.width = `${p}%`;
      pctEl.textContent = `${p}%`;
      msgEl.textContent = t.message || "";

      if (!t.running && t.done) {
        clearInterval(app.taskPoller);
        if (t.error) {
          toast(t.error, "err");
        } else {
          toast(t.message || "Operazione completata!");
        }
        setTimeout(() => wrap.classList.add("hidden"), 2500);
      }
    } catch {
      clearInterval(app.taskPoller);
    }
  }, 220);
}

/* ---------- TAB 4: SYSTEM & PROFILES ---------- */

function buildSystemUI() {
  syncSystemControlsFromState();

  $("#sys-response").addEventListener("input", (e) => {
    const lvl = Number(e.target.value);
    app.system.response_level = lvl;
    $("#sys-response-val").textContent = RESPONSE_LABELS[lvl] || `Livello ${lvl}`;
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
      const res = await apiPost("/api/system", app.system);
      toast(res.message || "Impostazioni salvate!");
    } catch (e) {
      toast(e.message, "err");
    }
  });

  $("#btn-save-profile").addEventListener("click", async () => {
    const name = $("#profile-name").value.trim();
    if (!name) {
      toast("Inserisci un nome per il profilo.", "err");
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
      toast(`Profilo "${name}" salvato!`);
    } catch (e) {
      toast(e.message, "err");
    }
  });
}

function syncSystemControlsFromState() {
  $("#sys-sleep").value = String(app.system.sleep_time ?? 2);
  const lvl = Number(app.system.response_level ?? 2);
  $("#sys-response").value = String(lvl);
  $("#sys-response-val").textContent = RESPONSE_LABELS[lvl] || `Livello ${lvl}`;
  $("#sys-win").checked = !!app.system.disable_win;
  $("#sys-altf4").checked = !!app.system.disable_alt_f4;
  $("#sys-alttab").checked = !!app.system.disable_alt_tab;
  $("#sys-fn").checked = !!app.system.fn_toggle;
}

function renderProfiles() {
  const list = $("#profiles-list");
  list.innerHTML = "";
  if (!app.profiles.length) {
    list.innerHTML = `<div class="help-text">Nessun profilo salvato. Crea il tuo primo preset qui sopra!</div>`;
    return;
  }
  app.profiles.forEach((p) => {
    const row = document.createElement("div");
    row.className = "profile-item";
    row.innerHTML = `
      <div>
        <strong>${escapeHtml(p.name)}</strong>
        <small>Salvato il ${escapeHtml(p.saved_at || "")}</small>
      </div>
      <div class="profile-actions">
        <button class="btn btn-ghost btn-load">Carica</button>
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
      toast(`Profilo "${p.name}" caricato e applicato!`);
    });
    row.querySelector(".btn-del").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/profiles/delete", { name: p.name });
        app.profiles = res.profiles || [];
        renderProfiles();
        toast(`Profilo "${p.name}" eliminato.`);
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

init();
