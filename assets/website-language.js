(() => {
  const routes = { zh: "/", en: "/en/", de: "/de/", es: "/es/", fr: "/fr/", it: "/it/", ja: "/ja/", ko: "/ko/" };
  const key = "browsync-lang";
  const normalize = (tag) => {
    const language = String(tag || "").trim().toLowerCase().split(/[-_]/)[0];
    return Object.hasOwn(routes, language) ? language : null;
  };
  const remember = (language) => {
    try { localStorage.setItem(key, language); } catch {}
  };
  document.addEventListener("click", (event) => {
    const link = event.target.closest?.("a[data-website-language]");
    if (link && !event.defaultPrevented) remember(link.dataset.websiteLanguage);
  });

  const dismissLanguageMenu = event => {
      document.querySelectorAll('details.website-languages[open],details.locale-menu[open]').forEach(menu => {
          if (!menu.contains(event.target)) menu.open = false;
      });
  };
  document.addEventListener("pointerdown", dismissLanguageMenu, true);
  document.addEventListener("click", dismissLanguageMenu, true);
  document.addEventListener("keydown", event => {
      if (event.key !== "Escape") return;
      document.querySelectorAll('details.website-languages[open],details.locale-menu[open]').forEach(menu => {
          menu.open = false;
          menu.querySelector("summary")?.focus();
      });
  });

  // Localized URLs are fixed documents; only the neutral entry negotiates.
  if (location.pathname !== "/" && location.pathname !== "/index.html") return;
  const query = new URLSearchParams(location.search);
  const explicit = normalize(query.get("lang"));
  let saved = null;
  try { saved = normalize(localStorage.getItem(key)); } catch {}
  const system = [...(navigator.languages || []), navigator.language].map(normalize).find(Boolean);
  const chosen = explicit || saved || system || "zh";
  if (explicit) remember(explicit);
  if (chosen !== "zh") {
    query.delete("lang");
    const search = query.toString();
    location.replace(routes[chosen] + (search ? "?" + search : "") + location.hash);
  }
})();
