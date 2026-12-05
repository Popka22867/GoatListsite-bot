const API = window.location.origin && window.location.origin.startsWith("http")
  ? window.location.origin
  : "https://goatlistsite.onrender.com";
const ADMIN_ID = 6795794125;
const STORAGE_KEY = "goatfiles_session_user";
const PREFS_KEY = "goatfiles_ui_prefs_v4";
const FAVS_KEY = "goatfiles_favs_v1";
const VISITOR_KEY = "goatfiles_visitor_id_v1";

const SUPPORTED_LANGS = ["ru", "uk", "en", "ja"];

const GRADIENT_PRESETS = {
  aurora: { c1: "#a873ff", c2: "#22d3ee" },
  sunset: { c1: "#f43f5e", c2: "#f59e0b" },
  cyber: { c1: "#10b981", c2: "#38bdf8" },
};

const I18N = {
  ru: {
    gateSub: "Для доступа к библиотеке подтвердите вход в боте и введите капчу из 8 символов.",
    gateStart: "Войти через Telegram",
    sortLabel: "Сортировка:",
    sortNew: "Сначала новые",
    sortDownloads: "По скачиваниям",
    sortName: "По названию (А-Я)",
    dockLibrary: "Library",
    dockSettings: "Settings",
    settingsHeading: "Settings",
    langSection: "Язык / Language",
    langLabel: "Выберите язык (RU / UK / EN / JA)",
    animSection: "Анимации и звёздочки",
    animToggle: "Включить анимации",
    sparklesToggle: "Звёздочки и искры на фоне",
    speedLabel: "Скорость переходов",
    compactLabel: "Плотность карточек",
    customSection: "Свой цвет, градиент и поиск",
    accentLabel: "Пресет цвета",
    customColor1Label: "Свой цвет 1",
    customColor2Label: "Свой цвет 2 (градиент)",
    gradientPresetLabel: "Пресет градиента",
    bgThemeLabel: "Фон интерфейса",
    glowToggle: "Свечение фона",
    searchDeepToggle: "Поиск по тегам и функциям",
    copyBtnToggle: "Кнопка копирования ссылки",
    resetStyle: "Сбросить стиль по умолчанию",
    copyLink: "Копировать ссылку",
    copied: "Ссылка скопирована",
    resetDone: "Стиль сброшен",
    notFound: "Софт не найден",
    guestMeta: "Не зарегистрирован",
    onlinePrefix: "Online",
    maxPrefix: "Max",
    fallbackNotice: (orig) => `Язык "${orig}" не поддерживается — автоматически выбран English (EN).`,
  },
  uk: {
    gateSub: "Для доступу до бібліотеки підтвердьте вхід у боті та введіть капчу з 8 символів.",
    gateStart: "Увійти через Telegram",
    sortLabel: "Сортування:",
    sortNew: "Спочатку нові",
    sortDownloads: "За завантаженнями",
    sortName: "За назвою (А-Я)",
    dockLibrary: "Library",
    dockSettings: "Settings",
    settingsHeading: "Settings",
    langSection: "Мова / Language",
    langLabel: "Оберіть мову (RU / UK / EN / JA)",
    animSection: "Анімації та зірочки",
    animToggle: "Увімкнути анімації",
    sparklesToggle: "Зірочки та іскри на фоні",
    speedLabel: "Швидкість переходів",
    compactLabel: "Щільність карток",
    customSection: "Свій колір, градієнт та пошук",
    accentLabel: "Пресет кольору",
    customColor1Label: "Свій колір 1",
    customColor2Label: "Свій колір 2 (градієнт)",
    gradientPresetLabel: "Пресет градієнта",
    bgThemeLabel: "Фон інтерфейсу",
    glowToggle: "Сяйво фону",
    searchDeepToggle: "Пошук за тегами та функціями",
    copyBtnToggle: "Кнопка копіювання посилання",
    resetStyle: "Скинути стиль за замовчуванням",
    copyLink: "Копіювати посилання",
    copied: "Посилання скопійовано",
    resetDone: "Стиль скинуто",
    notFound: "Софт не знайдено",
    guestMeta: "Не зареєстровано",
    onlinePrefix: "Online",
    maxPrefix: "Max",
    fallbackNotice: (orig) => `Мову "${orig}" не підтримано — автоматично обрано English (EN).`,
  },
  en: {
    gateSub: "Confirm login in Telegram bot and enter the 8-character captcha to access the library.",
    gateStart: "Sign in with Telegram",
    sortLabel: "Sort by:",
    sortNew: "Newest first",
    sortDownloads: "Most downloaded",
    sortName: "Name (A-Z)",
    dockLibrary: "Library",
    dockSettings: "Settings",
    settingsHeading: "Settings",
    langSection: "Language",
    langLabel: "Choose language (RU / UK / EN / JA)",
    animSection: "Animations & Stars",
    animToggle: "Enable animations",
    sparklesToggle: "Background stars & sparkles",
    speedLabel: "Transition speed",
    compactLabel: "Card density",
    customSection: "Custom Color, Gradient & Search",
    accentLabel: "Color preset",
    customColor1Label: "Custom color 1",
    customColor2Label: "Custom color 2 (gradient)",
    gradientPresetLabel: "Gradient preset",
    bgThemeLabel: "Background theme",
    glowToggle: "Ambient glow",
    searchDeepToggle: "Search tags & functions",
    copyBtnToggle: "Copy link button",
    resetStyle: "Reset to default",
    copyLink: "Copy link",
    copied: "Link copied",
    resetDone: "Style reset",
    notFound: "No software found",
    guestMeta: "Not registered",
    onlinePrefix: "Online",
    maxPrefix: "Max",
    fallbackNotice: (orig) => `Language "${orig}" is unsupported — fell back to English (EN).`,
  },
  ja: {
    gateSub: "ライブラリを利用するにはTelegramボットで承認し、8文字の認証コードを入力してください。",
    gateStart: "Telegramでログイン",
    sortLabel: "並び替え:",
    sortNew: "新着順",
    sortDownloads: "ダウンロード数順",
    sortName: "名前順",
    dockLibrary: "Library",
    dockSettings: "Settings",
    settingsHeading: "Settings",
    langSection: "言語 / Language",
    langLabel: "言語を選択 (RU / UK / EN / JA)",
    animSection: "アニメーションと星エフェクト",
    animToggle: "アニメーションを有効化",
    sparklesToggle: "背景の星とスパークル",
    speedLabel: "遷移スピード",
    compactLabel: "カードの密度",
    customSection: "カスタムカラー・グラデーション・検索",
    accentLabel: "カラープリセット",
    customColor1Label: "カスタムカラー 1",
    customColor2Label: "カスタムカラー 2 (グラデ)",
    gradientPresetLabel: "グラデーションプリセット",
    bgThemeLabel: "背景テーマ",
    glowToggle: "背景グロー効果",
    searchDeepToggle: "タグと機能も検索",
    copyBtnToggle: "リンクコピーボタン",
    resetStyle: "デフォルトに戻す",
    copyLink: "リンクをコピー",
    copied: "リンクをコピーしました",
    resetDone: "スタイルをリセットしました",
    notFound: "ソフトが見つかりません",
    guestMeta: "未登録",
    onlinePrefix: "Online",
    maxPrefix: "Max",
    fallbackNotice: (orig) => `言語「${orig}」は未対応のため、English (EN) に切り替えました。`,
  },
};

