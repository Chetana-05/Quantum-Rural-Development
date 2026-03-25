/**
 * i18n Engine — Client-side multilingual support.
 * Reads data-i18n attributes and swaps text content from window.TRANSLATIONS.
 * Persists language choice in localStorage.
 */
(function () {
  "use strict";

  const STORAGE_KEY = "qs_lang";
  const DEFAULT_LANG = "en";
  const LANG_NAMES = {
    en: "English",
    hi: "हिन्दी",
    te: "తెలుగు",
    ta: "தமிழ்",
    kn: "ಕನ್ನಡ",
  };

  function getSavedLang() {
    try {
      return localStorage.getItem(STORAGE_KEY) || DEFAULT_LANG;
    } catch (_) {
      return DEFAULT_LANG;
    }
  }

  function saveLang(lang) {
    try {
      localStorage.setItem(STORAGE_KEY, lang);
    } catch (_) {
      // localStorage unavailable
    }
  }

  function t(key, lang) {
    var dict = (window.TRANSLATIONS || {})[lang];
    if (dict && dict[key] !== undefined) return dict[key];
    // Fallback to English
    var enDict = (window.TRANSLATIONS || {}).en;
    if (enDict && enDict[key] !== undefined) return enDict[key];
    return null;
  }

  function applyTranslations(lang) {
    // Translate all elements with data-i18n attribute
    var elems = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < elems.length; i++) {
      var el = elems[i];
      var key = el.getAttribute("data-i18n");
      var translated = t(key, lang);
      if (translated === null) continue;

      // For input/textarea, update placeholder; for others, update textContent
      if (el.tagName === "INPUT" || el.tagName === "TEXTAREA") {
        el.placeholder = translated;
      } else {
        el.textContent = translated;
      }
    }

    // Translate data-i18n-placeholder attributes
    var placeholderElems = document.querySelectorAll("[data-i18n-placeholder]");
    for (var j = 0; j < placeholderElems.length; j++) {
      var pEl = placeholderElems[j];
      var pKey = pEl.getAttribute("data-i18n-placeholder");
      var pTranslated = t(pKey, lang);
      if (pTranslated !== null) pEl.placeholder = pTranslated;
    }

    // Update HTML lang attribute
    document.documentElement.lang = lang;

    // Sync selector if it exists
    var sel = document.getElementById("lang-selector");
    if (sel && sel.value !== lang) sel.value = lang;
  }

  function injectSelector() {
    // Find the nav element in the topbar
    var nav = document.querySelector(".top-nav");
    if (!nav) return;

    // Create the language selector container
    var wrapper = document.createElement("div");
    wrapper.className = "lang-switch";
    wrapper.style.cssText = "display:inline-flex;align-items:center;gap:4px;margin-left:12px;";

    var label = document.createElement("span");
    label.className = "lang-label";
    label.setAttribute("data-i18n", "lang.label");
    label.style.cssText = "font-size:0.8rem;color:#7a9a88;";
    label.textContent = "Language";

    var select = document.createElement("select");
    select.id = "lang-selector";
    select.style.cssText =
      "background:#1a3c2a;color:#a8d5ba;border:1px solid #2f6d4f;border-radius:6px;" +
      "padding:3px 8px;font-size:0.8rem;cursor:pointer;outline:none;";

    var currentLang = getSavedLang();
    var langs = Object.keys(LANG_NAMES);
    for (var i = 0; i < langs.length; i++) {
      var opt = document.createElement("option");
      opt.value = langs[i];
      opt.textContent = LANG_NAMES[langs[i]];
      if (langs[i] === currentLang) opt.selected = true;
      select.appendChild(opt);
    }

    select.addEventListener("change", function () {
      var lang = this.value;
      saveLang(lang);
      applyTranslations(lang);
    });

    wrapper.appendChild(label);
    wrapper.appendChild(select);
    nav.appendChild(wrapper);
  }

  // Initialize on DOM ready
  function init() {
    injectSelector();
    var lang = getSavedLang();
    applyTranslations(lang);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }

  // Expose for programmatic use
  window.i18n = {
    setLang: function (lang) {
      saveLang(lang);
      applyTranslations(lang);
    },
    getLang: getSavedLang,
    t: t,
  };
})();