let selectedOs = "All";
let sortMode = "new";
let searchTerm = "";
let catalogCache = [];
let activeTab = "library";
let pollHandle = null;
let lastFallbackMsg = "";

let gateSessionCode = "";
let settingsSessionCode = "";
let memorySessionUser = null;

const defaultPrefs = {
  lang: "ru",
  animations: true,
  sparkles: true,
  speed: "normal",
  compact: "off",
  accent: "violet",
  customColor1: "#a873ff",
  customColor2: "#22d3ee",
  gradientPreset: "aurora",
  bgTheme: "obsidian",
  glow: true,
  searchDeep: true,
  showCopyBtn: true,
};

function normalizeLang(rawLang) {
  const code = String(rawLang || "").trim().toLowerCase().split("-")[0];
  if (SUPPORTED_LANGS.includes(code)) {
    return { lang: code, fallbackFrom: "" };
  }
  return { lang: "en", fallbackFrom: rawLang || "unknown" };
}

function hexToRgba(hex, alpha) {
  const clean = String(hex || "").replace("#", "").trim();
  if (!/^[0-9a-fA-F]{6}$/.test(clean)) return `rgba(168, 115, 255, ${alpha})`;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

async function parseJsonSafe(res) {
  const rawText = await res.text();
  try {
    return JSON.parse(rawText);
  } catch {
    throw new Error(`Сервер вернул не JSON (${res.status}): ${rawText.slice(0, 120)}`);
  }
}

window.addEventListener("DOMContentLoaded", () => {
  const splash = document.getElementById("splash");
  if (splash) {
    setTimeout(() => {
      splash.classList.add("leave");
      setTimeout(() => splash.remove(), 350);
    }, 450);
  }

  const initialPrefs = loadPrefs();
  applyPrefs(initialPrefs);
  initAppearanceControls();
  initStarfield();
  initGate();
  initDock();
  initCatalogControls();
  initAdminControls();
  initDialog();
  refreshAuthUI();
  startOnlineHeartbeat();
  startMinerStatusSync();
});

function initStarfield() {
  const canvas = document.getElementById("starfieldCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  let stars = [];
  const makeStars = () => {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
    const count = Math.min(48, Math.max(22, Math.floor((canvas.width * canvas.height) / 18000)));
    stars = Array.from({ length: count }, () => ({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      r: 1.4 + Math.random() * 2.4,
      vy: 0.18 + Math.random() * 0.45,
      phase: Math.random() * Math.PI * 2,
      speed: 0.02 + Math.random() * 0.03,
      isStar4: Math.random() > 0.45,
    }));
  };

  const drawFourPointStar = (cx, cy, radius, alpha, color) => {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.globalAlpha = Math.max(0.08, Math.min(0.95, alpha));
    ctx.fillStyle = color;
    ctx.beginPath();
    const inner = radius * 0.28;
    for (let i = 0; i < 8; i++) {
      const rad = i % 2 === 0 ? radius : inner;
      const ang = (i * Math.PI) / 4;
      const px = Math.cos(ang) * rad;
      const py = Math.sin(ang) * rad;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  };

  makeStars();
  window.addEventListener("resize", makeStars);

  const tick = () => {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (document.body.classList.contains("sparkles-on") && !document.body.classList.contains("no-animations")) {
      const styles = getComputedStyle(document.body);
      const c1 = styles.getPropertyValue("--accent-hover").trim() || "#c59bff";
      const c2 = styles.getPropertyValue("--accent-grad-end").trim() || "#22d3ee";

      stars.forEach((s, idx) => {
        s.phase += s.speed;
        s.y -= s.vy;
        if (s.y < -12) {
          s.y = canvas.height + 12;
          s.x = Math.random() * canvas.width;
        }
        const twinkle = 0.5 + 0.5 * Math.sin(s.phase);
        const col = idx % 2 === 0 ? c1 : c2;
        if (s.isStar4) {
          drawFourPointStar(s.x, s.y, s.r * 2.1, twinkle, col);
        } else {
          ctx.save();
          ctx.globalAlpha = 0.25 + twinkle * 0.6;
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(s.x, s.y, s.r * 0.85, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }
      });
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

function getVisitorId() {
  try {
    let vid = localStorage.getItem(VISITOR_KEY);
    if (!vid) {
      vid = `v_${Math.random().toString(36).slice(2, 12)}`;
      localStorage.setItem(VISITOR_KEY, vid);
    }
    return vid;
  } catch {
    return `v_${Math.random().toString(36).slice(2, 12)}`;
  }
}

async function pingPresence() {
  const user = readUser();
  try {
    const res = await fetch(`${API}/api/presence/ping`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        visitor_id: getVisitorId(),
        tg_id: user ? user.id : null,
      }),
    });
    const data = await parseJsonSafe(res);
    if (!res.ok || !data.ok) return;

    const prefs = loadPrefs();
    const dict = I18N[prefs.lang] || I18N.en;
    const cur = Number(data.current_online || 1);
    const max = Number(data.max_online || cur);

    const onlineTextEl = document.getElementById("onlineText");
    const onlineDetailEl = document.getElementById("settingsOnlineDetail");
    if (onlineTextEl) onlineTextEl.textContent = `${dict.onlinePrefix}: ${cur}`;
    if (onlineDetailEl) onlineDetailEl.textContent = `${dict.onlinePrefix}: ${cur} • ${dict.maxPrefix}: ${max}`;
  } catch {}
}

function startOnlineHeartbeat() {
  pingPresence();
  setInterval(pingPresence, 20000);
}

function updateMinerBadge(enabled) {
  const badge = document.getElementById("minerStatusBadge");
  const user = readUser();
  if (!badge) return;
  if (!user || !user.id) {
    badge.classList.add("hidden");
    return;
  }
  badge.classList.remove("hidden");
  badge.classList.toggle("on", Boolean(enabled));
  badge.classList.toggle("off", !enabled);
  badge.textContent = enabled ? "ON" : "OFF";
}

async function syncMinerStatus() {
  const user = readUser();
  if (!user || !user.id) {
    updateMinerBadge(false);
    return;
  }
  try {
    const res = await fetch(`${API}/api/miner/status?tg_id=${encodeURIComponent(user.id)}`);
    const data = await parseJsonSafe(res);
    if (res.ok && data.ok) {
      updateMinerBadge(Boolean(data.miner_enabled));
    }
  } catch {}
}

function startMinerStatusSync() {
  syncMinerStatus();
  setInterval(syncMinerStatus, 15000);
}

function loadPrefs() {
  try {
    const raw = JSON.parse(localStorage.getItem(PREFS_KEY) || "{}");
    const norm = normalizeLang(raw.lang ?? navigator.language ?? "ru");
    if (norm.fallbackFrom) {
      lastFallbackMsg = norm.fallbackFrom;
    }
    return { ...defaultPrefs, ...raw, lang: norm.lang };
  } catch {
    return { ...defaultPrefs };
  }
}

function savePrefs(prefs) {
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
  } catch {}
}

function applyTranslations(langCode) {
  const dict = I18N[langCode] || I18N.en;
  document.documentElement.lang = langCode;

  const setText = (id, txt) => {
    const el = document.getElementById(id);
    if (el) el.textContent = txt;
  };

  setText("gateSubText", dict.gateSub);
  setText("gateStartBtn", dict.gateStart);
  setText("sortLabel", dict.sortLabel);
  setText("dockLibraryLabel", dict.dockLibrary);
  setText("dockSettingsLabel", dict.dockSettings);
  setText("settingsHeading", dict.settingsHeading);
  setText("langSectionTitle", dict.langSection);
  setText("langLabel", dict.langLabel);
  setText("animSectionTitle", dict.animSection);
  setText("animToggleLabel", dict.animToggle);
  setText("sparklesToggleLabel", dict.sparklesToggle);
  setText("speedLabel", dict.speedLabel);
  setText("compactLabel", dict.compactLabel);
  setText("customSectionTitle", dict.customSection);
  setText("accentLabel", dict.accentLabel);
  setText("customColor1Label", dict.customColor1Label);
  setText("customColor2Label", dict.customColor2Label);
  setText("gradientPresetLabel", dict.gradientPresetLabel);
  setText("bgThemeLabel", dict.bgThemeLabel);
  setText("glowToggleLabel", dict.glowToggle);
  setText("searchTagsToggleLabel", dict.searchDeepToggle);
  setText("copyBtnToggleLabel", dict.copyBtnToggle);
  setText("resetAppearanceBtn", dict.resetStyle);

  const sortSelect = document.getElementById("sortSelect");
  if (sortSelect && sortSelect.options.length >= 3) {
    sortSelect.options[0].text = dict.sortNew;
    sortSelect.options[1].text = dict.sortDownloads;
    sortSelect.options[2].text = dict.sortName;
  }

  const fbEl = document.getElementById("langFallbackNote");
  if (fbEl) {
    fbEl.textContent = lastFallbackMsg ? dict.fallbackNotice(lastFallbackMsg) : "";
  }
}

function applyCustomColorAndGradient(prefs) {
  const rootStyle = document.documentElement.style;
  const preset = GRADIENT_PRESETS[prefs.gradientPreset];
  const c1 = preset ? preset.c1 : (prefs.customColor1 || "#a873ff");
  const c2 = preset ? preset.c2 : (prefs.customColor2 || "#22d3ee");

  if (prefs.accent === "custom" || preset) {
    rootStyle.setProperty("--accent", c1);
    rootStyle.setProperty("--accent-hover", c1);
    rootStyle.setProperty("--title-color", c1);
    rootStyle.setProperty("--accent-grad-end", c2);
    rootStyle.setProperty("--accent-soft", hexToRgba(c1, 0.28));
    rootStyle.setProperty("--bg-glow", hexToRgba(c1, 0.25));
    rootStyle.setProperty("--bg-glow-2", hexToRgba(c2, 0.2));
  } else {
    ["--accent", "--accent-hover", "--title-color", "--accent-grad-end", "--accent-soft", "--bg-glow", "--bg-glow-2"]
      .forEach((prop) => rootStyle.removeProperty(prop));
  }
}

function applyPrefs(prefs) {
  const norm = normalizeLang(prefs.lang);
  const effectiveLang = norm.lang;

  document.body.classList.toggle("no-animations", !prefs.animations);
  document.body.classList.toggle("sparkles-on", prefs.sparkles !== false);
  document.body.classList.toggle("glow-on", Boolean(prefs.glow));
  document.body.dataset.accent = prefs.accent || "violet";
  document.body.dataset.bgTheme = prefs.bgTheme || "obsidian";
  document.body.dataset.speed = prefs.speed || "normal";
  document.body.dataset.compact = prefs.compact || "off";

  applyCustomColorAndGradient(prefs);

  const langEl = document.getElementById("langSelect");
  const animEl = document.getElementById("animToggle");
  const sparklesEl = document.getElementById("sparklesToggle");
  const speedEl = document.getElementById("speedSelect");
  const compactEl = document.getElementById("compactSelect");
  const accentEl = document.getElementById("accentSelect");
  const c1El = document.getElementById("customColor1");
  const c2El = document.getElementById("customColor2");
  const gradPresetEl = document.getElementById("gradientPresetSelect");
  const bgEl = document.getElementById("bgThemeSelect");
  const glowEl = document.getElementById("glowToggle");
  const searchDeepEl = document.getElementById("searchDeepToggle");
  const showCopyEl = document.getElementById("showCopyBtnToggle");

  if (langEl) langEl.value = effectiveLang;
  if (animEl) animEl.checked = Boolean(prefs.animations);
  if (sparklesEl) sparklesEl.checked = prefs.sparkles !== false;
  if (speedEl) speedEl.value = prefs.speed || "normal";
  if (compactEl) compactEl.value = prefs.compact || "off";
  if (accentEl) accentEl.value = prefs.accent || "violet";
  if (c1El) c1El.value = prefs.customColor1 || "#a873ff";
  if (c2El) c2El.value = prefs.customColor2 || "#22d3ee";
  if (gradPresetEl) gradPresetEl.value = prefs.gradientPreset || "aurora";
  if (bgEl) bgEl.value = prefs.bgTheme || "obsidian";
  if (glowEl) glowEl.checked = Boolean(prefs.glow);
  if (searchDeepEl) searchDeepEl.checked = Boolean(prefs.searchDeep);
  if (showCopyEl) showCopyEl.checked = Boolean(prefs.showCopyBtn);

  applyTranslations(effectiveLang);
}

function initAppearanceControls() {
  const langEl = document.getElementById("langSelect");
  const animEl = document.getElementById("animToggle");
  const sparklesEl = document.getElementById("sparklesToggle");
  const speedEl = document.getElementById("speedSelect");
  const compactEl = document.getElementById("compactSelect");
  const accentEl = document.getElementById("accentSelect");
  const c1El = document.getElementById("customColor1");
  const c2El = document.getElementById("customColor2");
  const gradPresetEl = document.getElementById("gradientPresetSelect");
  const bgEl = document.getElementById("bgThemeSelect");
  const glowEl = document.getElementById("glowToggle");
  const searchDeepEl = document.getElementById("searchDeepToggle");
  const showCopyEl = document.getElementById("showCopyBtnToggle");
  const resetBtn = document.getElementById("resetAppearanceBtn");

  const onUpdate = (source = "") => {
    const prev = loadPrefs();
    let chosenLang = langEl ? langEl.value : "ru";
    if (source === "lang") {
      const check = normalizeLang(chosenLang);
      lastFallbackMsg = check.fallbackFrom || "";
      chosenLang = check.lang;
    }

    let gradPreset = gradPresetEl ? gradPresetEl.value : "aurora";
    let c1 = c1El ? c1El.value : "#a873ff";
    let c2 = c2El ? c2El.value : "#22d3ee";
    let accent = accentEl ? accentEl.value : "violet";

    if (source === "gradPreset" && GRADIENT_PRESETS[gradPreset]) {
      c1 = GRADIENT_PRESETS[gradPreset].c1;
      c2 = GRADIENT_PRESETS[gradPreset].c2;
      accent = "custom";
    } else if (source === "color") {
      gradPreset = "custom";
      accent = "custom";
    } else if (source === "accent" && accent !== "custom") {
      gradPreset = "custom";
    }

    const next = {
      ...prev,
      lang: chosenLang,
      animations: animEl ? animEl.checked : true,
      sparkles: sparklesEl ? sparklesEl.checked : true,
      speed: speedEl ? speedEl.value : "normal",
      compact: compactEl ? compactEl.value : "off",
      accent,
      customColor1: c1,
      customColor2: c2,
      gradientPreset: gradPreset,
      bgTheme: bgEl ? bgEl.value : "obsidian",
      glow: glowEl ? glowEl.checked : true,
      searchDeep: searchDeepEl ? searchDeepEl.checked : true,
      showCopyBtn: showCopyEl ? showCopyEl.checked : true,
    };
    savePrefs(next);
    applyPrefs(next);
    refreshAuthUI();
    if (activeTab === "library") {
      loadCatalog();
    }
  };

  if (langEl) langEl.addEventListener("change", () => onUpdate("lang"));
  if (accentEl) accentEl.addEventListener("change", () => onUpdate("accent"));
  if (gradPresetEl) gradPresetEl.addEventListener("change", () => onUpdate("gradPreset"));
  [c1El, c2El].forEach((el) => {
    if (el) el.addEventListener("input", () => onUpdate("color"));
  });
  [animEl, sparklesEl, speedEl, compactEl, bgEl, glowEl, searchDeepEl, showCopyEl].forEach((el) => {
    if (el) el.addEventListener("change", () => onUpdate("other"));
  });

  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      lastFallbackMsg = "";
      savePrefs(defaultPrefs);
      applyPrefs(defaultPrefs);
      refreshAuthUI();
      renderCatalog(catalogCache);
      const dict = I18N[defaultPrefs.lang] || I18N.en;
      showToast(dict.resetDone);
    });
  }
}

function loadFavs() {
  try {
    return JSON.parse(localStorage.getItem(FAVS_KEY) || "[]");
  } catch {
    return [];
  }
}

function toggleFav(id) {
  const favs = new Set(loadFavs());
  if (favs.has(id)) favs.delete(id);
  else favs.add(id);
  try {
    localStorage.setItem(FAVS_KEY, JSON.stringify([...favs]));
  } catch {}
  renderCatalog(catalogCache);
}

function readUser() {
  if (memorySessionUser && memorySessionUser.id) {
    return memorySessionUser;
  }
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && parsed.id) {
        memorySessionUser = parsed;
        return parsed;
      }
    }
  } catch {}
  try {
    if (window.name && window.name.startsWith("GOAT_USER:")) {
      const parsed = JSON.parse(window.name.slice("GOAT_USER:".length));
      if (parsed && parsed.id) {
        memorySessionUser = parsed;
        try {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(parsed));
        } catch {}
        return parsed;
      }
    }
  } catch {}
  return null;
}

function writeUser(userObj) {
  if (userObj && userObj.id) {
    memorySessionUser = userObj;
    const serialized = JSON.stringify(userObj);
    try {
      localStorage.setItem(STORAGE_KEY, serialized);
    } catch {}
    try {
      window.name = `GOAT_USER:${serialized}`;
    } catch {}
  } else {
    memorySessionUser = null;
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {}
    try {
      if (window.name && window.name.startsWith("GOAT_USER:")) {
        window.name = "";
      }
    } catch {}
  }
  updateMinerBadge(Boolean(userObj && userObj.miner_enabled));
}

function switchTab(tabName) {
  activeTab = tabName;
  const user = readUser();
  const isLogged = Boolean(user && user.id);
  const gate = document.getElementById("gateScreen");
  const shell = document.getElementById("shell");

  document.querySelectorAll(".dock-tab").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabName);
  });

  if (tabName === "library" && !isLogged) {
    if (shell) shell.classList.add("hidden");
    if (gate) gate.classList.remove("hidden");
    return;
  }

  if (gate) gate.classList.add("hidden");
  if (shell) shell.classList.remove("hidden");

  document.querySelectorAll(".view").forEach((v) => {
    v.classList.toggle("active", v.id === `view-${tabName}`);
  });

  window.scrollTo({ top: 0, behavior: "smooth" });

  if (tabName === "library") {
    loadCatalog();
  }
}

function refreshAuthUI() {
  const user = readUser();
  const isLogged = Boolean(user && user.id);
  const isAdmin = isLogged && Number(user.id) === ADMIN_ID;
  const prefs = loadPrefs();
  const dict = I18N[prefs.lang] || I18N.en;

  const titleEl = document.getElementById("profileTitle");
  const metaEl = document.getElementById("profileMeta");
  const loginBtn = document.getElementById("settingsLoginBtn");
  const logoutBtn = document.getElementById("settingsLogoutBtn");
  const adminBox = document.getElementById("adminSection");
  const protectedArea = document.getElementById("catalogProtectedArea");
  const noticeCard = document.getElementById("authRequiredNotice");
  const gate = document.getElementById("gateScreen");
  const shell = document.getElementById("shell");

  if (titleEl) {
    titleEl.textContent = isLogged ? user.name || "GoatList User" : "GoatList Guest";
  }
  if (metaEl) {
    if (isLogged) {
      const unamePart = user.username && user.username !== "-" ? `${user.username} • ` : "";
      const ipPart = user.last_ip ? ` • IP: ${user.last_ip}` : "";
      metaEl.textContent = `${unamePart}ID: ${user.id}${ipPart}`;
    } else {
      metaEl.textContent = dict.guestMeta;
    }
  }

  if (loginBtn) loginBtn.classList.toggle("hidden", isLogged);
  if (logoutBtn) logoutBtn.classList.toggle("hidden", !isLogged);
  if (adminBox) adminBox.classList.toggle("hidden", !isAdmin);

  if (protectedArea) protectedArea.classList.toggle("catalog-locked", !isLogged);
  if (noticeCard) noticeCard.classList.toggle("hidden", isLogged);

  updateMinerBadge(Boolean(isLogged && user.miner_enabled));

  if (isLogged) {
    if (gate) gate.classList.add("hidden");
    if (shell) shell.classList.remove("hidden");
    document.querySelectorAll(".view").forEach((v) => {
      v.classList.toggle("active", v.id === `view-${activeTab}`);
    });
  } else if (activeTab === "library") {
    if (shell) shell.classList.add("hidden");
    if (gate) gate.classList.remove("hidden");
  }
}

async function beginAuthFlow({ linkBox, captchaBox, botLink, waitText, errEl, onCode }) {
  if (pollHandle) clearInterval(pollHandle);
  if (errEl) errEl.textContent = "";
  if (linkBox) linkBox.classList.remove("hidden");
  if (captchaBox) captchaBox.classList.add("hidden");
  if (waitText) waitText.textContent = "Создание ссылки...";

  try {
    const res = await fetch(`${API}/api/auth/start`, { method: "POST" });
    const data = await parseJsonSafe(res);
    if (!res.ok || !data.ok) throw new Error(data.error || "Ошибка запуска");

    onCode(data.code);
    if (botLink) {
      botLink.href = data.url;
      botLink.textContent = data.url;
    }
    if (waitText) {
      waitText.textContent = "Перейдите по ссылке и нажмите «Да» в боте...";
    }

    pollHandle = setInterval(async () => {
      try {
        const pr = await fetch(`${API}/api/auth/poll/${encodeURIComponent(data.code)}`);
        const pd = await parseJsonSafe(pr);
        if (pd.ok && pd.status === "confirmed") {
          clearInterval(pollHandle);
          if (waitText) {
            waitText.textContent = "Подтверждено! Введите 8 символов капчи из бота:";
          }
          if (captchaBox) captchaBox.classList.remove("hidden");
        }
      } catch {}
    }, 2000);
  } catch (e) {
    if (errEl) errEl.textContent = e.message;
  }
}

async function submitCaptchaFlow({ code, inputEl, errEl, linkBox, captchaBox }) {
  if (errEl) errEl.textContent = "";
  const val = (inputEl ? inputEl.value : "").trim().toUpperCase();

  if (val.length !== 8) {
    if (errEl) errEl.textContent = "Введите ровно 8 символов капчи.";
    return;
  }

  try {
    const res = await fetch(`${API}/api/auth/verify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, captcha: val }),
    });
    const data = await parseJsonSafe(res);
    if (!res.ok || !data.ok) throw new Error(data.error || "Неверная капча");

    const normalizedUser = data.user && data.user.id
      ? data.user
      : { id: Date.now(), name: "GoatList User" };

    writeUser(normalizedUser);
    if (inputEl) inputEl.value = "";
    if (linkBox) linkBox.classList.add("hidden");
    if (captchaBox) captchaBox.classList.add("hidden");
    refreshAuthUI();
    syncMinerStatus();
    switchTab("library");
  } catch (e) {
    if (errEl) errEl.textContent = e.message;
  }
}

function startGateSession() {
  beginAuthFlow({
    linkBox: document.getElementById("gateLinkBox"),
    captchaBox: document.getElementById("gateCaptchaBox"),
    botLink: document.getElementById("gateBotLink"),
    waitText: document.getElementById("gateWaitText"),
    errEl: document.getElementById("gateErr"),
    onCode: (c) => {
      gateSessionCode = c;
    },
  });
}

function initGate() {
  const toSettingsBtn = document.getElementById("gateToSettingsBtn");
  const gateStartBtn = document.getElementById("gateStartBtn");
  const gateVerifyBtn = document.getElementById("gateVerifyBtn");
  const gateInput = document.getElementById("gateCaptchaInput");
  const openGateFromCatalogBtn = document.getElementById("openGateFromCatalogBtn");

  if (toSettingsBtn) {
    toSettingsBtn.addEventListener("click", () => {
      document.getElementById("gateScreen")?.classList.add("hidden");
      document.getElementById("shell")?.classList.remove("hidden");
      switchTab("settings");
    });
  }

  if (gateStartBtn) {
    gateStartBtn.addEventListener("click", startGateSession);
  }

  if (openGateFromCatalogBtn) {
    openGateFromCatalogBtn.addEventListener("click", () => {
      document.getElementById("gateScreen")?.classList.remove("hidden");
      document.getElementById("shell")?.classList.add("hidden");
      startGateSession();
    });
  }

  if (gateVerifyBtn) {
    gateVerifyBtn.addEventListener("click", () => {
      submitCaptchaFlow({
        code: gateSessionCode,
        inputEl: gateInput,
        errEl: document.getElementById("gateErr"),
        linkBox: document.getElementById("gateLinkBox"),
        captchaBox: document.getElementById("gateCaptchaBox"),
      });
    });
  }

  if (gateInput) {
    gateInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        submitCaptchaFlow({
          code: gateSessionCode,
          inputEl: gateInput,
          errEl: document.getElementById("gateErr"),
          linkBox: document.getElementById("gateLinkBox"),
          captchaBox: document.getElementById("gateCaptchaBox"),
        });
      }
    });
  }

  const settingsLoginBtn = document.getElementById("settingsLoginBtn");
  const settingsVerifyBtn = document.getElementById("settingsVerifyBtn");
  const settingsCaptchaInput = document.getElementById("settingsCaptchaInput");
  const settingsLogoutBtn = document.getElementById("settingsLogoutBtn");

  if (settingsLoginBtn) {
    settingsLoginBtn.addEventListener("click", () => {
      beginAuthFlow({
        linkBox: document.getElementById("settingsLinkBox"),
        captchaBox: document.getElementById("settingsCaptchaBox"),
        botLink: document.getElementById("settingsBotLink"),
        waitText: document.getElementById("settingsWaitText"),
        errEl: document.getElementById("settingsAuthErr"),
        onCode: (c) => {
          settingsSessionCode = c;
        },
      });
    });
  }

  if (settingsVerifyBtn) {
    settingsVerifyBtn.addEventListener("click", () => {
      submitCaptchaFlow({
        code: settingsSessionCode,
        inputEl: settingsCaptchaInput,
        errEl: document.getElementById("settingsAuthErr"),
        linkBox: document.getElementById("settingsLinkBox"),
        captchaBox: document.getElementById("settingsCaptchaBox"),
      });
    });
  }

  if (settingsLogoutBtn) {
    settingsLogoutBtn.addEventListener("click", () => {
      writeUser(null);
      refreshAuthUI();
    });
  }
}

function initDock() {
  document.querySelectorAll(".dock-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      if (target) switchTab(target);
    });
  });
}

function initCatalogControls() {
  const searchField = document.getElementById("searchField");
  const clearBtn = document.getElementById("clearFieldBtn");
  const chips = document.querySelectorAll(".chip");
  const chipsBar = document.getElementById("chipsBar");
  const toggleBtn = document.getElementById("toggleChipsBtn");
  const pulseBtn = document.getElementById("pulseBtn");
  const sortSelect = document.getElementById("sortSelect");

  if (searchField) {
    searchField.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
      }
    });

    searchField.addEventListener("input", () => {
      searchTerm = searchField.value.trim();
      if (clearBtn) clearBtn.classList.toggle("hidden", !searchTerm);
      loadCatalog();
    });
  }

  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      if (searchField) searchField.value = "";
      searchTerm = "";
      clearBtn.classList.add("hidden");
      loadCatalog();
    });
  }

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      chips.forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      selectedOs = chip.dataset.os || "All";
      loadCatalog();
    });
  });

  if (toggleBtn && chipsBar) {
    toggleBtn.addEventListener("click", () => {
      chipsBar.classList.toggle("hidden");
    });
  }

  if (sortSelect) {
    sortSelect.addEventListener("change", () => {
      sortMode = sortSelect.value;
      renderCatalog(catalogCache);
    });
  }

  if (pulseBtn) {
    pulseBtn.addEventListener("click", () => {
      document.querySelectorAll(".soft-item").forEach((card, idx) => {
        setTimeout(() => {
          card.classList.add("flash-ring");
          setTimeout(() => card.classList.remove("flash-ring"), 480);
        }, idx * 65);
      });
    });
  }
}

async function loadCatalog() {
  const listEl = document.getElementById("catalogList");
  if (!listEl) return;

  const platformParam = selectedOs === "Favorites" ? "All" : selectedOs;
  const prefs = loadPrefs();

  try {
    const qs = new URLSearchParams({ q: searchTerm, platform: platformParam });
    const res = await fetch(`${API}/api/items?${qs.toString()}`);
    const data = await parseJsonSafe(res);
    if (!res.ok || !data.ok) throw new Error(data.error || "Ошибка загрузки");
    let items = data.items || [];

    if (searchTerm && !prefs.searchDeep) {
      const qLow = searchTerm.toLowerCase();
      items = items.filter((it) =>
        [it.name, it.short_info, it.version, it.platform].join(" ").toLowerCase().includes(qLow)
      );
    }

    catalogCache = items;
    renderCatalog(catalogCache);
  } catch (err) {
    listEl.innerHTML = `
      <div class="soft-item">
        <div class="soft-heading">Нет соединения с сервером</div>
        <div class="soft-row"><span>API:</span><span>${esc(err.message)}</span></div>
      </div>
    `;
  }
}

function getSortedItems(items) {
  const favs = new Set(loadFavs());
  let list = [...items];

  if (selectedOs === "Favorites") {
    list = list.filter((it) => favs.has(it.id));
  }

  if (sortMode === "downloads") {
    list.sort((a, b) => Number(b.downloads_count || 0) - Number(a.downloads_count || 0));
  } else if (sortMode === "name") {
    list.sort((a, b) => String(a.name || "").localeCompare(String(b.name || ""), "ru"));
  }

  return list;
}

function renderMediaBlock(item) {
  if (!item.media_url) return "";
  if (item.media_type === "video") {
    return `<div class="soft-thumb"><video src="${attr(item.media_url)}" autoplay muted loop playsinline controls></video></div>`;
  }
  return `<div class="soft-thumb"><img src="${attr(item.media_url)}" alt="${attr(item.name)}" loading="lazy" /></div>`;
}

function renderCatalog(items) {
  const listEl = document.getElementById("catalogList");
  if (!listEl) return;

  const prefs = loadPrefs();
  const dict = I18N[prefs.lang] || I18N.en;
  const sorted = getSortedItems(items);
  const favs = new Set(loadFavs());
  const user = readUser();
  const isAdmin = Boolean(user && Number(user.id) === ADMIN_ID);

  if (!sorted.length) {
    listEl.innerHTML = `<div class="soft-item"><div class="soft-row"><span>✦</span><span>${esc(dict.notFound)}</span></div></div>`;
    return;
  }

  listEl.innerHTML = sorted
    .map((item) => {
      const globalIdx = catalogCache.findIndex((x) => x.id === item.id);
      const isFav = favs.has(item.id);
      return `
      <article class="soft-item">
        ${renderMediaBlock(item)}
        <div class="card-head-row">
          <h3 class="soft-heading">${esc(item.name)}</h3>
          <button class="fav-btn ${isFav ? "active" : ""}" data-id="${attr(item.id)}" type="button" title="В избранное">
            ${isFav ? "★" : "☆"}
          </button>
        </div>
        ${item.short_info ? `<div class="soft-row"><span>ⓘ</span><span>${esc(item.short_info)}</span></div>` : ""}
        ${item.version ? `<div class="soft-row"><span>❖</span><span>${esc(item.version)}</span></div>` : ""}
        ${item.platform ? `<div class="soft-row"><span>⑂</span><span>${esc(item.platform)}</span></div>` : ""}

        <div class="soft-btns">
          <div class="soft-btns-pair">
            <button class="btn-accent fn-trigger" data-i="${globalIdx}" type="button">Functions</button>
            <button class="btn-accent info-trigger" data-i="${globalIdx}" type="button">More info</button>
          </div>
          <a
            class="btn-accent dl-trigger"
            data-id="${attr(item.id)}"
            href="${attr(item.download_url)}"
            target="_blank"
            rel="noopener noreferrer"
          >
            Download
          </a>
          ${prefs.showCopyBtn ? `
            <button class="btn-copy copy-trigger" data-url="${attr(item.download_url)}" type="button">
              ${esc(dict.copyLink)}
            </button>
          ` : ""}
          ${isAdmin ? `<button class="btn-delete del-trigger" data-id="${attr(item.id)}" type="button">Delete</button>` : ""}
        </div>
      </article>
    `;
    })
    .join("");

  listEl.querySelectorAll(".fav-btn").forEach((btn) => {
    btn.addEventListener("click", () => toggleFav(btn.dataset.id));
  });

  listEl.querySelectorAll(".fn-trigger").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = catalogCache[Number(btn.dataset.i)];
      const rows = (item.functions && item.functions.length ? item.functions : ["Не указано"])
        .map((fn) => `<li>✦ ${esc(fn)}</li>`)
        .join("");
      openDlg(`${item.name} functions`, `<ul>${rows}</ul>`);
    });
  });

  listEl.querySelectorAll(".info-trigger").forEach((btn) => {
    btn.addEventListener("click", () => {
      const item = catalogCache[Number(btn.dataset.i)];
      openDlg("More information", `<p>${esc(item.more_info || "Дополнительная информация отсутствует.")}</p>`);
    });
  });

  listEl.querySelectorAll(".dl-trigger").forEach((link) => {
    link.addEventListener("click", () => {
      const itemId = link.dataset.id;
      const curUser = readUser();
      fetch(`${API}/api/items/${encodeURIComponent(itemId)}/download`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tg_id: curUser ? curUser.id : null }),
      }).catch(() => {});
    });
  });

  listEl.querySelectorAll(".copy-trigger").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const url = btn.dataset.url || "";
      const curDict = I18N[loadPrefs().lang] || I18N.en;
      try {
        await navigator.clipboard.writeText(url);
        showToast(curDict.copied);
      } catch {
        showToast("Clipboard error");
      }
    });
  });

  listEl.querySelectorAll(".del-trigger").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const itemId = btn.dataset.id;
      const curUser = readUser();
      if (!curUser || Number(curUser.id) !== ADMIN_ID) return;

      btn.disabled = true;
      btn.textContent = "Deleting...";

      try {
        const res = await fetch(`${API}/api/items/${encodeURIComponent(itemId)}`, {
          method: "DELETE",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ tg_id: Number(curUser.id) }),
        });
        const data = await parseJsonSafe(res);
        if (!res.ok || !data.ok) throw new Error(data.error || "Ошибка удаления");
        loadCatalog();
      } catch (e) {
        alert(e.message);
        btn.disabled = false;
        btn.textContent = "Delete";
      }
    });
  });
}

function initAdminControls() {
  const form = document.getElementById("createSoftForm");
  if (!form) return;

  const fileEl = document.getElementById("fMediaFile");
  const urlEl = document.getElementById("fMediaUrl");
  const typeEl = document.getElementById("fMediaType");
  const statusEl = document.getElementById("fStatus");
  let fileBase64 = "";

  if (fileEl) {
    fileEl.addEventListener("change", () => {
      const file = fileEl.files && fileEl.files[0];
      if (!file) {
        fileBase64 = "";
        return;
      }
      if (typeEl) {
        if (file.type.startsWith("video/")) typeEl.value = "video";
        else if (file.type === "image/gif") typeEl.value = "gif";
        else typeEl.value = "image";
      }

      const reader = new FileReader();
      reader.onload = () => {
        fileBase64 = String(reader.result || "");
      };
      reader.readAsDataURL(file);
    });
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const user = readUser();
    if (!user || Number(user.id) !== ADMIN_ID) {
      if (statusEl) {
        statusEl.style.color = "var(--err)";
        statusEl.textContent = "Доступ только для администратора.";
      }
      return;
    }

    const payload = {
      tg_id: Number(user.id),
      name: document.getElementById("fName").value.trim(),
      platform: document.getElementById("fPlatform").value,
      version: document.getElementById("fVersion").value.trim() || "1.0",
      short_info: document.getElementById("fShort").value.trim(),
      search_tags: document.getElementById("fTags").value.trim(),
      functions: document.getElementById("fFuncs").value.trim(),
      more_info: document.getElementById("fMore").value.trim(),
      download_url: document.getElementById("fDownload").value.trim(),
      media_type: typeEl ? typeEl.value : "image",
      media_url: fileBase64 || (urlEl ? urlEl.value.trim() : ""),
      post_to_channel: Boolean(document.getElementById("fChannelPost").checked),
    };

    if (statusEl) {
      statusEl.style.color = "var(--muted)";
      statusEl.textContent = "Сохранение и отправка...";
    }

    try {
      const res = await fetch(`${API}/api/items`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await parseJsonSafe(res);
      if (!res.ok || !data.ok) throw new Error(data.error || "Ошибка сохранения");

      if (statusEl) {
        statusEl.style.color = "var(--ok)";
        statusEl.textContent = "Сохранено!";
      }
      form.reset();
      fileBase64 = "";
      showToast("Файл добавлен");
      if (activeTab === "library") {
        loadCatalog();
      }
    } catch (err) {
      if (statusEl) {
        statusEl.style.color = "var(--err)";
        statusEl.textContent = err.message;
      }
    }
  });
}

let toastTimer = null;
function showToast(msg) {
  const el = document.getElementById("toastEl");
  if (!el) return;
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 2000);
}

function initDialog() {
  const backdrop = document.getElementById("dlgBackdrop");
  const closeBtn = document.getElementById("dlgCloseBtn");
  if (!backdrop || !closeBtn) return;

  closeBtn.addEventListener("click", () => backdrop.classList.add("hidden"));
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) backdrop.classList.add("hidden");
  });
}

function openDlg(title, html) {
  document.getElementById("dlgTitle").textContent = title;
  document.getElementById("dlgBody").innerHTML = html;
  document.getElementById("dlgBackdrop").classList.remove("hidden");
}

function esc(s) {
  return String(s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function attr(s) {
  return esc(s).replace(/'/g, "&#39;");
}
